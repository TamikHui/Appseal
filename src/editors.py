"""Редакторы списков для окна настроек: папки, переменные окружения, имена D-Bus."""
import os
import pathlib

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gtk  # noqa: E402

import settings  # noqa: E402
from appimage_manager import SEARCH_DIRS  # noqa: E402
from i18n import _  # noqa: E402
from permissions import ENV_NAME_RE, valid_dbus_name  # noqa: E402


# ------------------------------------------------------- разбор введённого

def parse_dbus_name(text):
    text = text.strip()
    return text if valid_dbus_name(text) else None


def parse_env(text):
    key, sep, value = text.partition("=")
    key = key.strip()
    if not sep or not ENV_NAME_RE.match(key) or "\x00" in value:
        return None
    return (key, value)


def parse_folder(text):
    path = text.strip()
    if not path or "\n" in path:
        return None
    if path.startswith("~") and not (path == "~" or path.startswith("~/")):
        return None
    if not (path.startswith("/") or path == "~" or path.startswith("~/")):
        return None
    return {"path": path, "mode": "ro"}


def display_path(path: str) -> str:
    """Папки внутри HOME сохраняем как ~/..., чтобы профиль не зависел от имени пользователя."""
    home = str(pathlib.Path.home())
    if path == home:
        return "~"
    if path.startswith(home + os.sep):
        return "~/" + path[len(home) + 1:]
    return path


# --------------------------------------------------------------- виджет

class ListEditor(Adw.PreferencesGroup):
    """Список записей с полем добавления. Записи из общих настроек показываются, но не правятся.

    parse(text) -> запись | None; key(запись) -> уникальный ключ; render(запись) -> (заголовок, подзаголовок);
    on_change(список_своих_записей) вызывается после каждого изменения.
    Если задан `toggle_mode`, у записи-словаря появляется переключатель «запись разрешена».
    """

    def __init__(self, title, description, placeholder, parse, render, on_change,
                 key=lambda x: x, toggle_mode=False, chooser=None):
        super().__init__(title=title)
        if description:
            self.set_description(description)
        self._parse, self._render, self._on_change = parse, render, on_change
        self._key, self._toggle_mode = key, toggle_mode
        self._own, self._inherited, self._rows = [], [], []

        self._entry = Adw.EntryRow(title=placeholder, show_apply_button=True)
        self._entry.connect("apply", self._on_apply)
        self._entry.connect("changed", lambda e: e.remove_css_class("error"))
        if chooser:
            btn = Gtk.Button(icon_name="folder-open-symbolic", valign=Gtk.Align.CENTER,
                             tooltip_text=_("Choose folder…"), css_classes=["flat"])
            btn.connect("clicked", lambda *_: chooser(self._add))
            self._entry.add_suffix(btn)
        self.add(self._entry)

    # ----------------------------------------------------------- состояние

    def set_items(self, own, inherited):
        self._own, self._inherited = list(own), list(inherited)
        self._rebuild()

    def items(self):
        return list(self._own)

    def _rebuild(self):
        for r in self._rows:
            self.remove(r)
        self._rows.clear()
        own_keys = {self._key(i) for i in self._own}
        for item in self._inherited:
            if self._key(item) in own_keys:
                continue
            title, subtitle = self._render(item)
            note = _("from global settings")
            row = Adw.ActionRow(title=title, subtitle=f"{subtitle} · {note}" if subtitle else note,
                                title_lines=1, css_classes=["dim-label"])
            self._append(row)
        for item in self._own:
            title, subtitle = self._render(item)
            row = Adw.ActionRow(title=title, subtitle=subtitle, title_lines=1)
            if self._toggle_mode and isinstance(item, dict):
                tb = Gtk.ToggleButton(icon_name="document-edit-symbolic", valign=Gtk.Align.CENTER,
                                      active=item.get("mode") == "rw", css_classes=["flat"],
                                      tooltip_text=_("Allow writing"))
                tb.connect("toggled", self._on_toggle, item)
                row.add_suffix(tb)
            rm = Gtk.Button(icon_name="user-trash-symbolic", valign=Gtk.Align.CENTER,
                            tooltip_text=_("Remove"), css_classes=["flat"])
            rm.connect("clicked", self._on_remove, item)
            row.add_suffix(rm)
            self._append(row)

    def _append(self, row):
        self.add(row)
        self._rows.append(row)

    # -------------------------------------------------------------- события

    def _add(self, text_or_item):
        item = self._parse(text_or_item) if isinstance(text_or_item, str) else text_or_item
        if item is None:
            self._entry.add_css_class("error")
            return False
        if self._key(item) not in {self._key(i) for i in self._own}:
            self._own.append(item)
            self._rebuild()
            self._on_change(self.items())
        return True

    def _on_apply(self, entry):
        if self._add(entry.get_text()):
            entry.set_text("")

    def _on_remove(self, _btn, item):
        self._own = [i for i in self._own if self._key(i) != self._key(item)]
        self._rebuild()
        self._on_change(self.items())

    def _on_toggle(self, btn, item):
        item["mode"] = "rw" if btn.get_active() else "ro"
        self._rebuild()
        self._on_change(self.items())


def make_folder_editor(on_change, chooser):
    return ListEditor(
        _("Custom folders"), _("Extra access to folders. ~ is the home folder; the pencil allows writing."),
        _("Path, e.g. ~/Music"), parse_folder,
        lambda f: (f["path"], _("read and write") if f["mode"] == "rw" else _("read only")),
        on_change, key=lambda f: f["path"], toggle_mode=True, chooser=chooser)


def parse_dir(text):
    text = text.strip()
    return text if settings.valid_dir(text) else None


def make_dir_editor(on_change, chooser):
    return ListEditor(
        _("AppImage search folders"),
        _("In addition to {dirs}. ~ is the home folder.").format(dirs=", ".join(SEARCH_DIRS)),
        _("Path, e.g. ~/Games"), parse_dir, lambda p: (p, ""), on_change, chooser=chooser)


def make_env_editor(on_change):
    return ListEditor(
        _("Environment variables"), None, _("NAME=value"), parse_env,
        lambda kv: (kv[0], kv[1]), on_change, key=lambda kv: kv[0])


def make_dbus_editor(title, description, on_change):
    return ListEditor(title, description, _("Name, e.g. org.freedesktop.Notifications"),
                      parse_dbus_name, lambda n: (n, ""), on_change)
