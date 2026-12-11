"""The AppImage permission model.

`Permissions` is the final ("effective") set of rights from which the
wrapper is built. What is stored is not the final values but only the overrides
(`overrides`): built-in values -> shared settings (global) -> the application's
settings. Storage is in profiles.py, building the bwrap command is in sandbox.py.
"""
import copy
import dataclasses
import re
from dataclasses import dataclass, field

ENV_NAME_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
# A name on the D-Bus bus; the ".*" suffix is allowed (as in xdg-dbus-proxy).
DBUS_NAME_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_-]*(\.[A-Za-z0-9_-]+)+(\.\*)?$")

NAME_LIST_FIELDS = ("dbus_session_talk", "dbus_session_own", "dbus_system_talk")


def valid_dbus_name(name) -> bool:
    return isinstance(name, str) and len(name) <= 255 and bool(DBUS_NAME_RE.match(name))


def _clean_custom(value) -> list:
    """[{"path": "/mnt/data", "mode": "rw"|"ro"}] — everything else is dropped."""
    out, seen = [], set()
    if not isinstance(value, list):
        return out
    for item in value:
        if not isinstance(item, dict):
            continue
        path = item.get("path")
        if not isinstance(path, str) or not path or "\n" in path or "\x00" in path or path in seen:
            continue
        if not (path.startswith("/") or path == "~" or path.startswith("~/")):
            continue  # relative paths make no sense in the sandbox
        seen.add(path)
        out.append({"path": path, "mode": "rw" if item.get("mode") == "rw" else "ro"})
    return out


def _clean_names(value) -> list:
    out = []
    if isinstance(value, list):
        for n in value:
            if valid_dbus_name(n) and n not in out:
                out.append(n)
    return out


def _clean_env(value) -> dict:
    if not isinstance(value, dict):
        return {}
    return {
        k: str(v)
        for k, v in value.items()
        if isinstance(k, str) and ENV_NAME_RE.match(k) and "\x00" not in str(v)
    }


@dataclass
class Permissions:
    # --- file system ---
    filesystem_home: bool = False       # by default the application gets its own private HOME
    filesystem_downloads: bool = True
    filesystem_pictures: bool = False
    filesystem_videos: bool = False     # needed by applications that save the result next to the source video
    filesystem_music: bool = False
    filesystem_documents: bool = False
    filesystem_custom: list = field(default_factory=list)
    # --- network ---
    network: bool = True
    # --- sockets ---
    socket_wayland: bool = True
    socket_x11: bool = True
    socket_pulse: bool = True
    socket_pipewire: bool = False
    # --- devices ---
    device_dri: bool = True
    device_kvm: bool = False
    device_usb: bool = False
    device_camera: bool = False
    # --- the D-Bus bus (through xdg-dbus-proxy with filtering) ---
    dbus_session_talk: list = field(default_factory=list)
    dbus_session_own: list = field(default_factory=list)
    dbus_system_talk: list = field(default_factory=list)
    portal_settings: bool = False       # theme, light/dark color scheme
    portal_notifications: bool = False  # notifications
    portal_openuri: bool = False        # open a link in the host's browser
    portal_filechooser: bool = True     # "Open/Save" dialogs through the portal: the application sees only the selected files
    dbus_filemanager: bool = False      # "Show in folder": a request to the host's file manager (org.freedesktop.FileManager1)
    # --- features ---
    feature_seccomp: bool = True
    feature_nested_sandbox: bool = True   # Chromium/Electron build their own sandbox
    feature_strict_etc: bool = False      # only the needed files instead of the whole /etc
    feature_disk_tmp: bool = True         # /var/tmp and AppImage extraction go on disk, not in RAM
    env_vars: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return dataclasses.asdict(self)

    @classmethod
    def from_dict(cls, d) -> "Permissions":
        """Robust parsing: unknown keys and values of the wrong type are ignored."""
        return apply_overrides(cls(), sanitize_overrides(d))


BOOL_FIELDS = tuple(f.name for f in dataclasses.fields(Permissions) if f.type is bool or f.type == "bool")
ALL_FIELDS = tuple(f.name for f in dataclasses.fields(Permissions))


def sanitize_overrides(d) -> dict:
    """Keeps only the known fields that have valid values."""
    out = {}
    if not isinstance(d, dict):
        return out
    for name in ALL_FIELDS:
        if name not in d:
            continue
        v = d[name]
        if name in BOOL_FIELDS:
            if isinstance(v, bool):
                out[name] = v
        elif name == "filesystem_custom":
            out[name] = _clean_custom(v)
        elif name in NAME_LIST_FIELDS:
            out[name] = _clean_names(v)
        elif name == "env_vars":
            out[name] = _clean_env(v)
    return out


def apply_overrides(base: Permissions, overrides: dict) -> Permissions:
    """Applies the overrides on top of `base`; boolean values are replaced,
    lists are merged (folders by path, the higher layer wins), dictionaries are extended."""
    p = copy.deepcopy(base)
    for name, v in sanitize_overrides(overrides).items():
        if name in BOOL_FIELDS:
            setattr(p, name, v)
        elif name == "filesystem_custom":
            by_path = {c["path"]: c for c in p.filesystem_custom}
            for c in v:
                by_path[c["path"]] = c
            p.filesystem_custom = list(by_path.values())
        elif name in NAME_LIST_FIELDS:
            cur = getattr(p, name)
            setattr(p, name, cur + [n for n in v if n not in cur])
        elif name == "env_vars":
            p.env_vars = {**p.env_vars, **v}
    return p


def diff_from_defaults(p: Permissions) -> dict:
    """The overrides that turn the built-in values into `p`."""
    defaults = Permissions()
    out = {}
    for name in ALL_FIELDS:
        v = getattr(p, name)
        if v != getattr(defaults, name):
            out[name] = copy.deepcopy(v)
    return out
