#!/usr/bin/env python3
"""Appseal: the settings window (default), `appseal --run FILE [ARGUMENTS…]` —
launches an AppImage in the sandbox according to its profile, without a window
(for "Open With"), `appseal --sync` — protects the AppImages found, without a window
(for autostart), `appseal --diagnose [--run] FILE` — a report on the connection to
X11/Wayland inside and outside the sandbox; with `--run` it also looks for the
restriction that stops the application from starting."""
import os
import pathlib
import sys

# The modules live in <prefix>/share/appseal and the launcher in <prefix>/bin;
# when running from source, they are next to this file.
_here = pathlib.Path(__file__).resolve().parent
for _cand in (_here.parent / "share" / "appseal", pathlib.Path("/app/share/appseal"), _here):
    if (_cand / "window.py").exists():
        sys.path.insert(0, str(_cand))
        break

import i18n  # noqa: E402  (after setting up sys.path)
from i18n import _  # noqa: E402


def run_headless(argv) -> int:
    """Launch an AppImage in the sandbox. Returns an error code, and on success replaces the process."""
    import appimage_manager
    import profiles
    import sandbox

    if not argv:
        print(_("Usage: appseal --run FILE.AppImage [ARGUMENTS…]"), file=sys.stderr)
        return 2
    path = pathlib.Path(argv[0]).expanduser()
    if not path.is_file():
        print(_("Appseal: file not found: {path}").format(path=path), file=sys.stderr)
        return 2
    info = appimage_manager.get_appimage_info(path)
    profiles.migrate_legacy(info)
    if not sandbox.ensure_executable(info["path"]):
        print(_("Appseal: no permission to execute: {path}").format(path=path), file=sys.stderr)
        return 126
    script = profiles.run_script(info)
    cmd = sandbox.host_command(script, *argv[1:])
    os.execvp(cmd[0], cmd)


def run_sync() -> int:
    """`appseal --sync`: without a window, protects the AppImages found and hides bypassing menu entries.
    Suitable for autostart at login."""
    import appimage_manager
    import profiles

    infos = appimage_manager.list_appimage_infos()
    for info in infos:
        try:
            profiles.migrate_legacy(info)
            profiles.refresh_stale(info)
        except OSError as e:
            print(f"Appseal: {info['path']}: {e}", file=sys.stderr)
    result = profiles.sync(infos)
    print(_("Protected: {protected}; menu entries hidden: {hidden}; skipped (no permission to execute): {skipped}").format(
        protected=len(result["protected"]), hidden=len(result["hidden"]), skipped=len(result["skipped"])))
    return 0


MIN_LIBADWAITA = (1, 6)      # Adw.ButtonRow and the `dimmed` style class


def main_gui():
    import gi
    try:
        gi.require_version("Gtk", "4.0")
        gi.require_version("Adw", "1")
        from gi.repository import Adw
        found = (Adw.get_major_version(), Adw.get_minor_version())
        if found < MIN_LIBADWAITA:
            raise ValueError("libadwaita {found} is too old, {needed} or newer is required".format(
                found=".".join(map(str, found)), needed=".".join(map(str, MIN_LIBADWAITA))))
    except ValueError as e:
        print(_("GTK 4 / libadwaita not found: {error}").format(error=e), file=sys.stderr)
        return 1
    from gi.repository import Gio, Gtk

    from appseal_paths import APP_ID
    from window import ACCELERATORS, AppsealWindow

    class AppsealApp(Adw.Application):
        def __init__(self):
            flags = getattr(Gio.ApplicationFlags, "DEFAULT_FLAGS", Gio.ApplicationFlags.FLAGS_NONE)
            super().__init__(application_id=APP_ID, flags=flags)
            self.connect("startup", self.on_startup)
            self.connect("activate", self.on_activate)

        def on_startup(self, app):
            quit_action = Gio.SimpleAction.new("quit", None)
            quit_action.connect("activate", self.on_quit)
            app.add_action(quit_action)
            for action, accels in ACCELERATORS.items():
                app.set_accels_for_action(action, accels)

        def on_quit(self, _action, _param):
            self.quit()

        def on_activate(self, app):
            # Launching again should raise the existing window, not create new ones.
            # The interface direction follows the program's language, not the system's.
            Gtk.Widget.set_default_direction(Gtk.TextDirection.RTL if i18n.is_rtl() else Gtk.TextDirection.LTR)
            win = app.props.active_window or AppsealWindow(application=app)
            win.present()

    return AppsealApp().run(sys.argv)


def main():
    i18n.setup()      # the language from the settings, otherwise the system language
    if len(sys.argv) > 1 and sys.argv[1] == "--run":
        return run_headless(sys.argv[2:])
    if len(sys.argv) > 1 and sys.argv[1] == "--diagnose":
        import diagnose
        return diagnose.main(sys.argv[2:])
    if len(sys.argv) > 1 and sys.argv[1] == "--sync":
        return run_sync()
    return main_gui()


if __name__ == "__main__":
    raise SystemExit(main())
