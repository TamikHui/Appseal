"""Настройки самой программы (не права приложений).

auto_protect — по умолчанию включено: каждый найденный исполняемый AppImage сразу получает
запись в меню с песочницей. opted_out — приложения, у которых пользователь сам выключил
защиту; их автоматика больше не трогает. language — язык интерфейса: код из i18n.LANGUAGES
или пустая строка («как в системе», по умолчанию).
"""
import json

import appseal_paths as paths
import i18n

DEFAULTS = {"auto_protect": True, "opted_out": [], "search_dirs": [], "language": ""}


def valid_dir(value) -> bool:
    """Абсолютный путь или путь от домашней папки (~, ~/…), без переводов строки и NUL."""
    if not isinstance(value, str) or not value or "\n" in value or "\x00" in value:
        return False
    return value.startswith("/") or value == "~" or value.startswith("~/")


def load() -> dict:
    out = {"auto_protect": DEFAULTS["auto_protect"], "opted_out": [], "search_dirs": [], "language": ""}
    try:
        raw = json.loads(paths.settings_path().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return out
    if isinstance(raw, dict):
        if isinstance(raw.get("auto_protect"), bool):
            out["auto_protect"] = raw["auto_protect"]
        if isinstance(raw.get("opted_out"), list):
            out["opted_out"] = sorted({h for h in raw["opted_out"] if isinstance(h, str)})
        if isinstance(raw.get("search_dirs"), list):
            out["search_dirs"] = [d for d in dict.fromkeys(raw["search_dirs"]) if valid_dir(d)]
        if isinstance(raw.get("language"), str) and i18n.valid_language(raw["language"]):
            out["language"] = raw["language"]
    return out


def save(data: dict) -> None:
    paths.atomic_write(paths.settings_path(), json.dumps(data, indent=2, ensure_ascii=False))


def auto_protect() -> bool:
    return load()["auto_protect"]


def set_auto_protect(value: bool) -> None:
    data = load()
    data["auto_protect"] = bool(value)
    save(data)


def search_dirs() -> list:
    """Дополнительные папки, где Appseal ищет AppImage."""
    return load()["search_dirs"]


def set_search_dirs(dirs) -> None:
    data = load()
    data["search_dirs"] = [d for d in dict.fromkeys(dirs) if valid_dir(d)]
    save(data)


def language() -> str:
    """Язык интерфейса: код из i18n.LANGUAGES или "" («как в системе»)."""
    return load()["language"]


def set_language(code: str) -> None:
    if not i18n.valid_language(code):
        raise ValueError(f"unknown language: {code!r}")
    data = load()
    data["language"] = code
    save(data)


def is_opted_out(app_hash: str) -> bool:
    return app_hash in load()["opted_out"]


def set_opted_out(app_hash: str, value: bool) -> None:
    data = load()
    names = set(data["opted_out"])
    names.add(app_hash) if value else names.discard(app_hash)
    data["opted_out"] = sorted(names)
    save(data)
