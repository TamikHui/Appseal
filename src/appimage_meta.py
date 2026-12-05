"""Настоящие имя и значок AppImage.

Они лежат внутри файла (`*.desktop`, `.DirIcon`). Достаём их через встроенный в сам
AppImage режим `--appimage-extract <шаблон>` — но не напрямую: файл недоверенный,
поэтому запуск идёт в bwrap без сети, без вашего HOME и с seccomp. Результат
кэшируется; сбой не страшен — остаётся имя из имени файла.
"""
import base64
import configparser
import glob
import json
import logging
import os
import pathlib
import re
import shlex
import shutil
import subprocess

import appseal_paths as paths
import sandbox
import seccomp

log = logging.getLogger(__name__)

TIMEOUT = 25
MAX_DESKTOP = 64 * 1024
MAX_ICON = 3 * 1024 * 1024
ICON_NAME_RE = re.compile(r"^[A-Za-z0-9._+-]{1,100}$")


def stamp(path) -> str:
    st = os.stat(path)
    return f"{st.st_size}:{st.st_mtime_ns}"


def cached(app_hash: str, path):
    """Сохранённые метаданные или None, если кэша нет либо файл изменился."""
    try:
        meta = json.loads((paths.meta_dir(app_hash) / "meta.json").read_text(encoding="utf-8"))
        if meta.get("stamp") == stamp(path):
            return meta
    except (OSError, ValueError):
        pass
    return None


def icon_file(app_hash: str, meta):
    """Путь к значку из кэша или None."""
    if meta and meta.get("icon"):
        p = paths.meta_dir(app_hash) / meta["icon"]
        if p.is_file():
            return p
    return None


# ----------------------------------------------------------------- разбор

def _lang_keys():
    lang = (os.environ.get("LC_ALL") or os.environ.get("LC_MESSAGES") or os.environ.get("LANG") or "")
    lang = lang.split(".")[0].split("@")[0]
    if not lang or lang in ("C", "POSIX"):
        return []
    return [lang] + ([lang.split("_")[0]] if "_" in lang else [])


def parse_desktop(text: str) -> dict:
    """Name/Comment/Icon из текста .desktop (с учётом языка системы)."""
    cp = configparser.RawConfigParser(strict=False, interpolation=None)
    cp.optionxform = str
    try:
        cp.read_string(text)
        sec = cp["Desktop Entry"]
    except (configparser.Error, KeyError):
        return {}

    def get(key):
        for lang in _lang_keys():
            v = sec.get(f"{key}[{lang}]")
            if v:
                return v.strip()
        v = sec.get(key)
        return v.strip() if v else None

    return {"name": get("Name"), "comment": get("Comment"), "icon": get("Icon")}


def _safe_file(root: pathlib.Path, candidate: pathlib.Path, limit: int):
    """Обычный файл строго внутри `root` (симлинки наружу — например .DirIcon -> /etc/passwd — отбрасываем)."""
    try:
        if root.is_symlink():              # sandbox мог подменить сам squashfs-root ссылкой наружу
            return None
        real = candidate.resolve(strict=True)
        if root.resolve() not in real.parents or not real.is_file() or real.stat().st_size > limit:
            return None
        return real
    except (OSError, RuntimeError):        # RuntimeError — петля симлинков в Python ≤ 3.12
        return None


def _icon_kind(path: pathlib.Path):
    try:
        head = path.read_bytes()[:256].lstrip()
    except OSError:
        return None
    if head.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if head.startswith(b"<?xml") or head.startswith(b"<svg"):
        return "svg"
    return None


def _pick_icon(raw: pathlib.Path, icon_name):
    cands = [raw / ".DirIcon"]
    if icon_name and ICON_NAME_RE.match(icon_name):
        cands += [raw / f"{icon_name}.png", raw / f"{icon_name}.svg"]
        sized = glob.glob(str(raw / "usr/share/icons/hicolor/*/apps" / f"{icon_name}.png"))
        sized.sort(key=lambda s: int((re.search(r"/(\d+)x\d+/", s) or [0, 0])[1]), reverse=True)
        cands += [pathlib.Path(s) for s in sized]
        cands += [raw / "usr/share/icons/hicolor/scalable/apps" / f"{icon_name}.svg"]
    for c in cands:
        real = _safe_file(raw, c, MAX_ICON)
        if real and _icon_kind(real):
            return real
    return None


# ------------------------------------------------------------- извлечение

def render_extractor(appimage: str, out_dir: pathlib.Path) -> str:
    q = shlex.quote
    bpf = base64.b64encode(seccomp.build_filter(nested_sandbox=False)).decode()
    return "\n".join([
        "#!/usr/bin/env bash",
        "# Создано Appseal: извлечение имени и значка AppImage в изолированной песочнице.",
        "set -u",
        f"APPIMAGE={q(os.path.realpath(appimage))}",
        f"OUT={q(str(out_dir))}",
        'command -v bwrap >/dev/null 2>&1 || exit 127',
        "args=(bwrap --new-session --unshare-all --die-with-parent --ro-bind /usr /usr --ro-bind /etc /etc)",
        "for d in bin sbin lib lib32 lib64; do",
        '    if [ -L "/$d" ]; then args+=(--symlink "$(readlink "/$d")" "/$d")',
        '    elif [ -d "/$d" ]; then args+=(--ro-bind "/$d" "/$d"); fi',
        "done",
        "args+=(--proc /proc --dev /dev --tmpfs /tmp --ro-bind \"$APPIMAGE\" /appimage",
        "       --bind \"$OUT\" /out --chdir /out --setenv HOME /tmp --setenv APPIMAGE_EXTRACT_AND_RUN 1",
        "       --unsetenv DISPLAY --unsetenv WAYLAND_DISPLAY --unsetenv DBUS_SESSION_BUS_ADDRESS --seccomp 9)",
        f"seccomp_bpf() {{ printf %s {q(bpf)} | base64 -d; }}",
        "exec timeout " + str(TIMEOUT - 3) + ' "${args[@]}" -- sh -c \'',
        '  /appimage --appimage-extract "*.desktop" >/dev/null 2>&1',
        '  /appimage --appimage-extract ".DirIcon" >/dev/null 2>&1',
        '  icon=$(sed -n "s/^Icon=//p" squashfs-root/*.desktop 2>/dev/null | head -n1)',
        '  if [ -n "$icon" ]; then',
        '    /appimage --appimage-extract "$icon.png" >/dev/null 2>&1',
        '    /appimage --appimage-extract "$icon.svg" >/dev/null 2>&1',
        '    /appimage --appimage-extract "usr/share/icons/hicolor/*/apps/$icon.png" >/dev/null 2>&1',
        "  fi",
        "  true",
        "' 9< <(seccomp_bpf)",
        "",
    ])


def extract(appimage: str, app_hash: str) -> dict:
    """Блокирующее извлечение (звать из потока). Никогда не бросает исключений."""
    result = {"stamp": None, "name": None, "comment": None, "icon": None}
    try:
        result["stamp"] = stamp(appimage)
        mdir = paths.meta_dir(app_hash)
        raw = mdir / "raw"
        shutil.rmtree(raw, ignore_errors=True)
        raw.mkdir(parents=True, exist_ok=True)
        script = mdir / "extract.sh"
        paths.atomic_write(script, render_extractor(appimage, raw), mode=0o755)
        transient = False          # сбой самой песочницы/таймаут: результат не кэшируем, повторим позже
        try:
            r = subprocess.run(sandbox.host_command(script), stdin=subprocess.DEVNULL,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=TIMEOUT)
            transient = r.returncode != 0
        except (subprocess.TimeoutExpired, OSError) as e:
            log.info("Metadata extraction for %s: %s", appimage, e)
            transient = True
        root = raw / "squashfs-root"
        parsed = {}
        for d in sorted(root.glob("*.desktop")):
            real = _safe_file(root, d, MAX_DESKTOP)
            if real:
                parsed = parse_desktop(real.read_text(encoding="utf-8", errors="replace"))
                break
        name = (parsed.get("name") or "").strip()
        result["name"] = name[:80] or None
        comment = (parsed.get("comment") or "").strip()
        result["comment"] = comment[:200] or None
        icon = _pick_icon(root, parsed.get("icon")) if root.is_dir() else None
        if icon:
            kind = _icon_kind(icon)
            for old in mdir.glob("icon.*"):
                old.unlink()
            shutil.copyfile(icon, mdir / f"icon.{kind}")
            result["icon"] = f"icon.{kind}"
        shutil.rmtree(raw, ignore_errors=True)
        if not transient:
            paths.atomic_write(mdir / "meta.json", json.dumps(result, ensure_ascii=False))
    except Exception:       # метаданные — украшение, а не необходимость
        log.exception("Failed to extract metadata for %s", appimage)
    return result
