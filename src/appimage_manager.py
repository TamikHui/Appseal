"""Finding AppImages and identifying them in a stable way."""
import hashlib
import os
import pathlib
import re

import appseal_paths as paths
import settings

SEARCH_DIRS = ["~/AppImages", "~/Applications", "~/Downloads", "~/Загрузки", "~/.local/bin"]


# File name tokens that do not belong to the application itself.
_NOISE_WORDS = {
    "x8664", "amd64", "x64", "x86", "aarch64", "arm64", "armhf", "arm", "i386", "i686",
    "linux", "linux64", "linux32", "gnulinux", "appimage", "glibc", "latest", "stable", "portable",
}
_VERSION_RE = re.compile(r"^v?\d+(\.\w+)*$")           # 5.2.2, v1.0, 130.0a1, 20240101
_GLIBC_RE = re.compile(r"^glibc[\d.]*$", re.I)
_PRERELEASE_RE = re.compile(r"^(rc|alpha|beta|b|a)\d+$", re.I)
_HASH_RE = re.compile(r"^(?=.*\d)(?=.*[a-f])[0-9a-f]{7,40}$", re.I)   # a git hash in the name


def split_name(stem: str):
    """An AppImage name without the version, architecture and other noise: (tokens, slug).

    Obsidian-1.5.3.AppImage, obsidian-1.6.0-x86_64.AppImage -> one application, "obsidian".
    """
    cleaned = re.sub(r"(?i)x86[-_]64", "x8664", stem)
    tokens = [t for t in re.split(r"[-_ ]+", cleaned) if t]
    keep = [
        t for t in tokens
        if t.lower() not in _NOISE_WORDS and not _VERSION_RE.match(t)
        and not _GLIBC_RE.match(t) and not _PRERELEASE_RE.match(t) and not _HASH_RE.match(t)
    ]
    if not keep:               # the whole name is "noise" (for example, "2048.AppImage"): take it as is
        keep = tokens or [stem]
    return keep, "-".join(t.lower() for t in keep)


def app_id(slug: str) -> str:
    """A stable application ID: it depends on neither the path, nor the version, nor the size."""
    return hashlib.sha256(f"v2:{slug}".encode()).hexdigest()[:16]


def legacy_hash(p: str) -> str:
    """The ID used by earlier versions (file name + size). Needed only to migrate profiles."""
    path = pathlib.Path(p)
    try:
        key = f"{path.name}:{path.stat().st_size}"
    except OSError:
        key = path.name
    return hashlib.sha256(key.encode()).hexdigest()[:16]


def hash_path(p: str) -> str:
    """The ID from a file path."""
    return app_id(split_name(_stem(pathlib.Path(p).name))[1])


def _stem(filename: str) -> str:
    return filename[:-len(".appimage")] if filename.lower().endswith(".appimage") else filename


def _xdg_download_dir():
    """The localized downloads folder (on a Russian system it is "Загрузки")."""
    try:
        from gi.repository import GLib
        d = GLib.get_user_special_dir(GLib.UserDirectory.DIRECTORY_DOWNLOAD)
        return d or None
    except Exception:  # GLib is unavailable (tests, bare Python)
        return None


def _is_appimage_name(name: str) -> bool:
    return name.lower().endswith(".appimage")


def _scan(directory: pathlib.Path):
    """*.AppImage files in a folder and in its first-level subfolders."""
    try:
        entries = list(directory.iterdir())
    except OSError:
        return
    for e in entries:
        try:
            if e.is_file() and _is_appimage_name(e.name):
                yield e
            elif e.is_dir():
                for sub in e.iterdir():
                    if sub.is_file() and _is_appimage_name(sub.name):
                        yield sub
        except OSError:
            continue



def unreachable_search_dirs(dirs):
    """The saved search folders that cannot be read. In the Flatpak that is a folder outside the granted
    --filesystem paths (the sandbox does not show it at all) or a folder that was deleted."""
    return [d for d in dirs if not os.path.isdir(os.path.expanduser(d))]

def find_appimages(extra_dirs=None):
    dirs = list(SEARCH_DIRS)
    xdg = _xdg_download_dir()
    if xdg:
        dirs.append(xdg)
    dirs += list(settings.search_dirs() if extra_dirs is None else extra_dirs)

    seen_dirs, found = set(), {}
    for d in dirs:
        d = pathlib.Path(os.path.expanduser(str(d)))
        try:
            key = str(d.resolve())
        except OSError:
            key = str(d)
        if key in seen_dirs or not d.is_dir():
            continue
        seen_dirs.add(key)
        for f in _scan(d):
            try:
                found[str(f.resolve())] = f
            except OSError:
                found[str(f)] = f
    return sorted(found.values(), key=lambda p: p.name.lower())


def get_appimage_info(path: pathlib.Path):
    real = path.resolve()
    stem = _stem(real.name)
    tokens, slug = split_name(stem)
    h = app_id(slug)
    st = path.stat()
    return {
        "name": "-".join(tokens),          # the displayed and "file" name without the version
        "file_name": _stem(path.name),
        "slug": slug,
        "path": str(path),
        "hash": h,
        "legacy_hash": legacy_hash(str(real)),
        "legacy_name": path.stem,          # what the wrapper was called in earlier versions
        "size": st.st_size,
        "profile": str(paths.profile_path(h)),
        "copies": [],
    }


def list_appimage_infos(extra_dirs=None):
    """Information about all AppImages found; copies and versions of one application collapse into one.

    Files with the same name (without the version) share an ID and a profile, so we show
    one entry (the newest) and put the other paths into info["copies"].
    """
    by_hash = {}
    for p in find_appimages(extra_dirs):
        try:
            info = get_appimage_info(p)
            mtime = p.stat().st_mtime
        except OSError:
            continue
        cur = by_hash.get(info["hash"])
        if cur is None:
            by_hash[info["hash"]] = (info, mtime)
        elif mtime > cur[1]:
            info["copies"] = cur[0]["copies"] + [cur[0]["path"]]
            by_hash[info["hash"]] = (info, mtime)
        else:
            cur[0]["copies"].append(info["path"])
    infos = [i for i, _ in by_hash.values()]
    return sorted(infos, key=lambda i: i["name"].lower())
