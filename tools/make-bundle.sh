#!/usr/bin/env bash
# Local build of the .flatpak package for Releases.
#   tools/make-bundle.sh            — for this computer's architecture
#   tools/make-bundle.sh aarch64    — for another architecture (needs qemu-user-static and the GNOME runtime for it)
# The resulting file: dist/appseal-<version>-<architecture>.flatpak
# It is usually easier to release through GitHub Actions (.github/workflows/release.yml): it builds both architectures by itself.
set -euo pipefail

APP_ID="io.github.tamikhui.Appseal"
cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/.."

for cmd in flatpak flatpak-builder; do
    command -v "$cmd" >/dev/null 2>&1 || { echo "Not found: $cmd" >&2; exit 1; }
done

ARCH="${1:-$(flatpak --default-arch)}"
VERSION="$(sed -n "s/^project('appseal', version: '\([^']*\)'.*/\1/p" meson.build)"
[ -n "$VERSION" ] || { echo "Could not read the version from meson.build" >&2; exit 1; }

REPO="$(mktemp -d "${TMPDIR:-/tmp}/appseal-repo.XXXXXX")"
trap 'rm -rf "$REPO"' EXIT
mkdir -p dist

echo "==> Building $APP_ID $VERSION ($ARCH)"
flatpak-builder --user --arch="$ARCH" --disable-rofiles-fuse --force-clean \
    --repo="$REPO" build-dir "$APP_ID.json"

OUT="dist/appseal-${VERSION}-${ARCH}.flatpak"
flatpak build-bundle --arch="$ARCH" \
    --runtime-repo=https://dl.flathub.org/repo/flathub.flatpakrepo \
    "$REPO" "$OUT" "$APP_ID"

( cd dist && sha256sum "$(basename "$OUT")" >> SHA256SUMS )
echo "Done: $OUT"
