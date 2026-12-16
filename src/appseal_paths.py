"""A single place for Appseal's paths.

HOME is computed at call time (not at import time), so the modules
are easy to test with a substituted HOME.
"""
import os
import pathlib
import tempfile

APP_ID = "io.github.tamikhui.Appseal"
APP_VERSION = "1.1.0"             # keep in sync with project() in meson.build (a test checks it)


def home() -> pathlib.Path:
    return pathlib.Path.home()


def config_dir() -> pathlib.Path:
    return home() / ".config/appseal"


def profile_path(app_hash: str) -> pathlib.Path:
    return config_dir() / "profiles" / f"{app_hash}.json"


def global_profile_path() -> pathlib.Path:
    return config_dir() / "global.json"


def meta_dir(app_hash: str) -> pathlib.Path:
    """The cache of the name and icon extracted from an AppImage."""
    return cache_dir() / "meta" / app_hash


def cache_dir() -> pathlib.Path:
    return home() / ".cache/appseal"


def log_path(app_hash: str) -> pathlib.Path:
    return cache_dir() / "logs" / f"{app_hash}.log"


def run_script_path(app_hash: str) -> pathlib.Path:
    return cache_dir() / f"run-{app_hash}.sh"


def appdata_dir(app_hash: str) -> pathlib.Path:
    """The application's private HOME, used when access to the home folder is off."""
    return home() / ".local/share/appseal/appdata" / app_hash


def hidden_entries_dir(app_hash: str) -> pathlib.Path:
    """Backups of other tools' menu entries that Appseal has hidden (so they can be restored as they were)."""
    return home() / ".local/share/appseal/hidden-entries" / app_hash


def settings_path() -> pathlib.Path:
    return config_dir() / "settings.json"


def wrapper_dir() -> pathlib.Path:
    return home() / ".local/bin"


def desktop_dir() -> pathlib.Path:
    # Deliberately not XDG_DATA_HOME: inside Flatpak it points to ~/.var/app/...
    return home() / ".local/share/applications"


def is_flatpak() -> bool:
    return os.path.exists("/.flatpak-info")


def atomic_write(path: pathlib.Path, text: str, mode: int = None) -> None:
    """Write through a temporary file + rename: if something fails, the old file stays intact."""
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
