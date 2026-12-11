"""Hiding "bypassing" menu entries.

AppImage managers (AppImageLauncher, Gear Lever, etc.) create their own entries in
~/.local/share/applications that launch the file directly, bypassing the sandbox. When an application
has an Appseal entry, such entries are marked `NoDisplay=true` (they disappear from the menu), and the
original file is saved in ~/.local/share/appseal/hidden-entries/<id>/ and restored when protection is turned off.
Files are not deleted; other tools' entries outside ~/.local/share/applications are not touched.
"""
import json
import logging
import os
import pathlib
import shlex
import shutil

import appseal_paths as paths

log = logging.getLogger(__name__)
OWN_PREFIXES = ("appseal-", paths.APP_ID)
MAX_SIZE = 256 * 1024


# --------------------------------------------------------------- parsing .desktop

def _main_section_value(text: str, key: str):
    in_main = False
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("["):
            in_main = s == "[Desktop Entry]"
        elif in_main and "=" in s:
            k, _, v = s.partition("=")
            if k.strip() == key:
                return v.strip()
    return None


def exec_targets(text: str) -> list:
    """The real paths that Exec/TryExec of the main section point to."""
    found = []
    for key in ("Exec", "TryExec"):
        value = _main_section_value(text, key)
        if not value:
            continue
        try:
            tokens = shlex.split(value)
        except ValueError:
            tokens = value.split()
        for tok in tokens:
            if tok.startswith(("/", "~")):
                try:
                    found.append(os.path.realpath(os.path.expanduser(tok)))
                except (OSError, ValueError):
                    pass
    return found


def _with_key(text: str, key: str, value: str) -> str:
    """The entry text with key=value set in [Desktop Entry] (everything else unchanged)."""
    lines = text.splitlines(keepends=True)
    out, in_main, done, header = [], False, False, None
    for line in lines:
        s = line.strip()
        if s.startswith("["):
            in_main = s == "[Desktop Entry]"
            if in_main and header is None:
                header = len(out)
        elif in_main and "=" in s and s.partition("=")[0].strip() == key:
            if not done:
                out.append(f"{key}={value}\n")
                done = True
            continue
        out.append(line)
    if not done:
        if header is None:
            return text
        out.insert(header + 1, f"{key}={value}\n")
    return "".join(out)


def _hidden_text(original: str) -> str:
    return _with_key(original, "NoDisplay", "true")


# ------------------------------------------------------------------- manifest

def _manifest_path(app_hash: str) -> pathlib.Path:
    return paths.hidden_entries_dir(app_hash) / "manifest.json"


def _load_manifest(app_hash: str) -> dict:
    try:
        data = json.loads(_manifest_path(app_hash).read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def _backup_path(app_hash: str, filename: str) -> pathlib.Path:
    return paths.hidden_entries_dir(app_hash) / (filename + ".orig")


# ----------------------------------------------------------------- actions

def find_foreign(infos) -> dict:
    """{application hash: [paths of other tools' entries]} for entries whose Exec leads to the application's file."""
    wanted = {}
    for info in infos:
        for p in [info["path"], *info.get("copies", [])]:
            wanted[os.path.realpath(p)] = info["hash"]
    result = {}
    try:
        entries = sorted(paths.desktop_dir().glob("*.desktop"))
    except OSError:
        return result
    for entry in entries:
        if entry.name.startswith(OWN_PREFIXES) or entry.is_symlink():
            continue
        try:
            if entry.stat().st_size > MAX_SIZE:
                continue
            text = entry.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for target in exec_targets(text):
            if target in wanted:
                result.setdefault(wanted[target], []).append(entry)
                break
    return result


def hide_foreign(infos) -> list:
    """Hides other tools' entries for the given applications. Returns the list of (newly) hidden entries."""
    newly = []
    for app_hash, entries in find_foreign(infos).items():
        manifest = _load_manifest(app_hash)
        for entry in entries:
            try:
                current = entry.read_text(encoding="utf-8", errors="replace")
                backup = _backup_path(app_hash, entry.name)
                known = entry.name in manifest and backup.exists()
                if known and current == _hidden_text(backup.read_text(encoding="utf-8")):
                    continue                              # already hidden by us
                if _main_section_value(current, "NoDisplay") == "true" and not known:
                    continue                              # hidden by the user or another program: not our business
                paths.atomic_write(backup, current)       # a fresh original (the entry may have been recreated)
                manifest[entry.name] = {"original": str(entry)}
                paths.atomic_write(_manifest_path(app_hash), json.dumps(manifest, indent=2, ensure_ascii=False))
                paths.atomic_write(entry, _hidden_text(current))
                newly.append(entry)
            except OSError:
                log.exception("Failed to hide the menu entry %s", entry)
    return newly


def restore(app_hash: str) -> list:
    """Restores an application's hidden entries. If an entry has been changed or deleted since, it is left alone."""
    restored = []
    for name in list(_load_manifest(app_hash)):
        entry = paths.desktop_dir() / name
        backup = _backup_path(app_hash, name)
        try:
            original = backup.read_text(encoding="utf-8")
            if entry.exists() and entry.read_text(encoding="utf-8", errors="replace") == _hidden_text(original):
                paths.atomic_write(entry, original)
                restored.append(entry)
        except OSError:
            log.exception("Failed to restore the menu entry %s", name)
    try:
        shutil.rmtree(paths.hidden_entries_dir(app_hash))
    except OSError:
        pass
    return restored
