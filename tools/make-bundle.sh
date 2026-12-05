#!/usr/bin/env bash
# Локальная сборка пакета .flatpak для Releases.
#   tools/make-bundle.sh            — под архитектуру этого компьютера
#   tools/make-bundle.sh aarch64    — под другую архитектуру (нужен qemu-user-static и среда GNOME для неё)
# Готовый файл: dist/appseal-<версия>-<архитектура>.flatpak
# Обычно проще выпускать через GitHub Actions (.github/workflows/release.yml): он собирает обе архитектуры сам.
set -euo pipefail

APP_ID="io.github.tamikolaw.Appseal"
cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/.."

for cmd in flatpak flatpak-builder; do
    command -v "$cmd" >/dev/null 2>&1 || { echo "Не найдено: $cmd" >&2; exit 1; }
done

ARCH="${1:-$(flatpak --default-arch)}"
VERSION="$(sed -n "s/^project('appseal', version: '\([^']*\)'.*/\1/p" meson.build)"
[ -n "$VERSION" ] || { echo "Не удалось прочитать версию из meson.build" >&2; exit 1; }

REPO="$(mktemp -d "${TMPDIR:-/tmp}/appseal-repo.XXXXXX")"
trap 'rm -rf "$REPO"' EXIT
mkdir -p dist

echo "==> Сборка $APP_ID $VERSION ($ARCH)"
flatpak-builder --user --arch="$ARCH" --disable-rofiles-fuse --force-clean \
    --repo="$REPO" build-dir "$APP_ID.json"

OUT="dist/appseal-${VERSION}-${ARCH}.flatpak"
flatpak build-bundle --arch="$ARCH" \
    --runtime-repo=https://dl.flathub.org/repo/flathub.flatpakrepo \
    "$REPO" "$OUT" "$APP_ID"

( cd dist && sha256sum "$(basename "$OUT")" >> SHA256SUMS )
echo "Готово: $OUT"
