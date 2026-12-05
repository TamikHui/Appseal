"""Единое место для путей Appseal.

HOME вычисляется в момент вызова (а не при импорте), поэтому модули
легко тестировать с подменённым HOME.
"""
import os
import pathlib
import tempfile

APP_ID = "io.github.tamikolaw.Appseal"


def home() -> pathlib.Path:
    return pathlib.Path.home()


def config_dir() -> pathlib.Path:
    return home() / ".config/appseal"


def profile_path(app_hash: str) -> pathlib.Path:
    return config_dir() / "profiles" / f"{app_hash}.json"


def global_profile_path() -> pathlib.Path:
    return config_dir() / "global.json"


def meta_dir(app_hash: str) -> pathlib.Path:
    """Кэш имени и значка, извлечённых из AppImage."""
    return cache_dir() / "meta" / app_hash


def cache_dir() -> pathlib.Path:
    return home() / ".cache/appseal"


def log_path(app_hash: str) -> pathlib.Path:
    return cache_dir() / "logs" / f"{app_hash}.log"


def run_script_path(app_hash: str) -> pathlib.Path:
    return cache_dir() / f"run-{app_hash}.sh"


def appdata_dir(app_hash: str) -> pathlib.Path:
    """Приватный HOME приложения, когда доступ к домашней папке выключен."""
    return home() / ".local/share/appseal/appdata" / app_hash


def hidden_entries_dir(app_hash: str) -> pathlib.Path:
    """Резервные копии чужих записей меню, которые Appseal скрыл (чтобы вернуть как было)."""
    return home() / ".local/share/appseal/hidden-entries" / app_hash


def settings_path() -> pathlib.Path:
    return config_dir() / "settings.json"


def wrapper_dir() -> pathlib.Path:
    return home() / ".local/bin"


def desktop_dir() -> pathlib.Path:
    # Намеренно не XDG_DATA_HOME: внутри Flatpak он указывает на ~/.var/app/...
    return home() / ".local/share/applications"


def is_flatpak() -> bool:
    return os.path.exists("/.flatpak-info")


def atomic_write(path: pathlib.Path, text: str, mode: int = None) -> None:
    """Запись через временный файл + rename: при сбое старый файл остаётся целым."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=path.name + ".", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(text)
        if mode is not None:
            os.chmod(tmp, mode)
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise
