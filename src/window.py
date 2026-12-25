import logging
import os
import shutil
import shlex
import threading

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gdk, Gio, GLib, Gtk, Pango  # noqa: E402

try:
    gi.require_version("GdkPixbuf", "2.0")
    from gi.repository import GdkPixbuf
except (ValueError, ImportError):  # without GdkPixbuf the standard icons remain
    GdkPixbuf = None

import appimage_meta  # noqa: E402
import appseal_paths as paths  # noqa: E402
import editors  # noqa: E402
import mimeassoc  # noqa: E402
import settings  # noqa: E402
import profiles  # noqa: E402
import sandbox  # noqa: E402
from appimage_manager import list_appimage_infos, unreachable_search_dirs  # noqa: E402
from i18n import _, C_, N_  # noqa: E402
import i18n  # noqa: E402
from permissions import BOOL_FIELDS, Permissions, apply_overrides  # noqa: E402

log = logging.getLogger(__name__)


def _dir_size(path, limit=200_000):
    """The size of a directory in bytes (the walk stops after `limit` entries)."""
    total = seen = 0
    for root, dirs, files in os.walk(path):
        for name in files:
            seen += 1
            if seen > limit:
                return total
            try:
                total += os.lstat(os.path.join(root, name)).st_size
            except OSError:
                pass
    return total


def _human_size(n):
    units = (C_("size unit", "B"), C_("size unit", "KB"), C_("size unit", "MB"), C_("size unit", "GB"))
    for i, unit in enumerate(units):
        if n < 1024 or i == len(units) - 1:
            return f"{n:.0f} {unit}" if i == 0 else f"{n:.1f} {unit}"
        n /= 1024

SAVE_DELAY_MS = 350
DEFAULT_ICON = "application-x-executable-symbolic"

# (field, group, title, subtitle)
SWITCHES = [
    ("filesystem_home", "fs", N_("Home folder"), N_("The whole ~. Off (default): the app gets its own private HOME and receives files through the file chooser dialog")),
    ("filesystem_downloads", "fs", N_("Downloads"), N_("XDG downloads folder (follows the system language)")),
    ("filesystem_pictures", "fs", N_("Pictures"), N_("XDG pictures folder")),
    ("filesystem_videos", "fs", N_("Videos"), N_("XDG videos folder. Needed if the app saves its result next to the source file (then it is better to turn off “Portal: file chooser”)")),
    ("filesystem_music", "fs", N_("Music"), N_("XDG music folder")),
    ("filesystem_documents", "fs", N_("Documents"), N_("XDG documents folder")),
    ("network", "net", N_("Network"), N_("Allow network access")),
    ("socket_wayland", "sock", "Wayland", N_("Wayland socket")),
    ("socket_x11", "sock", "X11", N_("Gives access to all windows of the X server — Wayland is safer")),
    ("socket_pulse", "sock", "PulseAudio", N_("Sound")),
    ("socket_pipewire", "sock", "PipeWire", N_("Screen recording and modern audio")),
    ("device_dri", "dev", "GPU (DRI)", "/dev/dri"),
    ("device_kvm", "dev", "KVM", "/dev/kvm"),
    ("device_usb", "dev", "USB", "/dev/bus/usb"),
    ("device_camera", "dev", N_("Cameras"), "/dev/video*"),
    ("portal_settings", "dbus", N_("Portal: appearance"), N_("The system’s light/dark scheme and fonts")),
    ("portal_notifications", "dbus", N_("Portal: notifications"), N_("Showing notifications")),
    ("portal_openuri", "dbus", N_("Portal: open link"), N_("Opening links in the host browser")),
    ("portal_filechooser", "dbus", N_("Portal: file chooser"), N_("The system shows the “Open” and “Save” dialogs; the app only receives the files you pick. New files cannot be created next to the chosen one — for such apps, turn this off and grant access to the needed folder")),
    ("dbus_filemanager", "dbus", N_("File manager: show in folder"), N_("The “Show in folder” button: the app can ask the system file manager to highlight a file. It cannot read or open files this way")),
    ("feature_seccomp", "feat", N_("System call filter"), N_("seccomp: blocks dangerous kernel calls")),
    ("feature_nested_sandbox", "feat", N_("Nested sandboxes"), N_("Needed by Chromium/Electron; turn off for stricter isolation if the app works without them")),
    ("feature_strict_etc", "feat", N_("Strict /etc"), N_("Only the needed files are visible, not the whole /etc")),
    ("feature_disk_tmp", "feat", N_("Temporary files on disk"), N_("AppImage extraction and /var/tmp go to ~/.cache/appseal/tmp instead of RAM")),
]
GROUPS = [
    ("fs", N_("File system"), N_("Access to files")),
    ("net", N_("Network"), N_("Internet access")),
    ("sock", N_("Sockets"), None),
    ("dev", N_("Devices"), None),
    ("dbus", N_("Portals"), N_("D-Bus buses are closed; portals are let through a filter, interface by interface")),
    ("feat", N_("Features"), None),
]
LIST_FIELDS = ("filesystem_custom", "dbus_session_talk", "dbus_session_own", "dbus_system_talk", "env_vars")


def _scaled_texture(path, size=64):
    if GdkPixbuf is None:
        return None
    try:
        pb = GdkPixbuf.Pixbuf.new_from_file_at_scale(str(path), size, size, True)
        return Gdk.Texture.new_for_pixbuf(pb)
    except GLib.Error:
        return None


# Adaptivity: below this width the sidebar and the settings are shown one at a time (as on a phone).
# The minimum window size is 360×294: that is the width of the narrowest phones and what the GNOME HIG recommends.
COLLAPSE_CONDITION = "max-width: 550sp"
MIN_WIDTH, MIN_HEIGHT = 360, 294


# Keyboard shortcuts. The application installs them (Gtk.Application.set_accels_for_action); the same table
# feeds the shortcuts dialog, so the two cannot drift apart.
ACCELERATORS = {
    "win.search": ["<Control>f"],
    "win.refresh": ["<Control>r", "F5"],
    "win.close": ["<Control>w"],
    "app.quit": ["<Control>q"],
    "win.shortcuts": ["<Control>question"],
}
SHORTCUTS = (   # (title, accelerator as shown in the dialog)
    (N_("Search"), "<Control>f"),
    (N_("Refresh list"), "<Control>r"),
    (N_("Close window"), "<Control>w"),
    (N_("Quit"), "<Control>q"),
    (N_("Keyboard Shortcuts"), "<Control>question"),
)
HAVE_SHORTCUTS_DIALOG = hasattr(Adw, "ShortcutsDialog")      # libadwaita 1.8+; without it the menu item is hidden


def build_about_dialog():
    """The «About» dialog (Adw.AboutDialog)."""
    return Adw.AboutDialog(
        application_name="Appseal",
        application_icon=paths.APP_ID,
        developer_name="TamikHui",
        developers=["TamikHui"],
        version=paths.APP_VERSION,
        comments=_("Sandbox permissions for AppImages, like Flatseal"),
        website="https://github.com/TamikHui/Appseal",
        issue_url="https://github.com/TamikHui/Appseal/issues",
        license_type=Gtk.License.GPL_3_0)


def build_shortcuts_dialog():
    """The keyboard shortcuts dialog (Adw.ShortcutsDialog, libadwaita 1.8+)."""
    dialog = Adw.ShortcutsDialog()
    section = Adw.ShortcutsSection(title=_("General"))
    for title, accel in SHORTCUTS:
        section.add(Adw.ShortcutsItem(title=_(title), accelerator=accel))
    dialog.add(section)
    return dialog



def build_missing_folders_dialog(folders):
    """Lists the saved search folders the Flatpak cannot see, with a command that grants each of them."""
    commands = "\n".join("flatpak override --user --filesystem={} {}".format(shlex.quote(os.path.expanduser(f)),
                                                                            paths.APP_ID) for f in folders)
    dialog = Adw.AlertDialog(
        heading=_("Folders without access"),
        body=_("Appseal can only see folders it was granted. Grant them in Flatseal or with the commands below, "
               "then refresh the list. A folder that no longer exists can be removed from the search folders."))
    dialog.add_response("close", _("Close"))
    dialog.set_close_response("close")
    dialog.set_extra_child(Gtk.Label(label=commands, selectable=True, wrap=True, wrap_mode=Pango.WrapMode.CHAR,
                                     xalign=0, css_classes=["monospace"]))
    return dialog


class GlobalRow(Adw.ActionRow):
    """The pinned «All AppImages» row: the settings shared by every application."""
    __gtype_name__ = "AppsealGlobalRow"
    target = ("global",)

    def __init__(self):
        super().__init__(title=_("All AppImages"), subtitle=_("Default shared settings"), activatable=True)
        self.add_prefix(Gtk.Image(icon_name="emblem-system-symbolic"))


class AppRow(Adw.ActionRow):
    """A sidebar row for one AppImage: its info, the title without markup escaping, the icon and the shield."""
    __gtype_name__ = "AppsealAppRow"

    def __init__(self, info, raw_title, protected):
        super().__init__(title=GLib.markup_escape_text(raw_title), subtitle=GLib.markup_escape_text(info["path"]),
                         subtitle_lines=1, title_lines=1, activatable=True)
        self.info = info
        self.raw_title = raw_title
        self.picture = Gtk.Picture(can_shrink=True, content_fit=Gtk.ContentFit.CONTAIN, halign=Gtk.Align.CENTER,
                                   valign=Gtk.Align.CENTER)
        self.picture.set_size_request(32, 32)
        self.add_prefix(self.picture)
        self.shield = Gtk.Image(icon_name="security-high-symbolic", visible=protected,
                                tooltip_text=_("Runs in the sandbox from the menu"))
        self.add_suffix(self.shield)

    @property
    def target(self):
        return ("app", self.info)

    def set_raw_title(self, raw_title):
        self.raw_title = raw_title
        self.set_title(GLib.markup_escape_text(raw_title))


class AppsealWindow(Adw.ApplicationWindow):
    __gtype_name__ = "AppsealWindow"

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.set_default_size(980, 680)
        self.set_size_request(MIN_WIDTH, MIN_HEIGHT)
        self.set_title("Appseal")
        self._infos = []              # the AppImages found
        self._target = None           # None | ("global",) | ("app", info)
        self._overrides = {}          # overrides of the selected layer (changed in place)
        self._parent = Permissions()  # effective permissions of the layer below (to show inherited values)
        self._loading = False         # true while the widgets are being filled from the profile
        self._save_timer = None
        self._meta_generation = 0
        self._switches, self._undo, self._lists = {}, {}, {}
        self._build_ui()
        self._install_actions()
        self.connect("close-request", self._on_close)
        self._load_appimages()

    def _install_actions(self):
        handlers = {"search": self._on_search_action, "refresh": self._on_refresh_action,
                    "close": self._on_close_action, "about": self._on_about_action}
        if HAVE_SHORTCUTS_DIALOG:
            handlers["shortcuts"] = self._on_shortcuts_action
        for name, handler in handlers.items():
            action = Gio.SimpleAction.new(name, None)
            action.connect("activate", handler)
            self.add_action(action)

    def _on_search_action(self, _action, _param):
        self.split.set_show_content(False)       # on a narrow screen the search lives on the list page
        self.search.grab_focus()

    def _on_refresh_action(self, _action, _param):
        self._load_appimages()

    def _on_close_action(self, _action, _param):
        self.close()

    def _on_about_action(self, _action, _param):
        build_about_dialog().present(self)

    def _on_shortcuts_action(self, _action, _param):
        build_shortcuts_dialog().present(self)

    @staticmethod
    def _primary_menu():
        section = Gio.Menu()
        if HAVE_SHORTCUTS_DIALOG:
            section.append(_("Keyboard Shortcuts"), "win.shortcuts")
        section.append(_("About Appseal"), "win.about")
        menu = Gio.Menu()
        menu.append_section(None, section)
        return menu

    # ------------------------------------------------------------------ UI

    def _build_ui(self):
        self.toasts = Adw.ToastOverlay()
        # show_content=False: on a narrow screen the list is visible first; on a wide one the parameter has no effect
        self.split = split = Adw.NavigationSplitView(show_content=False, min_sidebar_width=260,
                                                     max_sidebar_width=360)

        # sidebar: search + list
        sidebar = Adw.NavigationPage(title="AppImage")
        stb = Adw.ToolbarView()
        sheader = Adw.HeaderBar()
        refresh = Gtk.Button(icon_name="view-refresh-symbolic", tooltip_text=_("Refresh list"))
        refresh.connect("clicked", self._on_refresh_action, None)
        sheader.pack_start(refresh)
        sheader.pack_end(Gtk.MenuButton(icon_name="open-menu-symbolic", primary=True, tooltip_text=_("Main Menu"),
                                        menu_model=self._primary_menu()))
        stb.add_top_bar(sheader)
        # a saved search folder the Flatpak cannot see: the list would silently miss its AppImages
        self._missing_dirs = []
        self.banner = Adw.Banner(title=_("Some search folders are not accessible"), button_label=_("Details"))
        self.banner.connect("button-clicked", self._on_missing_folders)
        stb.add_top_bar(self.banner)
        self.search = Gtk.SearchEntry(placeholder_text=_("Search"), margin_start=8, margin_end=8, margin_bottom=6)
        self.search.connect("search-changed", lambda *_: self.app_list.invalidate_filter())
        self.app_list = Gtk.ListBox(selection_mode=Gtk.SelectionMode.SINGLE, css_classes=["navigation-sidebar"])
        self.app_list.set_filter_func(self._filter_row)
        self.app_list.set_header_func(self._row_header)
        self.app_list.connect("row-selected", self._on_row_selected)
        # go to the settings only on a tap, not when a row is selected programmatically; tapping
        # an already selected row (after "Back") must open the settings too
        self.app_list.connect("row-activated", lambda *_: self.split.set_show_content(True))
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        box.append(self.search)
        box.append(Gtk.ScrolledWindow(child=self.app_list, vexpand=True))
        stb.set_content(box)
        sidebar.set_child(stb)

        # content: a placeholder or the settings
        self.content_page = Adw.NavigationPage(title=_("Permissions"))
        ctb = Adw.ToolbarView()
        cheader = Adw.HeaderBar()
        self.btn_reset = Gtk.Button(icon_name="edit-clear-all-symbolic", tooltip_text=_("Reset settings"),
                                    sensitive=False)
        self.btn_reset.connect("clicked", self._on_reset)
        cheader.pack_end(self.btn_reset)
        ctb.add_top_bar(cheader)
        self.stack = Gtk.Stack()
        self.stack.add_named(Adw.StatusPage(
            icon_name=DEFAULT_ICON, title=_("Choose an AppImage"),
            description=_("Choose an app on the left, or “All AppImages” for shared settings. Changes are "
                          "saved immediately.")), "empty")
        self.stack.add_named(self._make_prefs_page(), "prefs")
        ctb.set_content(self.stack)
        self.content_page.set_child(ctb)

        split.set_sidebar(sidebar)
        split.set_content(self.content_page)
        self.toasts.set_child(split)
        self.set_content(self.toasts)

        bp = Adw.Breakpoint.new(Adw.BreakpointCondition.parse(COLLAPSE_CONDITION))
        bp.add_setter(split, "collapsed", True)
        self.add_breakpoint(bp)

    def _make_prefs_page(self):
        page = Adw.PreferencesPage()

        # --- application only: file, integration, launch ---
        self.g_app = Adw.PreferencesGroup(title=_("Application"))
        self.row_file = Adw.ActionRow(title=_("File"), subtitle_selectable=True, subtitle_lines=2)
        self.sw_integrate = Adw.SwitchRow(title=_("Sandbox in the applications menu"))
        self.sw_integrate.connect("notify::active", self._on_integrate)
        self.row_log = Adw.ActionRow(title=_("Launch log"), subtitle_selectable=True, subtitle_lines=2)
        self.btn_log = Gtk.Button(label=_("Open"), valign=Gtk.Align.CENTER)
        self.btn_log.connect("clicked", lambda *_: self._open_log())
        self.row_log.add_suffix(self.btn_log)
        for r in (self.row_file, self.sw_integrate, self.row_log):
            self.g_app.add(r)
        page.add(self.g_app)

        # Keep the frequent, safe action prominent and on its own.
        self.g_actions = Adw.PreferencesGroup()
        self.btn_run = Adw.ButtonRow(title=_("Run"), start_icon_name="media-playback-start-symbolic",
                                     tooltip_text=_("With the current settings; output is written to the log"))
        self.btn_run.add_css_class("suggested-action")
        self.btn_run.connect("activated", self._on_run)
        self.g_actions.add(self.btn_run)
        page.add(self.g_actions)

        # Destructive action is separated from Run and placed at the end of the page.
        self.g_danger = Adw.PreferencesGroup(
            title=_("Application data"),
            description=_("The settings and files the app saved in the sandbox’s private home folder will be deleted. "
                          "Your own files are not affected. This cannot be undone."))
        self.row_data = Adw.ActionRow(
            title=_("Private home folder, used when access to yours is off"), subtitle_lines=2)
        self.g_danger.add(self.row_data)
        self.btn_data = Adw.ButtonRow(title=_("Delete…"), start_icon_name="user-trash-symbolic")
        self.btn_data.add_css_class("destructive-action")
        self.btn_data.connect("activated", self._on_delete_data)
        self.g_danger.add(self.btn_data)

        # --- shared settings only: auto-protection, file handler, language ---
        self.g_global = Adw.PreferencesGroup(
            title=_("Shared settings"),
            description=_("Apply to all AppImages; an app’s own settings override them."))
        self.sw_auto = Adw.SwitchRow(
            title=_("Protect all AppImages automatically"),
            subtitle=_("Every AppImage found gets a sandboxed menu entry, and the regular entries of the same "
                       "app (AppImageLauncher, Gear Lever, etc.) are hidden. Can also be turned off for a "
                       "single app."))
        self.sw_auto.connect("notify::active", self._on_auto)
        self.g_global.add(self.sw_auto)
        self.row_mime = Adw.ActionRow(
            title=_("Open AppImages with Appseal"),
            subtitle=_("Double-clicking in the file manager will run the file in the sandbox. File managers "
                       "that execute the file directly bypass this."))
        self.btn_mime = Gtk.Button(label=_("Make default"), valign=Gtk.Align.CENTER)
        self.btn_mime.connect("clicked", self._on_set_mime)
        self.row_mime.add_suffix(self.btn_mime)
        self.g_global.add(self.row_mime)
        # language: "System default" + the language names in their own language; applies after a restart
        self._lang_codes = [""] + list(i18n.LANGUAGES)
        self.row_lang = Adw.ComboRow(title=_("Language"), subtitle=_("Takes effect after Appseal is restarted"))
        self.row_lang.set_model(Gtk.StringList.new([_("System default")] + list(i18n.LANGUAGES.values())))
        self.row_lang.connect("notify::selected", self._on_language)
        self.g_global.add(self.row_lang)
        page.add(self.g_global)
        self.ed_search = editors.make_dir_editor(self._on_search_dirs, self._choose_folder)
        page.add(self.ed_search)

        # --- switches and lists ---
        groups = {}
        for gid, title, desc in GROUPS:
            g = Adw.PreferencesGroup(title=_(title))
            if desc:
                g.set_description(_(desc))
            groups[gid] = g
        for field, gid, title, subtitle in SWITCHES:
            row = Adw.SwitchRow(title=_(title), subtitle=_(subtitle))
            undo = Gtk.Button(icon_name="edit-undo-symbolic", valign=Gtk.Align.CENTER, css_classes=["flat"],
                              tooltip_text=_("Restore the inherited value"), visible=False)
            undo.connect("clicked", self._on_undo, field)
            row.add_suffix(undo)
            row.connect("notify::active", self._on_switch, field)
            self._switches[field], self._undo[field] = row, undo
            groups[gid].add(row)

        ed = {
            "filesystem_custom": editors.make_folder_editor(lambda items: self._on_list("filesystem_custom", items),
                                                            self._choose_folder),
            "dbus_session_talk": editors.make_dbus_editor(
                _("Session D-Bus: talk to…"), _("Names of services the app is allowed to access."),
                lambda items: self._on_list("dbus_session_talk", items)),
            "dbus_session_own": editors.make_dbus_editor(
                _("Session D-Bus: own names"), _("For example, org.mpris.MediaPlayer2.* to control a media "
                                                  "player."),
                lambda items: self._on_list("dbus_session_own", items)),
            "dbus_system_talk": editors.make_dbus_editor(
                _("System D-Bus: talk to…"), _("The system bus is closed by default."),
                lambda items: self._on_list("dbus_system_talk", items)),
            "env_vars": editors.make_env_editor(lambda items: self._on_list("env_vars", items)),
        }
        self._lists = ed
        groups["fs"].set_name("fs")
        order = [("fs", None), ("net", None), ("sock", None), ("dev", None), ("dbus", None), ("feat", None)]
        for gid, _unused in order:
            page.add(groups[gid])
            if gid == "fs":
                page.add(ed["filesystem_custom"])
            if gid == "dbus":
                for f in ("dbus_session_talk", "dbus_session_own", "dbus_system_talk"):
                    page.add(ed[f])
        page.add(ed["env_vars"])
        page.add(self.g_danger)
        return page

    # ------------------------------------------------------------ list

    def _filter_row(self, row):
        if isinstance(row, GlobalRow):
            return True
        q = self.search.get_text().strip().casefold()
        if not q:
            return True
        info = getattr(row, "info", None)
        title = getattr(row, "raw_title", None) or row.get_title()
        hay = " ".join(filter(None, [title, info["path"] if info else "", info["slug"] if info else ""]))
        return q in hay.casefold()

    @staticmethod
    def _row_header(row, before):
        """The «Applications» section heading goes above the first row after the pinned «All AppImages» row."""
        if isinstance(row, GlobalRow) or not (before is None or isinstance(before, GlobalRow)):
            row.set_header(None)
        elif row.get_header() is None:
            row.set_header(Gtk.Label(label=_("Applications"), xalign=0, margin_start=12, margin_top=10,
                                     margin_bottom=4, css_classes=["caption-heading", "dimmed"]))

    def _load_appimages(self):
        self._flush_now()
        keep = self._target_key()
        self._target = None
        self.stack.set_visible_child_name("empty")
        self.btn_reset.set_sensitive(False)
        while (row := self.app_list.get_row_at_index(0)) is not None:
            self.app_list.remove(row)

        try:
            self._infos = list_appimage_infos(settings.search_dirs())
        except Exception:
            log.exception("Failed to scan AppImages")
            self._infos = []
        self._missing_dirs = unreachable_search_dirs(settings.search_dirs()) if paths.is_flatpak() else []
        self.banner.set_revealed(bool(self._missing_dirs))

        g = GlobalRow()
        self.app_list.append(g)

        if not self._infos:
            self.app_list.append(Adw.ActionRow(title=_("No AppImages found"), subtitle=_("Put files in "
                                                                                       "~/AppImages"),
                                               selectable=False, activatable=False))
        to_select = g if keep == "global" else None
        for info in self._infos:
            try:  # migrate profiles from old IDs and repair the wrappers of moved files
                profiles.migrate_legacy(info)
                profiles.refresh_stale(info)
            except Exception:
                log.exception("Failed to update the integration for %s", info["path"])
            row = self._make_app_row(info)
            self.app_list.append(row)
            if keep == info["hash"]:
                to_select = row
        if to_select:
            self.app_list.select_row(to_select)
        else:
            self.split.set_show_content(False)   # on a narrow screen, do not leave an empty placeholder
        self._auto_protect()
        self._start_meta_worker()

    def _auto_protect(self):
        try:
            result = profiles.sync(self._infos)
        except Exception:
            log.exception("Auto-protection")
            return
        self._refresh_shields()
        if result["protected"] and result["hidden"]:
            self._toast(_("Protected automatically: {protected}; regular menu entries hidden: {hidden}").format(
                protected=len(result["protected"]), hidden=len(result["hidden"])))
        elif result["protected"]:
            self._toast(_("Protected automatically: {protected}").format(protected=len(result["protected"])))
        elif result["hidden"]:
            self._toast(_("Regular menu entries hidden: {hidden}").format(hidden=len(result["hidden"])))

    def _refresh_shields(self):
        for row in self._rows():
            if isinstance(row, AppRow):
                row.shield.set_visible(sandbox.is_integrated(row.info["name"], row.info["hash"]))

    def _on_auto(self, row, _pspec):
        if self._loading:
            return
        settings.set_auto_protect(row.get_active())
        if row.get_active():
            self._auto_protect()
            if self._target and self._target[0] == "app":
                self._update_integration_row()
        else:
            self._toast(_("Auto-protection is off: new AppImages will not appear in the menu on their own"))

    def _on_language(self, row, _pspec):
        if self._loading:
            return
        code = self._lang_codes[row.get_selected()]
        if code == settings.language():
            return
        settings.set_language(code)
        self._toast(_("Restart Appseal to change the language"))

    def _make_app_row(self, info):
        meta = appimage_meta.cached(info["hash"], info["path"])
        raw = (meta or {}).get("name") or info["name"]
        row = AppRow(info, raw, sandbox.is_integrated(info["name"], info["hash"]))
        self._set_row_icon(row, meta)
        tip = info["path"] + "".join("\n" + _("(copy: {path})").format(path=c) for c in info["copies"])
        row.set_tooltip_text(tip)
        return row

    def _set_row_icon(self, row, meta):
        icon = appimage_meta.icon_file(row.info["hash"], meta)
        tex = _scaled_texture(icon) if icon else None
        if tex:
            row.picture.set_paintable(tex)
        else:
            row.picture.set_paintable(Gtk.IconTheme.get_for_display(self.get_display()).lookup_icon(
                DEFAULT_ICON, None, 32, self.get_scale_factor(), Gtk.TextDirection.NONE, 0))

    def _rows(self):
        i = 0
        while (r := self.app_list.get_row_at_index(i)) is not None:
            yield r
            i += 1

    # ------------------------------------------------ names and icons (background)

    def _start_meta_worker(self):
        self._meta_generation += 1
        gen = self._meta_generation
        todo = [i for i in self._infos
                if appimage_meta.cached(i["hash"], i["path"]) is None
                and os.access(i["path"], os.X_OK)]
        if not todo:
            return

        def work():
            for info in todo:
                if gen != self._meta_generation:
                    return
                appimage_meta.extract(info["path"], info["hash"])
                GLib.idle_add(self._on_meta_ready, gen, info)
        threading.Thread(target=work, daemon=True).start()

    def _on_meta_ready(self, gen, info):
        if gen != self._meta_generation:
            return False
        meta = appimage_meta.cached(info["hash"], info["path"])
        for row in self._rows():
            if isinstance(row, AppRow) and row.info["hash"] == info["hash"]:
                row.set_raw_title((meta or {}).get("name") or info["name"])
                self._set_row_icon(row, meta)
                if self._target and self._target[0] == "app" and self._target[1]["hash"] == info["hash"]:
                    self.content_page.set_title(row.raw_title)
        if meta and sandbox.is_integrated(info["name"], info["hash"]):
            try:
                profiles.apply(info)      # pull the name and icon into the menu entry
            except OSError:
                log.exception("apply after metadata extraction")
        return False

    # -------------------------------------------------------------- selection

    def _target_key(self):
        if not self._target:
            return None
        return "global" if self._target[0] == "global" else self._target[1]["hash"]

    def _on_row_selected(self, lb, row):
        self._flush_now()
        target = getattr(row, "target", None)
        if target is None:
            self._target = None
            self.stack.set_visible_child_name("empty")
            self.btn_reset.set_sensitive(False)
            return
        self._target = target
        if target[0] == "global":
            self._overrides = dict(profiles.load_global().overrides)
            self._parent = Permissions()
            self.content_page.set_title(_("All AppImages"))
        else:
            info = target[1]
            self._overrides = dict(profiles.load_app(info["hash"]).overrides)
            self._parent = profiles.global_effective()
            self.content_page.set_title(row.raw_title)
        self._populate()
        self.btn_reset.set_sensitive(True)
        self.stack.set_visible_child_name("prefs")

    def _populate(self):
        """Fills the widgets from self._overrides / self._parent without triggering a save."""
        is_app = self._target[0] == "app"
        self.g_app.set_visible(is_app)
        self.g_actions.set_visible(is_app)
        self.g_danger.set_visible(is_app)
        self.g_global.set_visible(not is_app)
        self.ed_search.set_visible(not is_app)
        self._loading = True
        try:
            for field, sw in self._switches.items():
                sw.set_active(self._value(field))
                self._undo[field].set_visible(field in self._overrides)
            for field, ed in self._lists.items():
                own, inherited = self._list_values(field)
                ed.set_items(own, inherited)
            if is_app:
                info = self._target[1]
                extra = " " + _("(+ {count} more)").format(count=len(info["copies"])) if info["copies"] else ""
                self.row_file.set_subtitle(GLib.markup_escape_text(info["path"] + extra))
                self._update_integration_row()
                self._update_log_and_data_rows()
            else:
                self.ed_search.set_items(settings.search_dirs(), [])
                self.sw_auto.set_active(settings.auto_protect())
                self.row_lang.set_selected(self._lang_codes.index(settings.language()))
                self.btn_mime.set_sensitive(False)
                self.btn_mime.set_label(_("Checking…"))
                threading.Thread(target=lambda: GLib.idle_add(self._show_mime, mimeassoc.is_default()),
                                 daemon=True).start()
        finally:
            self._loading = False
        self._update_dependent_rows()

    def _show_mime(self, is_default):
        self.btn_mime.set_sensitive(not is_default)
        self.btn_mime.set_label(_("Already the default") if is_default else _("Make default"))
        return False

    def _value(self, field):
        return self._overrides.get(field, getattr(self._parent, field))

    def _list_values(self, field):
        own = self._overrides.get(field, [] if field != "env_vars" else {})
        inherited = getattr(self._parent, field)
        if field == "env_vars":
            return list(own.items()), list(inherited.items())
        return [dict(i) if isinstance(i, dict) else i for i in own], list(inherited)

    def _update_integration_row(self):
        info = self._target[1]
        on = sandbox.is_integrated(info["name"], info["hash"])
        self.sw_integrate.set_active(on)
        self._refresh_shields()
        w = sandbox.wrapper_path(info["hash"], info["name"])
        self.sw_integrate.set_subtitle(_("Installed: {path}").format(path=w) if on else
                                       _("Turned off by you: no menu entry is created, and none will be "
                                         "created automatically"))

    def _update_dependent_rows(self):
        home_on = self._value("filesystem_home")
        for f in ("filesystem_downloads", "filesystem_pictures", "filesystem_videos", "filesystem_music", "filesystem_documents"):
            self._switches[f].set_sensitive(not home_on)
        self._switches["feature_nested_sandbox"].set_sensitive(self._value("feature_seccomp"))

    # --------------------------------------------------- changes and saving

    def _on_switch(self, row, _pspec, field):
        if self._loading or not self._target:
            return
        value = row.get_active()
        if value == getattr(self._parent, field):
            # the original value is back: there is no override anymore, and the "reset" arrow disappears
            self._overrides.pop(field, None)
        else:
            self._overrides[field] = value
        self._undo[field].set_visible(field in self._overrides)
        self._update_dependent_rows()
        self._schedule_save()

    def _on_undo(self, _btn, field):
        self._overrides.pop(field, None)
        self._loading = True
        try:
            self._switches[field].set_active(getattr(self._parent, field))
        finally:
            self._loading = False
        self._undo[field].set_visible(False)
        self._update_dependent_rows()
        self._schedule_save()

    def _on_list(self, field, items):
        if self._loading or not self._target:
            return
        if field == "env_vars":
            items = dict(items)
        if items:
            self._overrides[field] = items
        else:
            self._overrides.pop(field, None)
        self._schedule_save()

    def _schedule_save(self):
        if self._save_timer:
            GLib.source_remove(self._save_timer)
        self._save_timer = GLib.timeout_add(SAVE_DELAY_MS, self._flush)

    def _flush_now(self):
        if self._save_timer:
            GLib.source_remove(self._save_timer)
            self._flush()

    def _flush(self):
        """Writes the profile and, if integration is on, regenerates the wrapper right away."""
        self._save_timer = None
        if not self._target:
            return False
        try:
            if self._target[0] == "global":
                profiles.save_global(profiles.Profile(self._overrides))
                profiles.refresh_integrated(self._infos)
            else:
                info = self._target[1]
                profiles.save_app(info["hash"], profiles.Profile(self._overrides))
                if sandbox.is_integrated(info["name"], info["hash"]):
                    profiles.apply(info)
        except OSError as e:
            log.exception("Saving settings")
            self._toast(_("Could not save: {error}").format(error=e))
        return False

    def _on_close(self, *_args):
        self._flush_now()
        return False

    # --------------------------------------------------------------- actions

    def _toast(self, text):
        self.toasts.add_toast(Adw.Toast(title=text, timeout=5))

    def _toast_failed(self, info, rc, log_file):
        toast = Adw.Toast(title=_("{name}: exited with code {code}").format(
                              name=GLib.markup_escape_text(info["name"]), code=rc),
                          button_label=_("Open log"), timeout=0)
        toast.connect("button-clicked", lambda *_: self._open_log(info["hash"]))
        self.toasts.add_toast(toast)
        return False

    def _open_log(self, app_hash=None):
        app_hash = app_hash or (self._target[1]["hash"] if self._target and self._target[0] == "app" else None)
        if not app_hash:
            return
        log_file = paths.log_path(app_hash)
        if not log_file.exists():
            self._toast(_("No log yet: the app has not been launched from here"))
            return
        Gtk.FileLauncher.new(Gio.File.new_for_path(str(log_file))).launch(self, None, None)

    def _update_log_and_data_rows(self):
        info = self._target[1]
        log_file = paths.log_path(info["hash"])
        self.row_log.set_subtitle(GLib.markup_escape_text(str(log_file)) if log_file.exists()
                                  else _("Appears after launching with the “Run” button"))
        self.btn_log.set_sensitive(log_file.exists())
        data = paths.appdata_dir(info["hash"])
        size = _dir_size(data) if data.is_dir() else None
        self.btn_data.set_sensitive(size is not None)
        self.row_data.set_subtitle(_("No saved data") if size is None
                                   else _("Using {size} in {path}").format(
                                       size=_human_size(size), path=GLib.markup_escape_text(str(data))))

    def _on_delete_data(self, _btn):
        if not self._target or self._target[0] != "app":
            return
        info = self._target[1]
        dialog = Adw.AlertDialog(
            heading=_("Delete application data?"),
            body=_("The settings and files the app saved in the sandbox’s private home folder will be deleted. "
                   "Your own files are not affected. This cannot be undone."))
        dialog.add_response("cancel", _("Cancel"))
        dialog.add_response("delete", _("Delete"))
        dialog.set_response_appearance("delete", Adw.ResponseAppearance.DESTRUCTIVE)
        dialog.set_default_response("cancel")
        dialog.set_close_response("cancel")

        def done(dlg, result):
            if dlg.choose_finish(result) != "delete":
                return
            try:
                shutil.rmtree(paths.appdata_dir(info["hash"]))
                self._toast(_("Application data deleted"))
            except OSError as e:
                self._toast(_("Could not delete: {error}").format(error=e))
            if self._target and self._target[0] == "app" and self._target[1]["hash"] == info["hash"]:
                self._update_log_and_data_rows()
        dialog.choose(self, None, done)

    def _on_missing_folders(self, _banner):
        build_missing_folders_dialog(self._missing_dirs).present(self)

    def _on_search_dirs(self, dirs):
        settings.set_search_dirs(dirs)
        self._load_appimages()

    def _current_perms(self):
        return apply_overrides(self._parent, self._overrides)

    def _on_integrate(self, row, _pspec):
        if self._loading or not self._target or self._target[0] != "app":
            return
        info = self._target[1]
        self._flush_now()
        try:
            if row.get_active():
                if not sandbox.ensure_executable(info["path"]):
                    self._toast(_("No permission to execute, and it could not be set"))
                    self._loading = True
                    row.set_active(False)
                    self._loading = False
                    return
                settings.set_opted_out(info["hash"], False)
                profiles.save_app(info["hash"], profiles.Profile(self._overrides))
                _entry, d = profiles.apply(info)
                self._toast(_("Menu entry created: {name}").format(name=d.name))
            else:
                settings.set_opted_out(info["hash"], True)       # the automation will no longer turn it on by itself
                profiles.unprotect(info)
                self._toast(_("Sandbox turned off: the app runs as usual again"))
        except OSError as e:
            log.exception("integrate")
            self._toast(_("Error: {error}").format(error=e))
        self._update_integration_row()

    def _on_run(self, _btn):
        if not self._target or self._target[0] != "app":
            return
        info = self._target[1]
        if not sandbox.ensure_executable(info["path"]):
            self._toast(_("No permission to execute, and it could not be set"))
            return
        try:
            script = profiles.run_script(info, self._current_perms())
            log_file = paths.log_path(info["hash"])
            proc = sandbox.spawn(script, log_file)
        except OSError as e:
            log.exception("run")
            self._toast(_("Could not launch: {error}").format(error=e))
            return
        self._toast(_("Launched in the sandbox"))

        def wait():
            rc = proc.wait()
            if rc != 0:
                GLib.idle_add(self._toast_failed, info, rc, log_file)
        threading.Thread(target=wait, daemon=True).start()

    def _on_set_mime(self, btn):
        btn.set_sensitive(False)

        def work():
            ok = mimeassoc.set_default()
            GLib.idle_add(self._after_mime, ok)
        threading.Thread(target=work, daemon=True).start()

    def _after_mime(self, ok):
        self._toast(_("Appseal is now the handler for AppImage files") if ok else _("Could not set the handler"))
        self._show_mime(ok)
        return False

    def _choose_folder(self, callback):
        dialog = Gtk.FileDialog(title=_("Choose a folder"))

        def done(dlg, result):
            try:
                folder = dlg.select_folder_finish(result)
            except GLib.Error:
                return
            path = folder.get_path()
            if path:
                callback(editors.display_path(path))
        dialog.select_folder(self, None, done)

    def _on_reset(self, _btn):
        if not self._target:
            return
        is_global = self._target[0] == "global"
        dialog = Adw.AlertDialog(
            heading=_("Reset settings?"),
            body=(_("Shared settings will return to their defaults.") if is_global else
                  _("This app’s settings will return to the shared values. The menu entry and app data will "
                    "remain.")))
        dialog.add_response("cancel", _("Cancel"))
        dialog.add_response("reset", _("Reset"))
        dialog.set_response_appearance("reset", Adw.ResponseAppearance.DESTRUCTIVE)
        dialog.set_default_response("cancel")
        dialog.set_close_response("cancel")

        def done(dlg, result):
            if dlg.choose_finish(result) != "reset":
                return
            self._overrides.clear()
            self._populate()
            self._schedule_save()
            self._flush_now()
            self._toast(_("Settings reset"))

        dialog.choose(self, None, done)


# Compatibility: the list of fields the window treats as boolean switches.
assert all(f in BOOL_FIELDS for f, *_rest in SWITCHES)
