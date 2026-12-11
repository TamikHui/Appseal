"""The default handler for AppImage files.

Through it, a double click in the file manager launches an AppImage in the sandbox
(`appseal --run`). Limitation: if the file manager executes the file directly,
bypassing file associations, such a launch cannot be intercepted without root rights (binfmt_misc).
"""
import subprocess

import appseal_paths as paths

HANDLER_DESKTOP = "io.github.tamikhui.Appseal.Run.desktop"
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
    """Makes Appseal the handler for AppImage. True on success."""
    ok = True
    for mime in MIME_TYPES:
        try:
            r = subprocess.run(_host(["xdg-mime", "default", HANDLER_DESKTOP, mime]),
                               capture_output=True, timeout=10)
            ok = ok and r.returncode == 0
        except (OSError, subprocess.SubprocessError):
            ok = False
    return ok
