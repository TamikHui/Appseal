"""Generation of the bash wrapper around bubblewrap and of .desktop files.

The wrapper always runs on the HOST (from the application menu or through
`flatpak-spawn --host`), so everything that depends on the environment
(WAYLAND_DISPLAY, XDG_RUNTIME_DIR, XAUTHORITY, the D-Bus bus, XDG folders)
is computed by the script itself at launch time, not when it is generated inside Flatpak.
"""
import base64
import logging
import os
import pathlib
import re
import shlex
import subprocess

import appseal_paths as paths
import seccomp
from appseal_paths import APP_ID
from permissions import Permissions

log = logging.getLogger(__name__)

# Bump when the wrapper format changes: old wrappers
# are regenerated automatically when Appseal starts.
WRAPPER_VERSION = 12

_META_RE = re.compile(r"^# appseal-([a-z-]+): (.*)$")

# Files in /etc that stay visible with "strict /etc" (instead of the whole directory).
ETC_ALLOW = (
    "ld.so.cache", "ld.so.conf", "ld.so.conf.d", "alternatives", "fonts", "localtime", "timezone",
    "machine-id", "os-release", "lsb-release", "fedora-release", "redhat-release", "debian_version",
    "arch-release", "passwd", "group", "nsswitch.conf", "hosts", "host.conf", "gai.conf",
    "protocols", "services", "ssl", "pki", "ca-certificates", "ca-certificates.conf",
    "crypto-policies", "xdg", "vulkan", "OpenCL", "glvnd", "egl", "drirc", "gtk-3.0", "gtk-4.0",
    "locale.alias", "locale.conf", "mime.types", "X11",
)

# Portals: toggle -> xdg-desktop-portal interface allowed through the proxy.
PORTALS = (
    ("portal_settings", "org.freedesktop.portal.Settings"),
    ("portal_notifications", "org.freedesktop.portal.Notification"),
    ("portal_openuri", "org.freedesktop.portal.OpenURI"),
    ("portal_filechooser", "org.freedesktop.portal.FileChooser"),
)
PORTAL_BUS_NAME = "org.freedesktop.portal.Desktop"
# "Show in folder": the host's file manager (Nautilus, Dolphin…) owns this name on the session bus itself.
FILE_MANAGER_BUS_NAME = "org.freedesktop.FileManager1"
NO_SESSION_BUS = "unix:path=/run/appseal-no-session-bus"


# ---------------------------------------------------------------- file names

def _safe_name(name: str) -> str:
    # The naming scheme has not changed since the first version: otherwise duplicates would appear.
    return "".join(c if c.isalnum() else "-" for c in name)[:32]


def _existing_or_new(directory: pathlib.Path, name: str, app_hash: str, suffix: str) -> pathlib.Path:
    """The file with the canonical name; if the app was renamed only by letter case
    (`Obsidian-1.5` -> `obsidian-1.6`), reuse the existing file with the same ID."""
    canonical = directory / f"appseal-{_safe_name(name)}-{app_hash[:6]}{suffix}"
    if canonical.exists():
        return canonical
    try:
        for other in sorted(directory.glob(f"appseal-*-{app_hash[:6]}{suffix}")):
            stem = other.name[len("appseal-"):len(other.name) - len(suffix) - 7]
            if stem.casefold() == _safe_name(name).casefold():
                return other
    except OSError:
        pass
    return canonical


def wrapper_path(app_hash: str, name: str) -> pathlib.Path:
    return _existing_or_new(paths.wrapper_dir(), name, app_hash, "")


def desktop_path(app_hash: str, name: str) -> pathlib.Path:
    return _existing_or_new(paths.desktop_dir(), name, app_hash, ".desktop")


# ------------------------------------------------------------------ wrapper

def _is_under(path: str, parent: pathlib.Path) -> bool:
    try:
        return os.path.commonpath([path, str(parent)]) == str(parent)
    except ValueError:
        return False


def _sh_path(p: str) -> str:
    """Profile path -> bash fragment; a leading `~` is expanded to "$HOME"."""
    if p == "~":
        return '"$HOME"'
    if p.startswith("~/"):
        return '"$HOME"/' + shlex.quote(p[2:])
    return shlex.quote(p)


def _proxy_policy(perms: Permissions):
    """xdg-dbus-proxy arguments for the session and system buses ([] — the bus is not needed)."""
    q = shlex.quote
    session = []
    for n in perms.dbus_session_talk:
        session.append(f"--talk={n}")
    for n in perms.dbus_session_own:
        session.append(f"--own={n}")
    if perms.dbus_filemanager:
        session.append(f"--talk={FILE_MANAGER_BUS_NAME}")
    portals = [iface for flag, iface in PORTALS if getattr(perms, flag)]
    if portals:
        session.append(f"--see={PORTAL_BUS_NAME}")
        for iface in portals:
            session.append(f"--call={PORTAL_BUS_NAME}={iface}.*")
            session.append(f"--broadcast={PORTAL_BUS_NAME}={iface}.*@/org/freedesktop/portal/desktop")
        # portal replies arrive as the Request.Response signal
        session.append(f"--call={PORTAL_BUS_NAME}=org.freedesktop.portal.Request.*")
        session.append(f"--broadcast={PORTAL_BUS_NAME}=org.freedesktop.portal.Request.Response"
                       "@/org/freedesktop/portal/desktop/request/*")
    system = [f"--talk={n}" for n in perms.dbus_system_talk]
    return [q(a) for a in session], [q(a) for a in system]


def render_wrapper(appimage: str, perms: Permissions, app_hash: str, command=None) -> str:
    """Returns the text of a bash script that runs the AppImage inside bwrap.

    `command` — run this command in the same sandbox instead of the AppImage (diagnostics)."""
    real = os.path.realpath(appimage)
    q = shlex.quote
    one_line = lambda s: s.replace("\n", " ").replace("\r", " ")
    session_policy, system_policy = _proxy_policy(perms)
    use_proxy = bool(session_policy or system_policy)
    # Cleanup is needed after the app exits (proxy, temporary directory on disk), so no exec.
    needs_cleanup = use_proxy or perms.feature_disk_tmp

    bpf_b64 = None
    if perms.feature_seccomp:
        try:
            bpf = seccomp.build_filter(nested_sandbox=perms.feature_nested_sandbox)
            bpf_b64 = base64.b64encode(bpf).decode()
        except ValueError as e:
            log.warning("seccomp disabled: %s", e)

    L = [
        "#!/usr/bin/env bash",
        "# Generated by Appseal. Manual edits will be overwritten when the settings change.",
        f"# appseal-wrapper-version: {WRAPPER_VERSION}",
        f"# appseal-profile: {app_hash}",
        f"# appseal-appimage: {one_line(real)}",
        "set -u",
        "",
        f"APPIMAGE={q(real)}",
        "",
        "fail() {",
        '    echo "Appseal: $1" >&2',
        "    if command -v notify-send >/dev/null 2>&1; then",
        '        notify-send -a Appseal Appseal "$1" || true',
        "    fi",
        '    exit "${2:-1}"',
        "}",
        "",
        '[ -f "$APPIMAGE" ] || fail "AppImage not found: $APPIMAGE. Open Appseal: the path will update itself." 127',
        '[ -x "$APPIMAGE" ] || fail "The file is not executable: $APPIMAGE" 126',
        'command -v bwrap >/dev/null 2>&1 || fail "bubblewrap (bwrap) not found. Install the bubblewrap package." 127',
        "",
        "",
        "# --- display environment ---",
        "# When launched from Flatpak (flatpak-spawn --host) or from services, session variables often do not arrive:",
        "# we find the runtime directory, the Wayland socket, the X11 display and the X authority file ourselves.",
        'found=""',
        'if [ -z "${XDG_RUNTIME_DIR:-}" ] && [ -d "/run/user/$(id -u)" ]; then',
        '    XDG_RUNTIME_DIR="/run/user/$(id -u)"; export XDG_RUNTIME_DIR; found="$found runtime"',
        "fi",
        'if [ -z "${WAYLAND_DISPLAY:-}" ] && [ -n "${XDG_RUNTIME_DIR:-}" ]; then',
        '    for s in "$XDG_RUNTIME_DIR"/wayland-[0-9]*; do',
        '        if [ -S "$s" ]; then WAYLAND_DISPLAY="${s##*/}"; export WAYLAND_DISPLAY; found="$found wayland"; break; fi',
        "    done",
        "fi",
        'if [ -z "${DISPLAY:-}" ]; then',
        "    for s in /tmp/.X11-unix/X[0-9]*; do",
        '        if [ -S "$s" ]; then DISPLAY=":${s##*/X}"; export DISPLAY; found="$found display"; break; fi',
        "    done",
        "fi",
        'if [ -z "${XAUTHORITY:-}" ] && [ -n "${XDG_RUNTIME_DIR:-}" ]; then',
        '    best=""',
        '    for f in "$XDG_RUNTIME_DIR"/.mutter-Xwaylandauth.* "$XDG_RUNTIME_DIR"/xauth_* "$XDG_RUNTIME_DIR"/gdm/Xauthority; do',
        '        [ -f "$f" ] || continue',
        '        if [ -z "$best" ] || [ "$f" -nt "$best" ]; then best="$f"; fi    # the newest one: old ones are left behind after crashes',
        "    done",
        '    if [ -n "$best" ]; then XAUTHORITY="$best"; export XAUTHORITY; found="$found xauth"; fi',
        "fi",
        '[ -t 2 ] || echo "Appseal: display=${DISPLAY:-none} wayland=${WAYLAND_DISPLAY:-none}'
        ' xauth=${XAUTHORITY:-none} runtime=${XDG_RUNTIME_DIR:-none} found by itself:${found:- nothing}" >&2',
        "",
        "args=(bwrap --new-session --unshare-ipc --unshare-pid --unshare-cgroup-try)",
        'add() { args+=("$@"); }',
    ]
    if bpf_b64:
        L += [
            "",
            "# System-call filter (seccomp) built by Appseal.",
            f"seccomp_bpf() {{ printf %s {q(bpf_b64)} | base64 -d; }}",
            "add --seccomp 9",
        ]

    # ------------------------------------------------------------ system
    L += ["", "# --- system (on Fedora/Arch /bin, /lib, /lib64 are symlinks into /usr) ---",
          "add --ro-bind /usr /usr",
          "for d in bin sbin lib lib32 lib64; do",
          '    if [ -L "/$d" ]; then',
          '        add --symlink "$(readlink "/$d")" "/$d"',
          '    elif [ -d "/$d" ]; then',
          '        add --ro-bind "/$d" "/$d"',
          "    fi",
          "done",
          # Fedora Silverblue: /home -> var/home
          '[ -L /home ] && add --symlink "$(readlink /home)" /home']
    if perms.feature_strict_etc:
        L += [
            "# Strict /etc: only the files libraries need; everything else is hidden.",
            'etc_bind() { if [ -L "/etc/$1" ]; then add --symlink "$(readlink "/etc/$1")" "/etc/$1"; '
            'else add --ro-bind-try "/etc/$1" "/etc/$1"; fi; }',
            f"for f in {' '.join(ETC_ALLOW)}; do etc_bind \"$f\"; done",
        ]
        if perms.network:
            L.append("etc_bind resolv.conf")
    else:
        L.append("add --ro-bind /etc /etc")
    L += [
        "add --proc /proc --dev /dev",
        "add --tmpfs /tmp",
    ]
    if needs_cleanup:
        L += [
            "",
            "# --- cleanup on exit: D-Bus proxy and the temporary directory on disk ---",
            "pdir=",
            "proxy_pid=",
            "tmpd=",
            "idir=",
            'cleanup() {',
            '    if [ -n "$proxy_pid" ]; then',
            '        # The proxy does not own the leash: closing our copy lets it exit after the sandbox has gone.',
            '        exec 7>&-',
            '        wait "$proxy_pid" 2>/dev/null || true',
            '    fi',
            '    if [ -n "$pdir" ]; then rm -rf "$pdir"; fi',
            '    if [ -n "$tmpd" ]; then rm -rf "$tmpd"; fi',
            '    if [ -n "$idir" ]; then rm -rf "$idir"; fi',
            "}",
            "trap cleanup EXIT",
        ]
    if perms.feature_disk_tmp:
        L += [
            "",
            "# --- temporary files on disk: an AppImage is unpacked in full at launch, which is expensive in RAM ---",
            'tmp_root="${XDG_CACHE_HOME:-$HOME/.cache}/appseal/tmp"',
            'if mkdir -p "$tmp_root" 2>/dev/null; then',
            "    # remove directories left by finished launches (crash, reboot)",
            '    for d in "$tmp_root"/*; do',
            '        [ -d "$d" ] || continue',
            '        case "${d##*/}" in ""|*[!0-9]*) continue ;; esac',
            '        kill -0 "${d##*/}" 2>/dev/null || rm -rf "$d"',
            "    done",
            '    tmpd="$tmp_root/$$"',
            '    rm -rf "$tmpd"',
            '    if mkdir -m 0700 "$tmpd" 2>/dev/null; then',
            '        add --bind "$tmpd" /var/tmp',
            "        add --setenv TMPDIR /var/tmp",
            "    else",
            '        tmpd=""',
            "        add --tmpfs /var/tmp",
            "    fi",
            "else",
            "    add --tmpfs /var/tmp",
            "fi",
        ]
    else:
        L.append("add --tmpfs /var/tmp")
    L += [
        'if [ -n "${XDG_RUNTIME_DIR:-}" ]; then add --perms 0700 --tmpfs "$XDG_RUNTIME_DIR"; fi',
        "", "# --- network ---",
    ]

    if perms.network:
        L += [
            "# /etc/resolv.conf often points into /run (systemd-resolved, NetworkManager)",
            "for f in stub-resolv.conf resolv.conf; do",
            '    add --ro-bind-try "/run/systemd/resolve/$f" "/run/systemd/resolve/$f"',
            "done",
            "add --ro-bind-try /run/NetworkManager/resolv.conf /run/NetworkManager/resolv.conf",
        ]
    else:
        L.append("add --unshare-net")

    # ------------------------------------------------------ filesystem
    L += ["", "# --- filesystem ---"]
    if perms.filesystem_home:
        L.append('add --bind "$HOME" "$HOME"')
    else:
        L += [
            "# Private HOME: the app's settings are kept, but your files are not visible.",
            f'APPHOME="$HOME/.local/share/appseal/appdata/{app_hash}"',
            'mkdir -p "$APPHOME" || fail "Could not create $APPHOME"',
            'add --bind "$APPHOME" "$HOME"',
            "# user fonts — read-only",
            'for f in "$HOME/.local/share/fonts" "$HOME/.fonts" "$HOME/.config/fontconfig"; do',
            '    add --ro-bind-try "$f" "$f"',
            "done",
            "",
            "xdg_dir() {  # NAME DEFAULT — XDG folders depend on the system language (e.g. Downloads vs. Téléchargements)",
            '    local cfg="${XDG_CONFIG_HOME:-$HOME/.config}/user-dirs.dirs" var="XDG_$1_DIR" dir=""',
            '    if [ -r "$cfg" ]; then',
            "        # shellcheck disable=SC1090",
            '        dir=$( . "$cfg" 2>/dev/null; printf \'%s\' "${!var:-}" )',
            "    fi",
            '    [ -n "$dir" ] || dir="$HOME/$2"',
            "    printf '%s' \"$dir\"",
            "}",
        ]
        for flag, xdg, default in (
            (perms.filesystem_downloads, "DOWNLOAD", "Downloads"),
            (perms.filesystem_pictures, "PICTURES", "Pictures"),
            (perms.filesystem_videos, "VIDEOS", "Videos"),
            (perms.filesystem_music, "MUSIC", "Music"),
            (perms.filesystem_documents, "DOCUMENTS", "Documents"),
        ):
            if flag:
                L += [
                    f'dir=$(xdg_dir {xdg} {default})',
                    '[ "$dir" != "$HOME" ] && add --bind-try "$dir" "$dir"',
                ]

    for c in perms.filesystem_custom:
        mode = "--bind-try" if c.get("mode") == "rw" else "--ro-bind-try"
        p = _sh_path(c["path"])
        L.append(f"add {mode} {p} {p}")

    if not perms.filesystem_home:
        L += [
            "",
            "# Files from the command line (double-click, \"Open With\", dropping onto the launcher):",
            "# the app gets exactly the files you passed to it, not your whole home folder.",
            'for a in "$@"; do',
            '    pth="$a"',
            '    case "$pth" in file://*) pth="${pth#file://}"; pth="${pth#localhost}"; pth=$(printf \'%b\' "${pth//%/\\\\x}") ;; esac',
            '    case "$pth" in "$HOME"/*|/run/media/*|/media/*|/mnt/*|/tmp/*|/srv/*|/opt/*) ;; *) continue ;; esac',
            '    [ -e "$pth" ] || continue',
            '    add --bind "$pth" "$pth"',
            "done",
            "",
        ]
    # The AppImage itself must be visible inside, even if it lives outside HOME
    # or the home folder is not passed through.
    if not (perms.filesystem_home and _is_under(real, paths.home())):
        L.append('add --ro-bind "$APPIMAGE" "$APPIMAGE"')

    # --------------------------------------------------------------- sockets
    L += ["", "# --- sockets ---", 'if [ -n "${XDG_RUNTIME_DIR:-}" ]; then']
    if perms.socket_wayland:
        L += [
            '    wl="${WAYLAND_DISPLAY:-wayland-0}"',
            '    case "$wl" in /*) ;; *) wl="$XDG_RUNTIME_DIR/$wl" ;; esac',
            '    add --ro-bind-try "$wl" "$wl"',
        ]
    if perms.socket_pulse:
        L.append('    add --ro-bind-try "$XDG_RUNTIME_DIR/pulse" "$XDG_RUNTIME_DIR/pulse"')
    if perms.socket_pipewire:
        L.append('    add --ro-bind-try "$XDG_RUNTIME_DIR/pipewire-0" "$XDG_RUNTIME_DIR/pipewire-0"')
    L += ["    :", "fi"]
    if perms.socket_x11:
        L += [
            "add --ro-bind-try /tmp/.X11-unix /tmp/.X11-unix",
            'xauth="${XAUTHORITY:-$HOME/.Xauthority}"',
            'add --ro-bind-try "$xauth" "$xauth"',
        ]
    else:
        L.append("add --unsetenv DISPLAY")
    if not perms.socket_wayland:
        L.append("add --unsetenv WAYLAND_DISPLAY")

    # ---------------------------------------------------------------- D-Bus
    L += ["", "# --- D-Bus: only through a filtering proxy, otherwise there is no bus at all ---"]
    no_bus = [f"add --setenv DBUS_SESSION_BUS_ADDRESS {NO_SESSION_BUS}", "add --unsetenv DBUS_SYSTEM_BUS_ADDRESS"]
    if use_proxy:
        fc = perms.portal_filechooser
        # The proxy is needed only for file selection — then its absence is no reason to refuse to launch.
        hard = bool(perms.dbus_session_talk or perms.dbus_session_own or perms.dbus_system_talk or perms.dbus_filemanager
                    or any(getattr(perms, f) for f, _ in PORTALS if f != "portal_filechooser"))
        if fc:
            L += [
                "fc_ok=0",   # without the file chooser the variable is not needed at all (shellcheck SC2034)
                "# The file chooser portal needs the document portal (FUSE in $XDG_RUNTIME_DIR/doc) and the session bus.",
                'if [ -n "${XDG_RUNTIME_DIR:-}" ] && [ -d "$XDG_RUNTIME_DIR/doc/by-app" ]; then fc_ok=1; fi',
                'sess_addr="${DBUS_SESSION_BUS_ADDRESS:-unix:path=${XDG_RUNTIME_DIR:-}/bus}"',
                'case "$sess_addr" in unix:path=*) sp="${sess_addr#unix:path=}"; sp="${sp%%,*}"; [ -S "$sp" ] || fc_ok=0 ;; esac',
            ]
        if hard:
            L.append('command -v xdg-dbus-proxy >/dev/null 2>&1 || fail "xdg-dbus-proxy not found (needed for D-Bus access)."')
            L.append("want_proxy=1")
        else:
            L += ['want_proxy=0',
                  'if [ "$fc_ok" = 1 ] && command -v xdg-dbus-proxy >/dev/null 2>&1; then want_proxy=1; fi']
        L += [
            "proxy_ok=0",
            'if [ "$want_proxy" = 1 ]; then',
            '    pdir=$(mktemp -d "${XDG_RUNTIME_DIR:-/tmp}/appseal-proxy.XXXXXX") || fail "Could not create the proxy directory"',
            "    # A \"leash\" pipe: the proxy exits when all of its ends are closed (both the wrapper's and the sandbox's).",
            '    mkfifo "$pdir/alive" && exec 7<>"$pdir/alive"',
            "    proxy_args=()",
        ]
        if session_policy:
            L += [
                '    sess_addr="${DBUS_SESSION_BUS_ADDRESS:-unix:path=${XDG_RUNTIME_DIR:-}/bus}"',
                f'    proxy_args+=("$sess_addr" "$pdir/session" --filter {" ".join(session_policy)})',
            ]
        if system_policy:
            L.append(f'    proxy_args+=("unix:path=/run/dbus/system_bus_socket" "$pdir/system" --filter {" ".join(system_policy)})')
        L.append("    pcmd=(xdg-dbus-proxy)")
        if fc:
            app_id = "io.github.tamikhui.Appseal.App" + (re.sub("[^A-Za-z0-9]", "", app_hash) or "x")
            shared = "shared=network;ipc;\\n" if perms.network else ""
            L += [
                "    if [ \"$fc_ok\" = 1 ]; then",
                "        # The portal identifies the app by the proxy process's /.flatpak-info and the instance's bwrapinfo.json",
                "        # (the same way as for Flatpak apps): we run the proxy in its own bwrap with such a file.",
                '        instance="$$$RANDOM$RANDOM"',
                '        idir="$XDG_RUNTIME_DIR/.flatpak/$instance"',
                '        if mkdir -p "$XDG_RUNTIME_DIR/.flatpak" && mkdir -m 0700 "$idir"; then',
                f"            printf '[Application]\\nname=%s\\n\\n[Instance]\\ninstance-id=%s\\n\\n[Context]\\n{shared}' \\",
                f'                {q(app_id)} "$instance" > "$pdir/flatpak-info"',
                "            pbw=(bwrap --die-with-parent --new-session)",
                "            for d in /*; do",
                '                case "$d" in /proc|/dev|/sys) continue ;; esac',
                '                if [ -L "$d" ]; then pbw+=(--symlink "$(readlink "$d")" "$d")',
                '                elif [ "$d" = /run ] || [ "$d" = /tmp ] || [ "$d" = /var ]; then pbw+=(--bind "$d" "$d")',
                '                elif [ -d "$d" ]; then pbw+=(--ro-bind "$d" "$d"); fi',
                "            done",
                '            pbw+=(--dev /dev --bind "$pdir" "$pdir" --ro-bind "$pdir/flatpak-info" /.flatpak-info)',
                '            pcmd=("${pbw[@]}" xdg-dbus-proxy)',
                "        else",
                "            fc_ok=0",
                "        fi",
                "    fi",
            ]
        L += [
            '    "${pcmd[@]}" --fd=8 "${proxy_args[@]}" 8<"$pdir/alive" 7>&- &',
            "    proxy_pid=$!",
            "    for _ in $(seq 1 50); do",
        ]
        waits = []
        if session_policy:
            waits.append('[ -S "$pdir/session" ]')
        if system_policy:
            waits.append('[ -S "$pdir/system" ]')
        wait_expr = " && ".join(waits)
        L += [f"        {wait_expr} && break", "        sleep 0.1", "    done",
              f"    if {wait_expr}; then proxy_ok=1; fi",
              "fi",
              'if [ "$proxy_ok" = 1 ]; then']
        if session_policy:
            L += [
                '    add --ro-bind "$pdir/session" "${XDG_RUNTIME_DIR:-/run/user/$(id -u)}/bus"',
                '    add --setenv DBUS_SESSION_BUS_ADDRESS "unix:path=${XDG_RUNTIME_DIR:-/run/user/$(id -u)}/bus"',
            ]
        else:
            L.append(f"    add --setenv DBUS_SESSION_BUS_ADDRESS {NO_SESSION_BUS}")
        if system_policy:
            L += [
                '    add --ro-bind "$pdir/system" /run/dbus/system_bus_socket',
                '    add --setenv DBUS_SYSTEM_BUS_ADDRESS "unix:path=/run/dbus/system_bus_socket"',
            ]
        L.append("    add --die-with-parent")
        if fc:
            L += [
                '    if [ "$fc_ok" = 1 ]; then',
                '        add --bind-try "$XDG_RUNTIME_DIR/doc/by-app/' + app_id + '" "$XDG_RUNTIME_DIR/doc"',
                "        add --setenv GTK_USE_PORTAL 1",
                "        add --json-status-fd 10",
                '        exec 10>"$idir/bwrapinfo.json"',
                "    fi",
            ]
        L.append("else")
        if hard:
            L.append('    fail "xdg-dbus-proxy failed to start"')
        else:
            L += ["    " + x for x in no_bus]
        L.append("fi")
    else:
        # An explicit but non-existent address: otherwise GTK/libdbus start dbus-launch + dbus-daemon inside
        # the sandbox themselves, and they keep running after the app is closed. The value "disabled:" does not work:
        # Rust apps (zbus) answer it with "unsupported transport".
        L += no_bus

    if perms.portal_settings:
        # GTK3/WebKitGTK (Tauri etc.) do not read the theme from the portal, and the host's dconf is not visible
        # inside the sandbox, so the app stays light. That is why we pass the host's dark scheme through GTK_THEME and,
        # with a private HOME, through gtk-3.0/settings.ini (WebKitGTK looks exactly at gtk-application-prefer-dark-theme).
        L += [
            "", "# --- theme: host color scheme -> GTK_THEME and gtk-3.0/settings.ini (the portal does not deliver it to GTK3) ---",
            "dark=0",
            'if command -v gsettings >/dev/null 2>&1; then',
            '    case "$(gsettings get org.gnome.desktop.interface color-scheme 2>/dev/null)" in *prefer-dark*) dark=1 ;; esac',
            'fi',
            'if [ "$dark" = 1 ] && [ -z "${GTK_THEME:-}" ]; then',
            '    gt=$(gsettings get org.gnome.desktop.interface gtk-theme 2>/dev/null | tr -d "\'" || true)',
            '    case "$gt" in ""|*[!A-Za-z0-9._+-]*) gt=Adwaita ;; esac',
            '    add --setenv GTK_THEME "${gt%:dark}:dark"',
            'fi',
        ]
        if not perms.filesystem_home:
            L += [
                "# Only Appseal manages this file (by its marker): we do not touch a foreign settings.ini or the app's own.",
                'gtk_ini="$APPHOME/.config/gtk-3.0/settings.ini"',
                'gtk_tag="# appseal-managed:"',  # detection uses only this stable prefix, so files marked by older wrappers still match
                'gtk_mark="$gtk_tag dark theme follows the system"',
                'if [ "$dark" = 1 ]; then',
                '    if [ ! -e "$gtk_ini" ] || grep -qF "$gtk_tag" "$gtk_ini" 2>/dev/null; then',
                '        mkdir -p "$(dirname "$gtk_ini")" && printf "%s\\n[Settings]\\ngtk-application-prefer-dark-theme=1\\n" "$gtk_mark" > "$gtk_ini"',
                "    fi",
                'elif [ -f "$gtk_ini" ] && grep -qF "$gtk_tag" "$gtk_ini" 2>/dev/null; then',
                '    rm -f "$gtk_ini"',
                "fi",
            ]

    # ------------------------------------------------------------ devices
    L += ["", "# --- devices ---"]
    if perms.device_dri:
        L += [
            "add --dev-bind-try /dev/dri /dev/dri",
            "for dev in /dev/nvidia*; do",
            '    [ -e "$dev" ] && add --dev-bind "$dev" "$dev"',
            "done",
        ]
    if perms.device_kvm:
        L.append("add --dev-bind-try /dev/kvm /dev/kvm")
    if perms.device_usb:
        L.append("add --dev-bind-try /dev/bus/usb /dev/bus/usb")
    if perms.device_camera:
        L += [
            "for dev in /dev/video* /dev/media*; do",
            '    [ -e "$dev" ] && add --dev-bind "$dev" "$dev"',
            "done",
        ]
    if perms.device_dri or perms.device_usb or perms.device_camera:
        L.append("add --ro-bind /sys /sys  # needed by Mesa, libusb and cameras to enumerate devices")

    # -------------------------------------------------------------- environment
    L += [
        "",
        "# --- environment ---",
        "# There is no FUSE inside bwrap, so the AppImage is unpacked into a temporary directory.",
        "add --setenv APPIMAGE_EXTRACT_AND_RUN 1",
    ]
    for k in sorted(perms.env_vars):
        L.append(f"add --setenv {q(k)} {q(perms.env_vars[k])}")

    # ---------------------------------------------------------------- launch
    redir = " 9< <(seccomp_bpf)" if bpf_b64 else ""
    target = " ".join(q(c) for c in command) if command else '"$APPIMAGE" "$@"'
    L.append("")
    if needs_cleanup:
        # exec is not possible: after the app exits the proxy and the temporary directory must be removed.
        L += [
            f'"${{args[@]}}" -- {target}{redir} <&0 &',
            "child=$!",
            "trap 'kill -TERM \"$child\" 2>/dev/null' TERM INT HUP",
            'wait "$child"; rc=$?',
            "trap - TERM INT HUP",
            'if kill -0 "$child" 2>/dev/null; then wait "$child"; rc=$?; fi',
            'exit "$rc"',
        ]
    else:
        L.append(f'exec "${{args[@]}}" -- {target}{redir}')
    L.append("")
    return "\n".join(L)


def generate_wrapper(appimage: str, perms: Permissions, out_path: pathlib.Path,
                     app_hash: str = "") -> pathlib.Path:
    paths.atomic_write(out_path, render_wrapper(appimage, perms, app_hash), mode=0o755)
    return out_path


def read_wrapper_meta(path: pathlib.Path) -> dict:
    """Reads the service lines `# appseal-key: value` from the wrapper header."""
    meta = {}
    try:
        with open(path, encoding="utf-8") as fh:
            for _ in range(12):
                m = _META_RE.match(fh.readline().rstrip("\n"))
                if m:
                    meta[m.group(1)] = m.group(2)
    except OSError:
        pass
    return meta


def wrapper_is_stale(wrapper: pathlib.Path, appimage: str) -> bool:
    """The wrapper is stale: old format, or the AppImage moved and the recorded path no longer exists."""
    meta = read_wrapper_meta(wrapper)
    if meta.get("wrapper-version") != str(WRAPPER_VERSION):
        return True
    recorded = meta.get("appimage", "")
    return recorded != os.path.realpath(appimage) and not os.path.exists(recorded)


# --------------------------------------------------------------- .desktop

def _desktop_escape(s: str) -> str:
    return (s.replace("\\", "\\\\").replace("\n", "\\n")
             .replace("\r", "\\r").replace("\t", "\\t"))


def _desktop_exec_quote(arg: str) -> str:
    """Quoting of an Exec= argument per the Desktop Entry Specification."""
    arg = arg.replace("%", "%%")
    if not re.search(r"[\s\"'\\<>~|&;$*?#()`]", arg):
        return arg
    quoted = re.sub(r'(["`$\\])', r"\\\1", arg)  # the quoting rule
    quoted = quoted.replace("\\", "\\\\")         # then string escaping
    return f'"{quoted}"'


def generate_desktop(name: str, appimage: str, wrapper: pathlib.Path,
                     out_path: pathlib.Path, icon: str = APP_ID,
                     app_hash: str = "") -> pathlib.Path:
    lines = [
        "[Desktop Entry]",
        "Type=Application",
        f"Name={_desktop_escape(name)} (Appseal)",
        f"Exec={_desktop_exec_quote(str(wrapper))} %U",
        f"Icon={_desktop_escape(icon)}",
        "Terminal=false",
        "Categories=Utility;",
        f"Comment={_desktop_escape('Sandboxed via Appseal/bwrap: ' + appimage)}",
        f"X-Appseal-Profile={app_hash}",
        "",
    ]
    paths.atomic_write(out_path, "\n".join(lines))
    return out_path


# --------------------------------------------------------- integration files

def ensure_executable(appimage: str) -> bool:
    """Without the x bit bwrap cannot run the file. True if the file is executable."""
    if os.access(appimage, os.X_OK):
        return True
    try:
        os.chmod(appimage, os.stat(appimage).st_mode | 0o111)  # like `chmod +x`
    except OSError:
        return False
    return os.access(appimage, os.X_OK)


def apply_profile(appimage: str, name: str, app_hash: str, perms: Permissions,
                  icon: str = APP_ID, title: str = None):
    """Writes the wrapper and the menu entry for the FINAL permissions `perms`. Does not touch the profile.

    `name` determines the file names (stable), `title` is the label in the menu."""
    w = wrapper_path(app_hash, name)
    d = desktop_path(app_hash, name)
    generate_wrapper(appimage, perms, w, app_hash)
    generate_desktop(title or name, appimage, w, d, icon=icon, app_hash=app_hash)
    return w, d


def is_integrated(name: str, app_hash: str) -> bool:
    return wrapper_path(app_hash, name).exists()


def remove_integration(name: str, app_hash: str) -> list:
    """Removes the wrapper and the .desktop file. The profile and the app's data stay."""
    removed = []
    for p in (wrapper_path(app_hash, name), desktop_path(app_hash, name)):
        try:
            p.unlink()
            removed.append(p)
        except FileNotFoundError:
            pass
    return removed


# ------------------------------------------------------------------ launch

def host_command(script: pathlib.Path, *args: str) -> list:
    """Command that runs a script on the host (from inside Flatpak — through flatpak-spawn)."""
    cmd = [str(script), *args]
    return ["flatpak-spawn", "--host"] + cmd if paths.is_flatpak() else cmd


def write_run_script(appimage: str, perms: Permissions, app_hash: str) -> pathlib.Path:
    """A script for launching "right now": the same permissions, but without a menu entry."""
    script = paths.run_script_path(app_hash)
    generate_wrapper(appimage, perms, script, app_hash)
    return script


def spawn(script: pathlib.Path, log_file: pathlib.Path, args=()) -> subprocess.Popen:
    """Runs the wrapper on the host; the output goes to the log file."""
    log_file.parent.mkdir(parents=True, exist_ok=True)
    with open(log_file, "wb") as logf:
        return subprocess.Popen(host_command(script, *args), stdin=subprocess.DEVNULL,
                                stdout=logf, stderr=subprocess.STDOUT, start_new_session=True)
