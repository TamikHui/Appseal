"""Поиск AppImage и их стабильная идентификация."""
import hashlib
import os
import pathlib
import re

import appseal_paths as paths
import settings

SEARCH_DIRS = ["~/AppImages", "~/Applications", "~/Downloads", "~/Загрузки", "~/.local/bin"]


# Токены имени файла, не относящиеся к самому приложению.
_NOISE_WORDS = {
    "x8664", "amd64", "x64", "x86", "aarch64", "arm64", "armhf", "arm", "i386", "i686",
    "linux", "linux64", "linux32", "gnulinux", "appimage", "glibc", "latest", "stable", "portable",
}
_VERSION_RE = re.compile(r"^v?\d+(\.\w+)*$")           # 5.2.2, v1.0, 130.0a1, 20240101
_GLIBC_RE = re.compile(r"^glibc[\d.]*$", re.I)
_PRERELEASE_RE = re.compile(r"^(rc|alpha|beta|b|a)\d+$", re.I)
_HASH_RE = re.compile(r"^(?=.*\d)(?=.*[a-f])[0-9a-f]{7,40}$", re.I)   # git-хэш в имени


def split_name(stem: str):
    """Имя AppImage без версии, архитектуры и прочего шума: (токены, slug).

    Obsidian-1.5.3.AppImage, obsidian-1.6.0-x86_64.AppImage -> одно приложение «obsidian».
    """
    cleaned = re.sub(r"(?i)x86[-_]64", "x8664", stem)
    tokens = [t for t in re.split(r"[-_ ]+", cleaned) if t]
    keep = [
        t for t in tokens
        if t.lower() not in _NOISE_WORDS and not _VERSION_RE.match(t)
        and not _GLIBC_RE.match(t) and not _PRERELEASE_RE.match(t) and not _HASH_RE.match(t)
    ]
    if not keep:               # имя целиком «шумовое» (например, «2048.AppImage») — берём как есть
        keep = tokens or [stem]
    return keep, "-".join(t.lower() for t in keep)


def app_id(slug: str) -> str:
    """Стабильный ID приложения: не зависит ни от пути, ни от версии, ни от размера."""
    return hashlib.sha256(f"v2:{slug}".encode()).hexdigest()[:16]


def legacy_hash(p: str) -> str:
    """ID прежних версий (имя файла + размер). Нужен только для переноса профилей."""
    path = pathlib.Path(p)
    try:
        key = f"{path.name}:{path.stat().st_size}"
    except OSError:
        key = path.name
    return hashlib.sha256(key.encode()).hexdigest()[:16]


def hash_path(p: str) -> str:
    """ID по пути к файлу."""
    return app_id(split_name(_stem(pathlib.Path(p).name))[1])


def _stem(filename: str) -> str:
    return filename[:-len(".appimage")] if filename.lower().endswith(".appimage") else filename


def _xdg_download_dir():
    """Локализованная папка загрузок (на русской системе это «Загрузки»)."""
    try:
        from gi.repository import GLib
        d = GLib.get_user_special_dir(GLib.UserDirectory.DIRECTORY_DOWNLOAD)
        return d or None
    except Exception:  # GLib недоступен (тесты, голый Python)
        return None


def _is_appimage_name(name: str) -> bool:
    return name.lower().endswith(".appimage")


def _scan(directory: pathlib.Path):
    """Файлы *.AppImage в папке и в её подпапках первого уровня."""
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
        "name": "-".join(tokens),          # показываемое и «файловое» имя без версии
        "file_name": _stem(path.name),
        "slug": slug,
        "path": str(path),
        "hash": h,
        "legacy_hash": legacy_hash(str(real)),
        "legacy_name": path.stem,          # так называлась обёртка в прежних версиях
        "size": st.st_size,
        "profile": str(paths.profile_path(h)),
        "copies": [],
    }


def list_appimage_infos(extra_dirs=None):
    """Информация обо всех найденных AppImage; копии и версии одного приложения схлопываются.

    Файлы с одним именем (без версии) имеют общий ID и общий профиль — показываем
    одну запись (самую свежую), остальные пути кладём в info["copies"].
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
