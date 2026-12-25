"""Window tests. They need GTK 4 + libadwaita and a display, for example:

    xvfb-run -a python3 -m unittest tests/test_gui.py -v

Without them (and without bwrap for the name/icon checks) the tests are skipped.
"""
import os
import pathlib
import sys
import tempfile
import time
import unittest
from unittest import mock

SRC = pathlib.Path(__file__).resolve().parent.parent / "src"
sys.path.insert(0, str(SRC))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

try:
    import gi
    gi.require_version("Gtk", "4.0")
    gi.require_version("Adw", "1")
    from gi.repository import Adw, Gtk, GLib
    HAVE_GTK = bool(os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY"))
    try:
        from i18n_helpers import compiled_localedir as _cl
        HAVE_GTK = HAVE_GTK and _cl() is not None       # the texts are checked in Russian: the catalogs (msgfmt) are needed
    except ImportError:
        HAVE_GTK = False
except (ImportError, ValueError):
    HAVE_GTK = False

if HAVE_GTK:
    import appimage_manager as am
    import appseal_paths as paths
    import profiles
    import sandbox
    import settings
    import i18n
    from i18n_helpers import compiled_localedir
    from permissions import Permissions
    from test_appseal import FAKE_EXTRACTING_APPIMAGE, bwrap_usable


def pump(ms=0):
    """Runs the GLib main loop for at least `ms` milliseconds."""
    ctx = GLib.MainContext.default()
    end = time.monotonic() + ms / 1000
    while True:
        while ctx.pending():
            ctx.iteration(False)
        if time.monotonic() >= end:
            return
        time.sleep(0.01)


def walk(widget):
    child = widget.get_first_child()
    while child:
        yield child
        yield from walk(child)
        child = child.get_next_sibling()


_APP = None


def get_app():
    """The GTK application is registered once per process."""
    global _APP
    if _APP is None:
        _APP = Adw.Application(application_id="io.github.tamikhui.AppsealTest")
        _APP.register(None)
    return _APP


@unittest.skipUnless(HAVE_GTK, "no GTK 4 / libadwaita / display")
class Base(unittest.TestCase):
    auto = False

    @classmethod
    def setUpClass(cls):
        cls.app = get_app()

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.home = pathlib.Path(self._tmp.name).resolve()
        self._old = {k: os.environ.get(k) for k in ("HOME", "XDG_RUNTIME_DIR", "LC_ALL")}
        os.environ.update(HOME=str(self.home), LC_ALL="C")
        (self.home / "run").mkdir(mode=0o700)
        os.environ["XDG_RUNTIME_DIR"] = str(self.home / "run")
        self._dirs = am.SEARCH_DIRS
        am.SEARCH_DIRS = [str(self.home / "AppImages")]
        # GLib caches the user's real downloads folder; it must not be scanned in tests
        self._xdg = am._xdg_download_dir
        am._xdg_download_dir = lambda: None
        self.a = self.make("AppImages/Alpha-1.0.AppImage")
        self.b = self.make("AppImages/Beta-2.0.AppImage")
        if not self.auto:
            settings.set_auto_protect(False)             # the older tests check manual enabling
        i18n.setup("ru", compiled_localedir())           # the tests check the Russian labels
        import window
        self.window_mod = window
        self.win = window.AppsealWindow(application=self.app)
        self.win.present()
        pump(200)

    def tearDown(self):
        self.win._flush_now()
        self.win.destroy()
        pump(50)
        am.SEARCH_DIRS = self._dirs
        am._xdg_download_dir = self._xdg
        for k, v in self._old.items():
            os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)
        self._tmp.cleanup()
        i18n.setup("en")

    def make(self, rel, body="#!/bin/sh\necho hi\n"):
        p = self.home / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(body)
        p.chmod(0o755)
        return p

    # ------------------------------------------------------------ helpers

    def rows(self):
        return list(self.win._rows())

    def select(self, name):
        for r in self.rows():
            if getattr(r, "raw_title", None) == name or (name == "global" and getattr(r, "target", None)):
                self.win.app_list.select_row(r)
                pump(50)
                return r
        raise AssertionError(f"no row {name}: {[getattr(r, 'raw_title', None) for r in self.rows()]}")

    def info(self, name):
        return am.get_appimage_info({"Alpha": self.a, "Beta": self.b}[name])

    def profile(self, name):
        return profiles.load_app(self.info(name)["hash"]).overrides

    def click_dialog_button(self, label):
        for top in Gtk.Window.list_toplevels():
            for w in walk(top):
                if isinstance(w, Gtk.Button) and w.get_label() == label:
                    w.emit("clicked")
                    return True
        return False


@unittest.skipUnless(HAVE_GTK, "no GTK 4 / libadwaita / display")
class WindowTests(Base):
    # ----------------------------------------------------------------- tests

    def test_sidebar_has_global_row_first_and_apps_by_clean_name(self):
        titles = [getattr(r, "raw_title", None) for r in self.rows()]
        self.assertEqual(titles, [None, "Alpha", "Beta"])            # "All AppImages", 2 applications
        self.assertEqual(self.rows()[0].target, ("global",))
        self.assertEqual(self.win.stack.get_visible_child_name(), "empty")

    def test_language_row_lists_endonyms_and_saves_choice(self):
        row = self.win.row_lang
        model = row.get_model()
        names = [model.get_string(i) for i in range(model.get_n_items())]
        self.assertEqual(names, ["Как в системе"] + list(i18n.LANGUAGES.values()))
        self.assertEqual(row.get_selected(), 0)
        self.assertEqual(settings.language(), "")
        row.set_selected(1 + list(i18n.LANGUAGES).index("pt_BR"))
        pump(50)
        self.assertEqual(settings.language(), "pt_BR")
        row.set_selected(0)
        pump(50)
        self.assertEqual(settings.language(), "")

    def test_window_builds_in_every_language(self):
        for lang in i18n.LANGUAGES:
            with self.subTest(lang=lang):
                i18n.setup(lang, compiled_localedir())
                win = self.window_mod.AppsealWindow(application=self.app)
                win.present()
                pump(100)
                titles = [w.get_title() for w in walk(win) if isinstance(w, Adw.PreferencesGroup)]
                self.assertTrue(titles)
                if lang not in ("en",):
                    self.assertNotIn("Permissions", titles)
                win.destroy()
                pump(30)

    def test_changes_are_saved_instantly_without_apply_button(self):
        self.select("Alpha")
        self.assertEqual(self.win.stack.get_visible_child_name(), "prefs")
        self.assertEqual(self.profile("Alpha"), {})
        self.win._switches["network"].set_active(False)
        self.assertTrue(self.win._undo["network"].get_visible())
        pump(700)                                                    # the save debounce
        self.assertEqual(self.profile("Alpha"), {"network": False})
        self.assertFalse(sandbox.is_integrated("Alpha", self.info("Alpha")["hash"]))   # no integration — the menu is not touched

    def test_selection_change_flushes_pending_save(self):
        self.select("Alpha")
        self.win._switches["device_usb"].set_active(True)
        self.select("Beta")                                          # immediately, without waiting for the timer
        self.assertEqual(self.profile("Alpha"), {"device_usb": True})
        self.assertEqual(self.profile("Beta"), {})

    def test_integration_switch_and_instant_wrapper_update(self):
        self.select("Alpha")
        info = self.info("Alpha")
        self.win.sw_integrate.set_active(True)
        pump(100)
        w = sandbox.wrapper_path(info["hash"], info["name"])
        self.assertTrue(w.exists() and sandbox.desktop_path(info["hash"], info["name"]).exists())
        self.assertNotIn("--unshare-net", w.read_text())
        self.win._switches["network"].set_active(False)
        pump(700)
        self.assertIn("--unshare-net", w.read_text())                # the wrapper updated itself
        self.win.sw_integrate.set_active(False)
        pump(100)
        self.assertFalse(w.exists())
        self.assertEqual(self.profile("Alpha"), {"network": False})  # the settings remain

    def test_undo_returns_inherited_value(self):
        self.select("global")
        self.win._switches["network"].set_active(False)
        self.select("Alpha")
        self.assertFalse(self.win._switches["network"].get_active())      # inherited from the shared settings
        self.assertFalse(self.win._undo["network"].get_visible())
        self.win._switches["network"].set_active(True)                    # its own value over the shared one
        self.assertTrue(self.win._undo["network"].get_visible())
        self.win._undo["network"].emit("clicked")
        self.assertFalse(self.win._switches["network"].get_active())
        pump(700)
        self.assertEqual(self.profile("Alpha"), {})

    def test_toggling_back_to_inherited_value_clears_override_and_arrow(self):
        self.select("Alpha")
        sw, undo = self.win._switches["network"], self.win._undo["network"]
        sw.set_active(False)
        self.assertTrue(undo.get_visible())
        sw.set_active(True)                                           # the original value is restored
        self.assertFalse(undo.get_visible())
        self.assertNotIn("network", self.win._overrides)
        pump(700)
        self.assertEqual(self.profile("Alpha"), {})

    def test_global_change_updates_integrated_wrappers_only(self):
        self.select("Alpha")
        self.win.sw_integrate.set_active(True)
        pump(100)
        wa = sandbox.wrapper_path(self.info("Alpha")["hash"], "Alpha")
        self.select("global")
        self.win._switches["device_kvm"].set_active(True)
        pump(700)
        self.assertIn("/dev/kvm", wa.read_text())
        self.assertFalse(sandbox.wrapper_path(self.info("Beta")["hash"], "Beta").exists())
        self.assertEqual(profiles.load_global().overrides, {"device_kvm": True})

    def test_dependent_rows(self):
        self.select("Alpha")
        self.assertTrue(self.win._switches["filesystem_downloads"].get_sensitive())    # HOME is private by default
        self.win._switches["filesystem_home"].set_active(True)
        self.assertFalse(self.win._switches["filesystem_downloads"].get_sensitive())
        self.win._switches["feature_seccomp"].set_active(False)
        self.assertFalse(self.win._switches["feature_nested_sandbox"].get_sensitive())

    def test_list_editors_persist(self):
        self.select("Alpha")
        folders, env, talk = (self.win._lists[k] for k in ("filesystem_custom", "env_vars", "dbus_session_talk"))
        self.assertTrue(folders._add("~/Музыка"))
        self.assertFalse(folders._add("relative/path"))                    # rejected
        self.assertTrue(env._add("MY_VAR=a=b"))
        self.assertFalse(env._add("1BAD=x"))
        self.assertTrue(talk._add("org.freedesktop.Notifications"))
        self.assertFalse(talk._add("не имя"))
        # the write toggle of a folder
        tb = next(w for w in walk(folders) if isinstance(w, Gtk.ToggleButton))
        tb.set_active(True)
        pump(700)
        self.assertEqual(self.profile("Alpha"), {
            "filesystem_custom": [{"path": "~/Музыка", "mode": "rw"}],
            "env_vars": {"MY_VAR": "a=b"},
            "dbus_session_talk": ["org.freedesktop.Notifications"]})
        # after reselecting, the values are in place and deletion works
        self.select("Beta")
        self.select("Alpha")
        self.assertEqual(env.items(), [("MY_VAR", "a=b")])
        rm = next(w for w in walk(talk) if isinstance(w, Gtk.Button) and w.get_icon_name() == "user-trash-symbolic")
        rm.emit("clicked")
        pump(700)
        self.assertNotIn("dbus_session_talk", self.profile("Alpha"))

    def test_inherited_list_items_are_shown_read_only(self):
        self.select("global")
        self.win._lists["env_vars"]._add("G=1")
        self.select("Alpha")
        ed = self.win._lists["env_vars"]
        self.assertEqual((ed.items(), ed._inherited), ([], [("G", "1")]))
        trash = [w for w in walk(ed) if isinstance(w, Gtk.Button) and w.get_icon_name() == "user-trash-symbolic"]
        self.assertEqual(trash, [])                                        # shared items cannot be deleted

    def test_search_filters_apps_but_keeps_global(self):
        self.win.search.set_text("bet")
        pump(500)                                                     # SearchEntry delays the signal itself
        visible = [r for r in self.rows() if r.get_child_visible() and r.get_mapped()]
        names = {getattr(r, "raw_title", None) for r in visible if hasattr(r, "info")}
        self.assertEqual(names, {"Beta"})
        self.assertTrue(any(getattr(r, "target", None) for r in visible))
        self.win.search.set_text("")
        pump(100)

    def test_reset_clears_app_overrides(self):
        self.select("Alpha")
        self.win._switches["network"].set_active(False)
        pump(700)
        self.assertEqual(self.profile("Alpha"), {"network": False})
        self.win.btn_reset.emit("clicked")
        pump(300)
        self.assertTrue(self.click_dialog_button("Сбросить"))
        pump(700)
        self.assertEqual(self.profile("Alpha"), {})
        self.assertTrue(self.win._switches["network"].get_active())

    def test_search_folders_are_editable_and_rescan_the_list(self):
        self.make("Extra/Zeta-1.0.AppImage")
        self.select("global")
        titles = lambda: {getattr(r, "raw_title", None) for r in self.rows() if getattr(r, "info", None)}
        self.assertNotIn("Zeta", titles())
        self.assertFalse(self.win.ed_search._add("relative/path"))             # invalid input is rejected
        self.assertTrue(self.win.ed_search._add(str(self.home / "Extra")))
        pump(200)
        self.assertEqual(settings.search_dirs(), [str(self.home / "Extra")])
        self.assertIn("Zeta", titles())
        self.assertEqual(self.win.stack.get_visible_child_name(), "prefs")      # the "All AppImages" selection was kept
        self.win.ed_search._on_remove(None, str(self.home / "Extra"))
        pump(200)
        self.assertEqual(settings.search_dirs(), [])
        self.assertNotIn("Zeta", titles())

    def test_log_row_enables_open_button_only_when_a_log_exists(self):
        self.select("Alpha")
        self.assertFalse(self.win.btn_log.get_sensitive())
        log_file = paths.log_path(self.info("Alpha")["hash"])
        log_file.parent.mkdir(parents=True)
        log_file.write_text("упало")
        self.select("Beta")
        self.select("Alpha")
        self.assertTrue(self.win.btn_log.get_sensitive())
        self.assertIn(str(log_file), self.win.row_log.get_subtitle())

    def test_delete_app_data_removes_private_home_after_confirmation(self):
        h = self.info("Alpha")["hash"]
        data = paths.appdata_dir(h)
        data.mkdir(parents=True)
        (data / "settings.ini").write_text("x" * 2048)
        self.select("Alpha")
        self.assertTrue(self.win.btn_data.get_sensitive())
        self.assertIn("2.0 КБ", self.win.row_data.get_subtitle())
        self.win.btn_data.emit("activated")
        pump(300)
        self.assertTrue(self.click_dialog_button("Отмена"))
        pump(200)
        self.assertTrue(data.exists())                                           # cancel deletes nothing
        self.win.btn_data.emit("activated")
        pump(300)
        self.assertTrue(self.click_dialog_button("Удалить"))
        pump(300)
        self.assertFalse(data.exists())
        self.assertFalse(self.win.btn_data.get_sensitive())

    def test_run_button_runs_in_sandbox_and_logs(self):
        if not bwrap_usable():
            self.skipTest("bwrap is required")
        self.a.write_text('#!/bin/sh\necho "из песочницы:$APPIMAGE_EXTRACT_AND_RUN"\n')
        self.select("Alpha")
        self.win._on_run(None)
        log = paths.log_path(self.info("Alpha")["hash"])
        for _ in range(100):
            pump(100)
            if log.exists() and "песочницы" in log.read_text():
                break
        self.assertIn("из песочницы:1", log.read_text())

    def test_names_and_icons_appear_in_background(self):
        if not bwrap_usable():
            self.skipTest("bwrap is required")
        self.make("AppImages/Gamma-3.0.AppImage", FAKE_EXTRACTING_APPIMAGE)
        self.win._load_appimages()
        for _ in range(100):
            pump(100)
            if any(getattr(r, "raw_title", "") == "Fake App" for r in self.rows()):
                break
        row = next(r for r in self.rows() if getattr(r, "raw_title", "") == "Fake App")
        self.assertIsNotNone(row.picture.get_paintable())
        # search works on the real name as well
        self.win.search.set_text("fake")
        pump(100)
        self.assertTrue(row.get_child_visible())
        self.win.search.set_text("")

    def test_legacy_profile_is_migrated_on_load(self):
        import json
        info = self.info("Alpha")
        old = paths.profile_path(info["legacy_hash"])
        old.parent.mkdir(parents=True, exist_ok=True)
        old.write_text(json.dumps(Permissions(network=False).to_dict()))
        self.win._load_appimages()
        pump(100)
        self.assertEqual(self.profile("Alpha"), {"network": False})
        self.select("Alpha")
        self.assertFalse(self.win._switches["network"].get_active())


    # ------------------------------------------------- menu, actions, shortcuts, typed rows

    def test_sidebar_heading_sits_only_above_the_first_application(self):
        rows = self.rows()
        self.assertIsInstance(rows[0], self.window_mod.GlobalRow)
        self.assertTrue(all(isinstance(r, self.window_mod.AppRow) for r in rows[1:]))
        self.assertIsNone(rows[0].get_header())
        heading = rows[1].get_header()
        self.assertIsInstance(heading, Gtk.Label)
        self.assertEqual(heading.get_label(), i18n._("Applications"))
        self.assertIsNone(rows[2].get_header())

    def test_rows_expose_typed_attributes(self):
        glob, alpha = self.rows()[0], self.rows()[1]
        self.assertEqual(glob.target, ("global",))
        self.assertEqual(alpha.target[0], "app")
        self.assertEqual(alpha.raw_title, "Alpha")
        self.assertEqual(alpha.info["name"], "Alpha")
        self.assertIsInstance(alpha.picture, Gtk.Picture)
        alpha.set_raw_title("A<b>&")                                   # markup in names is escaped, the raw title kept
        self.assertEqual(alpha.raw_title, "A<b>&")
        self.assertEqual(alpha.get_title(), "A&lt;b&gt;&amp;")

    def test_primary_menu_offers_about_and_shortcuts(self):
        buttons = [w for w in walk(self.win) if isinstance(w, Gtk.MenuButton)]
        self.assertEqual([b.get_icon_name() for b in buttons], ["open-menu-symbolic"])
        self.assertTrue(buttons[0].get_primary())
        self.assertEqual(buttons[0].get_tooltip_text(), i18n._("Main Menu"))
        menu = buttons[0].get_menu_model()
        actions = []
        for i in range(menu.get_n_items()):
            section = menu.get_item_link(i, "section")
            actions += [section.get_item_attribute_value(j, "action", None).get_string()
                        for j in range(section.get_n_items())]
        want = ["win.about"]
        if self.window_mod.HAVE_SHORTCUTS_DIALOG:
            want.insert(0, "win.shortcuts")
        self.assertEqual(actions, want)
        for name in want:
            self.assertIsNotNone(self.win.lookup_action(name.split(".")[1]), name)

    def test_every_window_accelerator_has_an_action_and_parses(self):
        for action, accels in self.window_mod.ACCELERATORS.items():
            for accel in accels:
                ok, key, _mods = Gtk.accelerator_parse(accel)
                self.assertTrue(ok and key, f"{action}: bad accelerator {accel}")
            scope, name = action.split(".")
            if scope == "win" and (name != "shortcuts" or self.window_mod.HAVE_SHORTCUTS_DIALOG):
                self.assertIsNotNone(self.win.lookup_action(name), action)

    def test_shortcuts_table_matches_the_accelerators(self):
        keys = {accels[0] for accels in self.window_mod.ACCELERATORS.values()}
        self.assertEqual({accel for _title, accel in self.window_mod.SHORTCUTS}, keys)

    def test_about_dialog_describes_the_application(self):
        dialog = self.window_mod.build_about_dialog()
        self.assertEqual(dialog.get_application_name(), "Appseal")
        self.assertEqual(dialog.get_version(), paths.APP_VERSION)
        self.assertEqual(dialog.get_application_icon(), paths.APP_ID)
        self.assertEqual(dialog.get_license_type(), Gtk.License.GPL_3_0)

    @unittest.skipUnless(HAVE_GTK and hasattr(Adw, "ShortcutsDialog"), "libadwaita 1.8+ is required")
    def test_shortcuts_dialog_builds_in_every_language(self):
        for lang in i18n.LANGUAGES:
            with self.subTest(lang=lang):
                i18n.setup(lang, compiled_localedir())
                self.assertIsInstance(self.window_mod.build_shortcuts_dialog(), Adw.ShortcutsDialog)

    def rescan(self):
        self.win._load_appimages()
        pump(100)

    def test_banner_warns_about_saved_search_folders_the_flatpak_cannot_see(self):
        folder = self.home / "Disk" / "AppImages"
        settings.set_search_dirs([str(folder)])
        with mock.patch.object(paths, "is_flatpak", return_value=True):
            self.rescan()
            self.assertTrue(self.win.banner.get_revealed())
            self.assertEqual(self.win._missing_dirs, [str(folder)])
            folder.mkdir(parents=True)                                   # the folder became visible
            self.rescan()
            self.assertFalse(self.win.banner.get_revealed())
            self.assertEqual(self.win._missing_dirs, [])

    def test_no_banner_outside_flatpak(self):
        settings.set_search_dirs([str(self.home / "Nowhere")])
        with mock.patch.object(paths, "is_flatpak", return_value=False):
            self.rescan()
            self.assertFalse(self.win.banner.get_revealed())

    def test_missing_folders_dialog_has_a_command_for_every_folder(self):
        dialog = self.window_mod.build_missing_folders_dialog(["/mnt/My Disk/AppImages", "~/Games"])
        self.assertIsInstance(dialog, Adw.AlertDialog)
        lines = dialog.get_extra_child().get_label().split("\n")
        self.assertEqual(lines, [
            f"flatpak override --user --filesystem='/mnt/My Disk/AppImages' {paths.APP_ID}",
            f"flatpak override --user --filesystem={self.home}/Games {paths.APP_ID}"])
        self.assertTrue(dialog.get_extra_child().get_selectable())
        self.assertEqual(dialog.get_close_response(), "close")

    def test_search_action_focuses_the_search_field(self):
        self.win.activate_action("win.search", None)
        pump(100)
        focus = self.win.get_focus()
        self.assertTrue(focus is self.win.search or focus.is_ancestor(self.win.search))

    def test_refresh_action_rescans_the_list(self):
        self.make("AppImages/Delta-4.0.AppImage")
        titles = lambda: {getattr(r, "raw_title", None) for r in self.rows()}
        self.assertNotIn("Delta", titles())
        self.win.activate_action("win.refresh", None)
        pump(100)
        self.assertIn("Delta", titles())

    def test_close_action_closes_the_window(self):
        win = self.window_mod.AppsealWindow(application=self.app)
        win.present()
        pump(100)
        win.activate_action("win.close", None)
        pump(100)
        self.assertFalse(win.get_visible())

    def test_actions_are_button_rows_with_standard_styles(self):
        self.assertIsInstance(self.win.btn_run, Adw.ButtonRow)
        self.assertIsInstance(self.win.btn_data, Adw.ButtonRow)
        for row in (self.win.btn_run, self.win.btn_data):
            self.assertTrue(row.has_css_class("button"), "the built-in style class must survive")
        self.assertTrue(self.win.btn_run.has_css_class("suggested-action"))
        self.assertTrue(self.win.btn_data.has_css_class("destructive-action"))
        self.select("Alpha")
        self.assertTrue(self.win.g_actions.get_visible())
        self.assertTrue(self.win.g_danger.get_visible())
        self.assertIsInstance(self.win.btn_run.get_parent(), Gtk.ListBox)
        self.assertIsInstance(self.win.btn_data.get_parent(), Gtk.ListBox)
        self.assertIsNot(self.win.btn_run.get_parent(), self.win.btn_data.get_parent())
        self.assertIs(self.win.row_data.get_parent(), self.win.btn_data.get_parent())
        self.select("global")
        self.assertFalse(self.win.g_actions.get_visible())
        self.assertFalse(self.win.g_danger.get_visible())


@unittest.skipUnless(HAVE_GTK, "no GTK 4 / libadwaita / display")
class AutoProtectWindowTests(Base):
    """Default protection is on: applications get a sandbox at once, and foreign menu entries are hidden."""
    auto = True

    def foreign_entry(self, name, target):
        d = paths.desktop_dir()
        d.mkdir(parents=True, exist_ok=True)
        f = d / name
        f.write_text(f"[Desktop Entry]\nType=Application\nName=Alpha\nExec=\"{target}\" %U\n")
        return f

    def reload(self):
        self.win._load_appimages()
        pump(100)

    def test_everything_is_protected_by_default_and_foreign_entries_hidden(self):
        foreign = self.foreign_entry("alpha-manager.desktop", self.a)
        self.reload()
        for name in ("Alpha", "Beta"):
            i = self.info(name)
            self.assertTrue(sandbox.is_integrated(i["name"], i["hash"]), name)
        self.assertIn("NoDisplay=true", foreign.read_text())
        self.assertTrue(all(r.shield.get_visible() for r in self.rows() if getattr(r, "info", None)))

    def test_turning_integration_off_is_remembered_and_restores_menu(self):
        foreign = self.foreign_entry("alpha-manager.desktop", self.a)
        original = foreign.read_text()
        self.reload()
        self.select("Alpha")
        self.win.sw_integrate.set_active(False)
        pump(100)
        i = self.info("Alpha")
        self.assertFalse(sandbox.is_integrated(i["name"], i["hash"]))
        self.assertEqual(foreign.read_text(), original)
        self.assertTrue(settings.is_opted_out(i["hash"]))
        self.reload()                                               # automation does not turn it on again
        self.assertFalse(sandbox.is_integrated(i["name"], i["hash"]))
        self.assertTrue(sandbox.is_integrated("Beta", self.info("Beta")["hash"]))
        self.select("Alpha")
        self.win.sw_integrate.set_active(True)                      # manual enabling removes the opt-out
        pump(100)
        self.assertFalse(settings.is_opted_out(i["hash"]))
        self.assertTrue(sandbox.is_integrated(i["name"], i["hash"]))

    def test_global_switch_disables_auto_protection(self):
        self.select("global")
        self.assertTrue(self.win.sw_auto.get_active())
        self.win.sw_auto.set_active(False)
        self.assertFalse(settings.auto_protect())
        self.make("AppImages/Gamma-1.0.AppImage")
        self.reload()
        self.assertFalse(sandbox.is_integrated("Gamma", self.win._infos[-1]["hash"]))


@unittest.skipUnless(HAVE_GTK, "no GTK 4 / libadwaita / display")
class AdaptiveTests(Base):
    """The window must work on a phone screen: 360 px wide, with the list and the settings shown one at a time."""

    def narrow_window(self):
        win = self.window_mod.AppsealWindow(application=self.app)
        win.set_default_size(360, 640)
        win.present()
        pump(300)
        self.addCleanup(win.destroy)
        return win

    @staticmethod
    def row_by_title(win, title):
        return next(r for r in win._rows() if getattr(r, "raw_title", None) == title)

    @staticmethod
    def back_button(win):
        for w in walk(win):
            if isinstance(w, Gtk.Button) and w.get_icon_name() == "go-previous-symbolic" and w.get_mapped():
                return w
        return None

    def test_min_width_fits_phone_in_every_language(self):
        for lang in i18n.LANGUAGES:
            with self.subTest(lang=lang):
                i18n.setup(lang, compiled_localedir())
                win = self.window_mod.AppsealWindow(application=self.app)
                win.set_default_size(360, 640)
                win.present()
                pump(100)
                try:
                    for name in ("global", "Alpha"):          # both settings pages
                        row = self.row_by_title(win, name) if name != "global" else list(win._rows())[0]
                        win.app_list.select_row(row)
                        pump(50)
                        self.assertLessEqual(win.measure(Gtk.Orientation.HORIZONTAL, -1)[0], 360)
                finally:
                    win.destroy()

    def test_wide_window_shows_both_panes(self):
        self.assertFalse(self.win.split.get_collapsed())

    def test_narrow_window_collapses_and_starts_on_list(self):
        win = self.narrow_window()
        self.assertTrue(win.split.get_collapsed())
        self.assertFalse(win.split.get_show_content())

    def test_selecting_a_row_does_not_navigate_by_itself(self):
        win = self.narrow_window()
        win.app_list.select_row(self.row_by_title(win, "Alpha"))
        pump(100)
        self.assertFalse(win.split.get_show_content())            # a programmatic selection stays on the list

    def test_tap_opens_settings_and_back_returns_to_list(self):
        win = self.narrow_window()
        row = self.row_by_title(win, "Alpha")
        win.app_list.select_row(row)
        row.emit("activate")                                       # tapping a row (like Enter)
        pump(400)
        self.assertTrue(win.split.get_show_content())
        self.assertEqual(win.content_page.get_title(), "Alpha")
        back = self.back_button(win)
        self.assertIsNotNone(back, "no Back button on a narrow screen")
        back.emit("clicked")
        pump(400)
        self.assertFalse(win.split.get_show_content())
        row.emit("activate")                                       # the same application again: the row is already selected
        pump(400)
        self.assertTrue(win.split.get_show_content())

    def test_reload_returns_to_list_when_selected_app_disappears(self):
        win = self.narrow_window()
        row = self.row_by_title(win, "Alpha")
        win.app_list.select_row(row)
        row.emit("activate")
        pump(300)
        self.assertTrue(win.split.get_show_content())
        self.a.unlink()
        win._load_appimages()
        pump(200)
        self.assertFalse(win.split.get_show_content())            # we do not leave an empty placeholder


if __name__ == "__main__":
    unittest.main()
