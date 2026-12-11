#!/usr/bin/env bash
# Build and check Appseal.
#   ./build.sh            — build and install the Flatpak for the current user (no tests)
#   ./build.sh run        — the same, then launch it right away
#   ./build.sh test       — tests only (no flatpak-builder)
#   ./build.sh check      — for developers: tests first, then build and install
#   ./build.sh clean      — remove build-dir and .flatpak-builder
# Run it in a system terminal, not inside the Flatpak version of VS Code.
set -euo pipefail

APP_ID="io.github.tamikhui.Appseal"
cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")"

need() {
    command -v "$1" >/dev/null 2>&1 || { echo "Not found: $1. $2" >&2; exit 1; }
}

run_tests() {
    need python3 "Install python3."
    echo "==> Backend tests"
    PYTHONDONTWRITEBYTECODE=1 python3 -W ignore::DeprecationWarning -m unittest discover -s tests
    if python3 -c 'import gi; gi.require_version("Adw", "1")' >/dev/null 2>&1; then
        echo "==> Window tests"
        if [ -n "${DISPLAY:-}${WAYLAND_DISPLAY:-}" ]; then
            PYTHONDONTWRITEBYTECODE=1 python3 -W ignore::DeprecationWarning -m unittest tests/test_gui.py
        elif command -v xvfb-run >/dev/null 2>&1; then
            PYTHONDONTWRITEBYTECODE=1 xvfb-run -a python3 -W ignore::DeprecationWarning -m unittest tests/test_gui.py
        else
            echo "No display and no xvfb-run — window tests skipped."
        fi
    else
        echo "PyGObject/libadwaita not found — window tests skipped."
    fi
}

# Unmounts stale rofiles-fuse FUSE directories left over from earlier failed builds,
# otherwise rm -rf fails with "Device or resource busy".
unmount_stale() {
    local m
    shopt -s nullglob
    for m in .flatpak-builder/rofiles/*; do
        fusermount3 -uz "$m" 2>/dev/null || fusermount -uz "$m" 2>/dev/null \
            || umount -l "$m" 2>/dev/null || true
    done
    shopt -u nullglob
}

clean_dirs() {
    unmount_stale
    rm -rf build-dir .flatpak-builder 2>/dev/null \
        || echo "Warning: could not remove everything (a rofiles mount may be left). Continuing." >&2
}

build_flatpak() {
    need flatpak-builder "Fedora: dnf install flatpak-builder; Silverblue: rpm-ostree install flatpak-builder; Ubuntu: apt install flatpak-builder."
    clean_dirs
    local log status=0
    log="$(mktemp)"
    # pipefail + tee: the flatpak-builder exit code is preserved and the output is visible at once
    flatpak-builder --user --install --force-clean build-dir "$APP_ID.json" 2>&1 | tee "$log" || status=$?
    if [ "$status" -ne 0 ] && grep -q "rofiles-fuse" "$log"; then
        # A common failure: FUSE is unavailable (container/Toolbox, directory permissions, fusermount3 forbidden).
        # Retry without rofiles-fuse and with a clean state directory outside the project.
        echo "==> rofiles-fuse is unavailable, trying without it (a bit slower)"
        unmount_stale
        local state
        mkdir -p "${XDG_CACHE_HOME:-$HOME/.cache}"
        state="$(mktemp -d "${XDG_CACHE_HOME:-$HOME/.cache}/appseal-flatpak.XXXXXX")"
        rm -rf build-dir 2>/dev/null || true
        status=0
        flatpak-builder --disable-rofiles-fuse --state-dir="$state" --user --install --force-clean \
            build-dir "$APP_ID.json" || status=$?
        rm -rf "$state" 2>/dev/null || true
    fi
    rm -f "$log"
    [ "$status" -eq 0 ] || { echo "Build failed (code $status)." >&2; exit "$status"; }
    echo "Done. Run: flatpak run $APP_ID"
}

case "${1:-build}" in
    build) build_flatpak ;;
    run)   build_flatpak; flatpak run "$APP_ID" ;;
    check) run_tests; build_flatpak ;;
    test)  run_tests ;;
    clean) clean_dirs; rm -rf _build; echo "Cleaned." ;;
    *)     echo "Usage: $0 [build|run|check|test|clean]" >&2; exit 2 ;;
esac
