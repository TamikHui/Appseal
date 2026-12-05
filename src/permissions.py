"""Модель разрешений AppImage.

`Permissions` — итоговый («эффективный») набор прав, по которому строится
обёртка. Хранятся же не итоговые значения, а только переопределения
(`overrides`): встроенные значения -> общие настройки (global) -> настройки
приложения. Хранение — в profiles.py, построение команды bwrap — в sandbox.py.
"""
import copy
import dataclasses
import re
from dataclasses import dataclass, field

ENV_NAME_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
# Имя на шине D-Bus; допускается суффикс «.*» (как в xdg-dbus-proxy).
DBUS_NAME_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_-]*(\.[A-Za-z0-9_-]+)+(\.\*)?$")

NAME_LIST_FIELDS = ("dbus_session_talk", "dbus_session_own", "dbus_system_talk")


def valid_dbus_name(name) -> bool:
    return isinstance(name, str) and len(name) <= 255 and bool(DBUS_NAME_RE.match(name))


def _clean_custom(value) -> list:
    """[{"path": "/mnt/data", "mode": "rw"|"ro"}] — всё остальное отбрасываем."""
    out, seen = [], set()
    if not isinstance(value, list):
        return out
    for item in value:
        if not isinstance(item, dict):
            continue
        path = item.get("path")
        if not isinstance(path, str) or not path or "\n" in path or "\x00" in path or path in seen:
            continue
        if not (path.startswith("/") or path == "~" or path.startswith("~/")):
            continue  # относительные пути в песочнице бессмысленны
        seen.add(path)
        out.append({"path": path, "mode": "rw" if item.get("mode") == "rw" else "ro"})
    return out


def _clean_names(value) -> list:
    out = []
    if isinstance(value, list):
        for n in value:
            if valid_dbus_name(n) and n not in out:
                out.append(n)
    return out


def _clean_env(value) -> dict:
    if not isinstance(value, dict):
        return {}
    return {
        k: str(v)
        for k, v in value.items()
        if isinstance(k, str) and ENV_NAME_RE.match(k) and "\x00" not in str(v)
    }


@dataclass
class Permissions:
    # --- файловая система ---
    filesystem_home: bool = False       # по умолчанию у приложения свой приватный HOME
    filesystem_downloads: bool = True
    filesystem_pictures: bool = False
    filesystem_videos: bool = False     # нужно приложениям, что сохраняют результат рядом с исходным видео
    filesystem_music: bool = False
    filesystem_documents: bool = False
    filesystem_custom: list = field(default_factory=list)
    # --- сеть ---
    network: bool = True
    # --- сокеты ---
    socket_wayland: bool = True
    socket_x11: bool = True
    socket_pulse: bool = True
    socket_pipewire: bool = False
    # --- устройства ---
    device_dri: bool = True
    device_kvm: bool = False
    device_usb: bool = False
    device_camera: bool = False
    # --- шина D-Bus (через xdg-dbus-proxy с фильтрацией) ---
    dbus_session_talk: list = field(default_factory=list)
    dbus_session_own: list = field(default_factory=list)
    dbus_system_talk: list = field(default_factory=list)
    portal_settings: bool = False       # тема, светлая/тёмная схема
    portal_notifications: bool = False  # уведомления
    portal_openuri: bool = False        # открыть ссылку в браузере хоста
    portal_filechooser: bool = True     # диалоги «Открыть/Сохранить» через портал: приложение видит только выбранные файлы
    dbus_filemanager: bool = False      # «Показать в папке»: просьба к файловому менеджеру хоста (org.freedesktop.FileManager1)
    # --- возможности ---
    feature_seccomp: bool = True
    feature_nested_sandbox: bool = True   # Chromium/Electron строят собственную песочницу
    feature_strict_etc: bool = False      # вместо всего /etc — только нужные файлы
    feature_disk_tmp: bool = True         # /var/tmp и распаковка AppImage — на диске, а не в ОЗУ
    env_vars: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return dataclasses.asdict(self)

    @classmethod
    def from_dict(cls, d) -> "Permissions":
        """Устойчивый разбор: неизвестные ключи и значения неверного типа игнорируются."""
        return apply_overrides(cls(), sanitize_overrides(d))


BOOL_FIELDS = tuple(f.name for f in dataclasses.fields(Permissions) if f.type is bool or f.type == "bool")
ALL_FIELDS = tuple(f.name for f in dataclasses.fields(Permissions))


def sanitize_overrides(d) -> dict:
    """Оставляет только известные поля с корректными значениями."""
    out = {}
    if not isinstance(d, dict):
        return out
    for name in ALL_FIELDS:
        if name not in d:
            continue
        v = d[name]
        if name in BOOL_FIELDS:
            if isinstance(v, bool):
                out[name] = v
        elif name == "filesystem_custom":
            out[name] = _clean_custom(v)
        elif name in NAME_LIST_FIELDS:
            out[name] = _clean_names(v)
        elif name == "env_vars":
            out[name] = _clean_env(v)
    return out


def apply_overrides(base: Permissions, overrides: dict) -> Permissions:
    """Накладывает переопределения на `base`; логические значения заменяются,
    списки объединяются (папки — по пути, побеждает слой выше), словари дополняются."""
    p = copy.deepcopy(base)
    for name, v in sanitize_overrides(overrides).items():
        if name in BOOL_FIELDS:
            setattr(p, name, v)
        elif name == "filesystem_custom":
            by_path = {c["path"]: c for c in p.filesystem_custom}
            for c in v:
                by_path[c["path"]] = c
            p.filesystem_custom = list(by_path.values())
        elif name in NAME_LIST_FIELDS:
            cur = getattr(p, name)
            setattr(p, name, cur + [n for n in v if n not in cur])
        elif name == "env_vars":
            p.env_vars = {**p.env_vars, **v}
    return p


def diff_from_defaults(p: Permissions) -> dict:
    """Переопределения, которые превращают встроенные значения в `p`."""
    defaults = Permissions()
    out = {}
    for name in ALL_FIELDS:
        v = getattr(p, name)
        if v != getattr(defaults, name):
            out[name] = copy.deepcopy(v)
    return out
