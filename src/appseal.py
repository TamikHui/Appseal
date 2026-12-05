#!/usr/bin/env python3
"""Appseal: окно настроек (по умолчанию), `appseal --run ФАЙЛ [АРГУМЕНТЫ…]` —
запуск AppImage в песочнице по его профилю без окна (для «Открыть с помощью»),
`appseal --sync` — защитить найденные AppImage без окна (для автозапуска),
`appseal --diagnose [--run] ФАЙЛ` — отчёт о подключении к X11/Wayland внутри и вне песочницы;
с `--run` — ещё и поиск ограничения, из-за которого приложение не запускается."""
import os
import pathlib
import sys

# Модули лежат в <prefix>/share/appseal, лаунчер — в <prefix>/bin;
# при запуске из исходников — рядом с этим файлом.
_here = pathlib.Path(__file__).resolve().parent
for _cand in (_here.parent / "share" / "appseal", pathlib.Path("/app/share/appseal"), _here):
    if (_cand / "window.py").exists():
        sys.path.insert(0, str(_cand))
        break

import i18n  # noqa: E402  (после настройки sys.path)
from i18n import _  # noqa: E402


def run_headless(argv) -> int:
    """Запуск AppImage в песочнице. Возвращает код ошибки, а при успехе заменяет процесс."""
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
    """`appseal --sync`: без окна защищает найденные AppImage и скрывает обходные записи меню.
    Годится для автозапуска при входе в систему."""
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


def main_gui():
    import gi
    try:
        gi.require_version("Gtk", "4.0")
        gi.require_version("Adw", "1")
    except ValueError as e:
        print(_("GTK 4 / libadwaita not found: {error}").format(error=e), file=sys.stderr)
        return 1
    from gi.repository import Adw, Gio, Gtk

    from appseal_paths import APP_ID
    from window import AppsealWindow

    class AppsealApp(Adw.Application):
        def __init__(self):
            flags = getattr(Gio.ApplicationFlags, "DEFAULT_FLAGS", Gio.ApplicationFlags.FLAGS_NONE)
            super().__init__(application_id=APP_ID, flags=flags)
            self.connect("activate", self.on_activate)

        def on_activate(self, app):
            # Повторный запуск должен поднимать существующее окно, а не плодить новые.
            # Направление интерфейса задаём по языку программы, а не по языку системы.
            Gtk.Widget.set_default_direction(Gtk.TextDirection.RTL if i18n.is_rtl() else Gtk.TextDirection.LTR)
            win = app.props.active_window or AppsealWindow(application=app)
            win.present()

    return AppsealApp().run(sys.argv)


def main():
    i18n.setup()      # язык из настроек, иначе — язык системы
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
