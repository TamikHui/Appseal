#!/usr/bin/env python3
"""Находит записи и обёртки Appseal, у которых AppImage больше не существует.

По умолчанию только показывает список. Чтобы удалить — запустите с --delete.
Обёртки и .desktop создаются под именами `appseal-<имя>-<hash6>[.desktop]`.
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
    ap.add_argument("--delete", action="store_true", help="удалить найденное (иначе только показать)")
    args = ap.parse_args()

    orphans = []
    for w in sorted(BIN.glob("appseal-*")):
        m = meta(w)
        if not m:
            # Старый формат (до версии 2) без шапки: путь к AppImage берём из «# Appseal wrapper for ...».
            first = w.read_text(errors="replace").splitlines()[:3] if w.is_file() else []
            old = next((l.split(" for ", 1)[1] for l in first if l.startswith("# Appseal wrapper for ")), None)
            if old is None:
                continue  # не наш файл
            m = {"appimage": old}
        if not pathlib.Path(m["appimage"]).exists():
            orphans.append((w, m))

    if not orphans:
        print("Осиротевших записей нет.")
        return 0

    for w, m in orphans:
        stem = w.name
        related = [w, APPS / f"{stem}.desktop"]
        if "profile" in m:
            related.append(PROFILES / f"{m['profile']}.json")
        print(f"AppImage не найден: {m['appimage']}")
        for p in related:
            if p.exists():
                print(f"   {'удаляю' if args.delete else 'найдено'}: {p}")
                if args.delete:
                    p.unlink()
    if not args.delete:
        print("\nЧтобы удалить, запустите с --delete")
    return 0


if __name__ == "__main__":
    sys.exit(main())
