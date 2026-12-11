"""Shared code for the localization tests: compiling po/*.po into a temporary directory and parsing .po files without third-party modules."""
import atexit
import pathlib
import re
import shutil
import subprocess
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
PO_DIR = ROOT / "po"

_cache = {}


def compiled_localedir():
    """A <language>/LC_MESSAGES/appseal.mo directory built from po/*.po. None if msgfmt is missing."""
    if "dir" in _cache:
        return _cache["dir"]
    msgfmt = shutil.which("msgfmt")
    if not msgfmt:
        _cache["dir"] = None
        return None
    tmp = tempfile.TemporaryDirectory()
    atexit.register(tmp.cleanup)
    for po in sorted(PO_DIR.glob("*.po")):
        out = pathlib.Path(tmp.name) / po.stem / "LC_MESSAGES"
        out.mkdir(parents=True)
        subprocess.run([msgfmt, "-c", "-o", str(out / "appseal.mo"), str(po)], check=True)
    _cache["dir"] = pathlib.Path(tmp.name)
    return _cache["dir"]


def _unquote(s):
    s = s.strip()
    assert s.startswith('"') and s.endswith('"'), s
    return bytes(s[1:-1], "utf-8").decode("unicode_escape").encode("latin-1").decode("utf-8")


def parse_po(path):
    """[(msgctxt|None, msgid, msgstr, flags)] without the header. Enough for our catalogs (no plural forms)."""
    entries, cur, field, flags = [], {}, None, set()

    def flush():
        nonlocal cur, flags
        if "msgid" in cur and cur["msgid"] != "":
            entries.append((cur.get("msgctxt"), cur["msgid"], cur.get("msgstr", ""), set(flags)))
        cur, flags = {}, set()

    for raw in pathlib.Path(path).read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line:
            flush(); field = None
        elif line.startswith("#,"):
            flags |= {f.strip() for f in line[2:].split(",")}
        elif line.startswith("#"):
            continue
        elif re.match(r"(msgctxt|msgid|msgstr)\s", line):
            field, _, rest = line.partition(" ")
            if field == "msgctxt" and "msgid" in cur:
                flush()
            cur[field] = _unquote(rest)
        elif line.startswith('"') and field:
            cur[field] += _unquote(line)
    flush()
    return entries
