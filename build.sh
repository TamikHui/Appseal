#!/usr/bin/env bash
# Сборка и проверка Appseal.
#   ./build.sh            — собрать и установить Flatpak для пользователя (без тестов)
#   ./build.sh run        — то же и сразу запустить
#   ./build.sh test       — только тесты (без flatpak-builder)
#   ./build.sh check      — для разработчиков: сначала тесты, затем сборка и установка
#   ./build.sh clean      — удалить build-dir и .flatpak-builder
# Запускайте в системном терминале, а не внутри Flatpak‑версии VS Code.
set -euo pipefail

APP_ID="io.github.tamikolaw.Appseal"
cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")"

need() {
    command -v "$1" >/dev/null 2>&1 || { echo "Не найдено: $1. $2" >&2; exit 1; }
}

run_tests() {
    need python3 "Установите python3."
    echo "==> Тесты бэкенда"
    PYTHONDONTWRITEBYTECODE=1 python3 -W ignore::DeprecationWarning -m unittest discover -s tests
    if python3 -c 'import gi; gi.require_version("Adw", "1")' >/dev/null 2>&1; then
        echo "==> Тесты окна"
        if [ -n "${DISPLAY:-}${WAYLAND_DISPLAY:-}" ]; then
            PYTHONDONTWRITEBYTECODE=1 python3 -W ignore::DeprecationWarning -m unittest tests/test_gui.py
        elif command -v xvfb-run >/dev/null 2>&1; then
            PYTHONDONTWRITEBYTECODE=1 xvfb-run -a python3 -W ignore::DeprecationWarning -m unittest tests/test_gui.py
        else
            echo "Нет дисплея и xvfb-run — тесты окна пропущены."
        fi
    else
        echo "PyGObject/libadwaita не найдены — тесты окна пропущены."
    fi
}

# Отмонтирует «зависшие» FUSE‑каталоги rofiles-fuse от прошлых сбойных сборок,
# иначе rm -rf падает с «Устройство или ресурс занято».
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
        || echo "Предупреждение: не всё удалось убрать (возможно, остался смонтированный rofiles). Продолжаю." >&2
}

build_flatpak() {
    need flatpak-builder "Fedora: dnf install flatpak-builder; Silverblue: rpm-ostree install flatpak-builder; Ubuntu: apt install flatpak-builder."
    clean_dirs
    local log status=0
    log="$(mktemp)"
    # pipefail + tee: код возврата flatpak-builder сохраняется, вывод виден сразу
    flatpak-builder --user --install --force-clean build-dir "$APP_ID.json" 2>&1 | tee "$log" || status=$?
    if [ "$status" -ne 0 ] && grep -q "rofiles-fuse" "$log"; then
        # Частый сбой: FUSE недоступен (контейнер/Toolbox, права на каталог, запрет fusermount3).
        # Повторяем без rofiles-fuse и с чистым каталогом состояния вне проекта.
        echo "==> rofiles-fuse недоступен, пробую без него (чуть медленнее)"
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
    [ "$status" -eq 0 ] || { echo "Сборка не удалась (код $status)." >&2; exit "$status"; }
    echo "Готово. Запуск: flatpak run $APP_ID"
}

case "${1:-build}" in
    build) build_flatpak ;;
    run)   build_flatpak; flatpak run "$APP_ID" ;;
    check) run_tests; build_flatpak ;;
    test)  run_tests ;;
    clean) clean_dirs; rm -rf _build; echo "Очищено." ;;
    *)     echo "Использование: $0 [build|run|check|test|clean]" >&2; exit 2 ;;
esac
