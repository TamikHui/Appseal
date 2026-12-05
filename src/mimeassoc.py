"""Обработчик файлов AppImage по умолчанию.

Через него двойной щелчок в файловом менеджере запускает AppImage в песочнице
(`appseal --run`). Ограничение: если менеджер файлов исполняет файл напрямую,
минуя ассоциации, перехватить такой запуск без прав root нельзя (binfmt_misc).
"""
import subprocess

import appseal_paths as paths

HANDLER_DESKTOP = "io.github.tamikolaw.Appseal.Run.desktop"
MIME_TYPES = ("application/vnd.appimage", "application/x-iso9660-appimage")


def _host(cmd):
    return (["flatpak-spawn", "--host"] if paths.is_flatpak() else []) + cmd


def current_handler(mime: str = MIME_TYPES[0]):
    try:
        r = subprocess.run(_host(["xdg-mime", "query", "default", mime]),
                           capture_output=True, text=True, timeout=10)
        return r.stdout.strip() or None
    except (OSError, subprocess.SubprocessError):
        return None


def is_default() -> bool:
    return current_handler() == HANDLER_DESKTOP


def set_default() -> bool:
    """Назначает Appseal обработчиком AppImage. True при успехе."""
    ok = True
    for mime in MIME_TYPES:
        try:
            r = subprocess.run(_host(["xdg-mime", "default", HANDLER_DESKTOP, mime]),
                               capture_output=True, timeout=10)
            ok = ok and r.returncode == 0
        except (OSError, subprocess.SubprocessError):
            ok = False
    return ok
