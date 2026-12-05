"""Хранение настроек: общие (global) и по приложениям, миграция старых профилей.

Формат файла (версия 2):  {"version": 2, "overrides": {<только изменённые поля>}}
Формат версии 1 — полный словарь всех полей без ключа "version"; при чтении
он превращается в переопределения относительно встроенных значений.
"""
import json
import logging
import os
import pathlib
import time

import appimage_manager
import appimage_meta
import appseal_paths as paths
import menu_entries
import sandbox
import settings
from permissions import Permissions, apply_overrides, diff_from_defaults, sanitize_overrides

log = logging.getLogger(__name__)
VERSION = 2


class Profile:
    """Переопределения одного слоя (общего или конкретного приложения)."""

    def __init__(self, overrides=None):
        self.overrides = sanitize_overrides(overrides or {})

    def __eq__(self, other):
        return isinstance(other, Profile) and self.overrides == other.overrides

    def __repr__(self):
        return f"Profile({self.overrides!r})"

    def effective(self, parent: Permissions) -> Permissions:
        return apply_overrides(parent, self.overrides)

    # ----------------------------------------------------------- файлы

    def save(self, path: pathlib.Path) -> None:
        text = json.dumps({"version": VERSION, "overrides": self.overrides},
                          indent=2, ensure_ascii=False)
        paths.atomic_write(path, text)

    @classmethod
    def load(cls, path: pathlib.Path) -> "Profile":
        if not path.exists():
            return cls()
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(raw, dict):
                raise ValueError("ожидался JSON-объект")
        except (OSError, ValueError) as e:
            # Не затираем молча: сохраняем испорченный файл рядом.
            backup = path.with_name(f"{path.name}.corrupt-{int(time.time())}")
            n = 1
            while backup.exists():          # не затирать прежнюю резервную копию
                backup = path.with_name(f"{path.name}.corrupt-{int(time.time())}-{n}")
                n += 1
            try:
                path.rename(backup)
            except OSError:
                backup = None
            log.warning("Profile %s is corrupted (%s); backup: %s", path, e, backup)
            return cls()
        if raw.get("version") == VERSION and isinstance(raw.get("overrides"), dict):
            return cls(raw["overrides"])
        if "version" in raw:
            # файл новее программы (или повреждён): сохраняем его, а не затираем при следующей записи
            backup = path.with_name(f"{path.name}.unsupported-{int(time.time())}")
            try:
                if not backup.exists():
                    os.replace(path, backup)
            except OSError:
                backup = None
            log.warning("Profile %s has an unsupported format (version=%r); copy: %s",
                        path, raw.get("version"), backup)
            return cls()
        # версия 1: все поля заданы явно -> переопределения только там, где значение не встроенное
        return cls(diff_from_defaults(Permissions.from_dict(raw)))


# ------------------------------------------------------------ слои

def load_global() -> Profile:
    return Profile.load(paths.global_profile_path())


def save_global(profile: Profile) -> None:
    profile.save(paths.global_profile_path())


def load_app(app_hash: str) -> Profile:
    return Profile.load(paths.profile_path(app_hash))


def save_app(app_hash: str, profile: Profile) -> None:
    profile.save(paths.profile_path(app_hash))


def global_effective() -> Permissions:
    """Встроенные значения + общие настройки."""
    return load_global().effective(Permissions())


def app_effective(app_hash: str) -> Permissions:
    """Встроенные значения + общие настройки + настройки приложения."""
    return load_app(app_hash).effective(global_effective())


# ------------------------------------------------- интеграция (обёртка + меню)

def apply(info: dict, hide_foreign: bool = True):
    """Пишет обёртку и запись меню по итоговым правам; подхватывает имя и значок из кэша."""
    meta = appimage_meta.cached(info["hash"], info["path"])
    icon = appimage_meta.icon_file(info["hash"], meta)
    result = sandbox.apply_profile(
        info["path"], info["name"], info["hash"], app_effective(info["hash"]),
        icon=str(icon) if icon else paths.APP_ID, title=(meta or {}).get("name") or info["name"])
    if hide_foreign:         # чтобы в меню осталась одна запись — через песочницу
        try:
            menu_entries.hide_foreign([info])
        except Exception:
            log.exception("Failed to hide foreign menu entries for %s", info["path"])
    return result


def unprotect(info: dict) -> list:
    """Убирает запись и обёртку Appseal и возвращает скрытые чужие записи меню."""
    removed = sandbox.remove_integration(info["name"], info["hash"])
    menu_entries.restore(info["hash"])
    return removed


def sync(infos) -> dict:
    """Автозащита: приложения без записи Appseal получают её (если включено и пользователь не отказался),
    у защищённых заново скрываются чужие записи меню (их мог пересоздать менеджер AppImage).

    Неисполняемые файлы не трогаем: chmod без спроса на чужие файлы — лишнее.
    """
    auto = settings.auto_protect()
    opted_out = set(settings.load()["opted_out"])
    protected, skipped = [], []
    for info in infos:
        if sandbox.is_integrated(info["name"], info["hash"]):
            continue
        if not auto or info["hash"] in opted_out:
            continue
        if not os.access(info["path"], os.X_OK):
            skipped.append(info["path"])
            continue
        try:
            apply(info, hide_foreign=False)          # скрываем одним проходом ниже
            protected.append(info["name"])
        except OSError:
            log.exception("Auto-protection %s", info["path"])
    integrated = [i for i in infos if sandbox.is_integrated(i["name"], i["hash"])]
    hidden = menu_entries.hide_foreign(integrated) if integrated else []
    return {"protected": protected, "hidden": [h.name for h in hidden], "skipped": skipped}


def refresh_stale(info: dict) -> bool:
    """Тихо пересоздаёт обёртку, если AppImage переехал или формат устарел."""
    w = sandbox.wrapper_path(info["hash"], info["name"])
    if w.exists() and sandbox.wrapper_is_stale(w, info["path"]):
        apply(info)
        return True
    return False


def refresh_integrated(infos) -> int:
    """Пересоздаёт обёртки всех приложений с интеграцией (после смены общих настроек)."""
    n = 0
    for info in infos:
        if sandbox.is_integrated(info["name"], info["hash"]):
            apply(info)
            n += 1
    return n


def run_script(info: dict, perms: Permissions = None):
    """Скрипт запуска по правам `perms` (по умолчанию — сохранённым)."""
    return sandbox.write_run_script(info["path"], perms or app_effective(info["hash"]), info["hash"])


# ------------------------------------------------------- миграция ID

def migrate_legacy(info: dict) -> bool:
    """Переносит профиль и интеграцию со старого ID (имя+размер) на новый (имя без версии).

    Старый профиль не удаляется, а переименовывается в `*.migrated`, чтобы его можно было
    восстановить. Возвращает True, если что-то было перенесено.
    """
    candidates = [(info.get("legacy_hash"), info.get("legacy_name"))]
    for extra in info.get("copies", []):          # остальные копии/версии того же приложения
        try:
            candidates.append((appimage_manager.legacy_hash(os.path.realpath(extra)),
                               pathlib.Path(extra).stem))
        except OSError:
            continue
    moved = False
    seen = set()
    for old_hash, old_name in candidates:
        if old_hash and old_hash not in seen:
            seen.add(old_hash)
            moved |= _migrate_one(info, old_hash, old_name)
    return moved


def _migrate_one(info: dict, old_hash: str, old_name: str) -> bool:
    new_hash = info["hash"]
    if old_hash == new_hash:
        return False
    old_prof = paths.profile_path(old_hash)
    old_w = sandbox.wrapper_path(old_hash, old_name)
    old_d = sandbox.desktop_path(old_hash, old_name)
    old_data = paths.appdata_dir(old_hash)
    if not (old_prof.exists() or old_w.exists() or old_d.exists() or old_data.exists()):
        return False

    new_data = paths.appdata_dir(new_hash)       # личный HOME приложения не должен «потеряться»
    if old_data.exists() and not new_data.exists():
        try:
            os.replace(old_data, new_data)
        except OSError:
            log.warning("Failed to migrate data %s -> %s", old_data, new_data)

    new_prof = paths.profile_path(new_hash)
    if old_prof.exists():
        if not new_prof.exists():
            Profile.load(old_prof).save(new_prof)
        try:
            os.replace(old_prof, old_prof.with_name(old_prof.name + ".migrated"))
        except OSError:
            log.warning("Failed to mark %s as migrated", old_prof)

    had_integration = old_w.exists()
    for p in (old_w, old_d):
        try:
            p.unlink()
        except FileNotFoundError:
            pass
    if had_integration:
        apply(info)
    return True
