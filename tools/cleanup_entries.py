#!/usr/bin/env python3
"""Finds Appseal entries and wrappers whose AppImage no longer exists.

By default it only shows the list. To delete, run it with --delete.
Wrappers and .desktop files are created under the names `appseal-<name>-<hash6>[.desktop]`.
"""
import argparse
import pathlib
import re
import sys

HOME = pathlib.Path.home()
BIN = HOME / ".local/bin"
APPS = HOME / ".local/share/applications"
PROFILES = HOME / ".config/appseal/profiles"


def meta(path: pathlib.Path) -> dict:
    out = {}
    try:
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines()[:12]:
            m = re.match(r"# appseal-([a-z-]+): (.*)", line)
            if m:
                out[m.group(1)] = m.group(2)
    except OSError:
        pass
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--delete", action="store_true", help="delete what was found (otherwise only show it)")
    args = ap.parse_args()

    orphans = []
    for w in sorted(BIN.glob("appseal-*")):
        m = meta(w)
        if not m:
            # Old format (before version 2) without a header: take the AppImage path from "# Appseal wrapper for ...".
            first = w.read_text(errors="replace").splitlines()[:3] if w.is_file() else []
            old = next((l.split(" for ", 1)[1] for l in first if l.startswith("# Appseal wrapper for ")), None)
            if old is None:
                continue  # not our file
            m = {"appimage": old}
        if not pathlib.Path(m["appimage"]).exists():
            orphans.append((w, m))

    if not orphans:
        print("No orphaned entries.")
        return 0

    for w, m in orphans:
        stem = w.name
        related = [w, APPS / f"{stem}.desktop"]
        if "profile" in m:
            related.append(PROFILES / f"{m['profile']}.json")
        print(f"AppImage not found: {m['appimage']}")
        for p in related:
            if p.exists():
                print(f"   {'removing' if args.delete else 'found'}: {p}")
                if args.delete:
                    p.unlink()
    if not args.delete:
        print("\nTo delete, run it with --delete")
    return 0


if __name__ == "__main__":
    sys.exit(main())
