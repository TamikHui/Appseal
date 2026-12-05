"""Launch diagnostics: checks the connection to X11 and Wayland from outside and inside the sandbox.

`appseal --diagnose FILE.AppImage` prints a report that shows at which step graphics initialization
breaks (socket, permissions, X authorization) and whether it reproduces without the sandbox.
"""
import pathlib
import shlex
import subprocess
import sys
import time
import uuid

import appseal_paths as paths
import profiles
import sandbox

# Executed by the host's interpreter (stdlib only), hence a string rather than an importable module.
PROBE = r'''
import os, socket, struct, sys

def conn(addr):
    s = socket.socket(socket.AF_UNIX)
    s.settimeout(3)
    try:
        s.connect(addr)
        return s, "ok"
    except OSError as e:
        s.close()
        return None, f"{type(e).__name__} (errno {e.errno}: {e.strerror})"

def stat(path):
    try:
        st = os.stat(path)
        return f"exists, mode {oct(st.st_mode & 0o7777)}, uid {st.st_uid}"
    except OSError as e:
        return f"missing ({e.strerror})"

def xauth_entries(path):
    data = open(path, "rb").read()
    i, ents = 0, []
    def rd():
        nonlocal i
        n = struct.unpack(">H", data[i:i + 2])[0]
        i += 2
        v = data[i:i + n]
        i += n
        return v
    while i + 2 <= len(data):
        fam = struct.unpack(">H", data[i:i + 2])[0]
        i += 2
        ents.append((fam, rd(), rd(), rd(), rd()))
    return ents

def handshake(sock, name, data):
    pad = lambda b: b + b"\0" * (-len(b) % 4)
    # little-endian ('l'): modern Xwayland rejects clients with the opposite byte order
    sock.sendall(b"l\0" + struct.pack("<HHHH", 11, 0, len(name), len(data)) + b"\0\0" + pad(name) + pad(data))
    head = sock.recv(8)
    if not head:
        return "the server closed the connection without replying"
    status = head[0]
    if status == 1:
        return "success (the server accepted the authorization)"
    if status == 0:
        reason = sock.recv(head[1] + 3)[:head[1]].decode("utf-8", "replace") if head[1] else ""
        return f"REFUSED: {reason or 'no reason given'}"
    return f"reply code {status}"

def p(k, v):
    print(f"  {k}: {v}")

e = os.environ
p("user", f"uid={os.getuid()} gid={os.getgid()} host={socket.gethostname()}")
for k in ("DISPLAY", "WAYLAND_DISPLAY", "XAUTHORITY", "XDG_RUNTIME_DIR", "GDK_BACKEND", "XDG_SESSION_TYPE"):
    p(k, e.get(k, "(not set)"))
rd = e.get("XDG_RUNTIME_DIR", "")
p("XDG_RUNTIME_DIR on disk", stat(rd) if rd else "(not set)")

disp = e.get("DISPLAY", "")
if disp.startswith(":"):
    num = disp[1:].split(".")[0]
    path = f"/tmp/.X11-unix/X{num}"
    p("X11: socket", f"{path}: {stat(path)}")
    sock_p, r1 = conn(path)
    sock_a, r2 = conn("\0" + path)
    p("X11: connection by path", r1)
    p("X11: connection via abstract socket", r2)
    xa = e.get("XAUTHORITY") or os.path.expanduser("~/.Xauthority")
    p("X11: authorization file", f"{xa}: {stat(xa)}")
    try:
        ents = xauth_entries(xa)
        p("X11: entries in the file", len(ents))
        host = socket.gethostname().encode()
        good = [x for x in ents if x[3] == b"MIT-MAGIC-COOKIE-1" and x[2] in (b"", num.encode())
                and (x[0] == 65535 or (x[0] == 256 and x[1] == host))]
        p("X11: matching entries (by host name and number)", len(good))
        live = sock_p or sock_a
        for n, (_f, _a, _n, name, data) in enumerate(good[:3]):
            s, _ = conn(path) if sock_p else conn("\0" + path)
            p(f"X11: handshake with entry {n + 1}", handshake(s, name, data) if s else "no connection")
        if not good and live:
            s, _ = conn(path) if sock_p else conn("\0" + path)
            p("X11: handshake without authorization", handshake(s, b"", b"") if s else "no connection")
    except OSError as ex:
        p("X11: reading the authorization file", f"{type(ex).__name__} ({ex.strerror})")
    except (struct.error, IndexError):
        p("X11: authorization file", "could not be parsed")
else:
    p("X11", "DISPLAY is not set")

wl = e.get("WAYLAND_DISPLAY", "")
if wl:
    wp = wl if wl.startswith("/") else os.path.join(rd, wl)
    p("Wayland: socket", f"{wp}: {stat(wp)}")
    s, r = conn(wp)
    p("Wayland: connection", r)
else:
    p("Wayland", "WAYLAND_DISPLAY is not set")

GTK = (
    "import sys\n"
    "try:\n"
    "    import gi\n"
    "    gi.require_version('Gtk', sys.argv[1])\n"
    "    from gi.repository import Gtk\n"
    "except Exception as e:\n"
    "    print('unavailable (' + type(e).__name__ + ')')\n"
    "    sys.exit(0)\n"
    "r = Gtk.init_check()\n"
    "print('ok' if (r[0] if isinstance(r, tuple) else r) else 'FAILED TO INITIALIZE')\n"
)
import subprocess
for ver in ("3.0", "4.0"):
    for backend in (None, "x11", "wayland"):
        env = dict(os.environ)
        env.pop("GDK_BACKEND", None)
        if backend:
            env["GDK_BACKEND"] = backend
        label = f"GTK {ver[0]} (system), backend {backend or 'default'}"
        try:
            r = subprocess.run([sys.executable, "-I", "-c", GTK, ver], capture_output=True, text=True,
                               timeout=20, env=env, stdin=subprocess.DEVNULL)
            line = (r.stdout.strip().splitlines() or ["(empty output, code %d)" % r.returncode])[-1]
        except subprocess.TimeoutExpired:
            line = "did not finish within 20 s"
        except OSError as ex:
            line = f"failed to start ({ex.strerror})"
        p(label, line)
        if line.startswith("unavailable") and backend is None:
            break

for d in ("/dev/dri", "/dev/shm", "/tmp"):
    p(d, "exists, write " + ("allowed" if os.access(d, os.W_OK) else "denied") if os.path.exists(d) else "missing")
'''


def _run(cmd, timeout=40) -> str:
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired:
        return "  did not finish within the allotted time"
    except OSError as e:
        return f"  could not be started: {e}"
    text = (r.stdout + r.stderr).rstrip()
    return text or f"  (empty output, code {r.returncode})"


def host_probe() -> str:
    cmd = ["/usr/bin/python3", "-I", "-c", PROBE]
    return _run((["flatpak-spawn", "--host"] if paths.is_flatpak() else []) + cmd)


def sandbox_probe(info: dict, perms) -> str:
    script = paths.cache_dir() / f"diag-{info['hash']}.sh"
    paths.atomic_write(script, sandbox.render_wrapper(
        info["path"], perms, info["hash"], command=["/usr/bin/python3", "-I", "-c", PROBE]), mode=0o755)
    try:
        return _run(sandbox.host_command(script))
    finally:
        try:
            script.unlink()
        except OSError:
            pass


def report(info: dict) -> str:
    perms = profiles.app_effective(info["hash"])
    relaxed = type(perms).from_dict({**perms.to_dict(), "feature_seccomp": False})
    parts = [
        f"Appseal: diagnostics for {info['name']} ({info['path']})",
        f"Permissions: Wayland={perms.socket_wayland}, X11={perms.socket_x11}, network={perms.network}, "
        f"seccomp={perms.feature_seccomp}, home folder={perms.filesystem_home}",
        "", "== Without the sandbox (host) ==", host_probe(),
        "", "== In the sandbox, as in a normal launch ==", sandbox_probe(info, perms),
    ]
    if perms.feature_seccomp:
        parts += ["", "== In the sandbox without the seccomp filter ==", sandbox_probe(info, relaxed)]
    return "\n".join(parts)


# ------------------------------------------------ finding the cause: removing restrictions one by one

# (name, what to replace, with what) — edits to the wrapper text; checked by a test
RELAXATIONS = (
    ("without IPC isolation", "--unshare-ipc ", ""),
    ("without process isolation (PID)", "--unshare-pid ", ""),
    ("shared host /tmp", "add --tmpfs /tmp", "add --bind /tmp /tmp"),
    ("shared runtime directory (XDG_RUNTIME_DIR)",
     'if [ -n "${XDG_RUNTIME_DIR:-}" ]; then add --perms 0700 --tmpfs "$XDG_RUNTIME_DIR"; fi', ":"),
)


# Not relaxations but environment variables: they show which GTK backend gets chosen and give verbose output
ENV_VARIANTS = (
    ("GDK_BACKEND=x11 (X11 only)", (("GDK_BACKEND", "x11"),)),
    ("GDK_BACKEND=wayland (Wayland only)", (("GDK_BACKEND", "wayland"),)),
    ("with verbose output (WAYLAND_DEBUG, G_MESSAGES_DEBUG)", (("WAYLAND_DEBUG", "1"), ("G_MESSAGES_DEBUG", "all"))),
)
ENV_ANCHOR = "add --setenv APPIMAGE_EXTRACT_AND_RUN 1"


def _instrument(text: str, token: str) -> str:
    """For diagnostics: a process marker (so it can be killed) and dying together with the parent."""
    return text.replace("bwrap --new-session", f"bwrap --die-with-parent --setenv APPSEAL_DIAG {token} --new-session", 1)


def build_variants(info: dict, perms) -> list:
    """[(name, script text)] — from a normal launch to "almost no sandbox"."""
    base = sandbox.render_wrapper(info["path"], perms, info["hash"])
    relaxed = type(perms).from_dict({**perms.to_dict(), "feature_seccomp": False})
    out = [("normal launch (as from the menu)", base)]
    if perms.feature_seccomp:
        out.append(("without the seccomp filter", sandbox.render_wrapper(info["path"], relaxed, info["hash"])))
    for label, old, new in RELAXATIONS:
        if old in base:
            out.append((label, base.replace(old, new, 1)))
    if ENV_ANCHOR in base:
        for label, pairs in ENV_VARIANTS:
            extra = "".join(f"\nadd --setenv {k} {v}" for k, v in pairs)
            out.append((label, base.replace(ENV_ANCHOR, ENV_ANCHOR + extra, 1)))
    real = shlex.quote(info["path"])
    for label, extract in (("minimal: bwrap only, extract-and-run", True),
                           ("minimal: bwrap only, standard launch (FUSE)", False)):
        env = "export APPIMAGE_EXTRACT_AND_RUN=1\n" if extract else ""
        out.append((label, f"#!/usr/bin/env bash\n{env}exec bwrap --new-session --bind / / --dev-bind /dev /dev "
                           f"--proc /proc -- {real}\n"))
    return out


def run_variant(text: str, timeout: float = 12.0, keep_log=None, tail_lines: int = 4) -> str:
    """Runs a variant; it "works" if the process is still alive after `timeout`."""
    token = uuid.uuid4().hex[:12]
    script = paths.cache_dir() / f"diag-run-{token}.sh"
    log = paths.cache_dir() / f"diag-run-{token}.log"
    paths.atomic_write(script, _instrument(text, token), mode=0o755)
    try:
        with open(log, "wb") as logf:
            proc = subprocess.Popen(sandbox.host_command(script), stdin=subprocess.DEVNULL, stdout=logf,
                                    stderr=subprocess.STDOUT, start_new_session=True)
            try:
                rc = proc.wait(timeout=timeout)
                alive = False
            except subprocess.TimeoutExpired:
                alive, rc = True, None
                kill = ["pkill", "-f", "--", f"APPSEAL_DIAG {token}"]
                subprocess.run((["flatpak-spawn", "--host"] if paths.is_flatpak() else []) + kill,
                               capture_output=True, timeout=15)
                try:
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    proc.kill()
        full = log.read_text(errors="replace")
        if keep_log is not None:
            try:
                paths.atomic_write(keep_log, full)
            except OSError:
                pass
        tail = [ln.strip() for ln in full.splitlines()
                if ln.strip() and not ln.startswith("Appseal: display")][-tail_lines:]
        if alive:
            return f"WORKS (process alive after {timeout:.0f} s)"
        failed_gtk = any("Failed to initialize GTK" in ln for ln in tail)
        note = "; ".join(t[:160] for t in tail)
        return f"EXITED, code {rc}" + (' — "Failed to initialize GTK"' if failed_gtk else "") + (f" [{note}]" if note else "")
    finally:
        for f in (script, log):
            try:
                f.unlink()
            except OSError:
                pass
        time.sleep(1)       # let the display server release the window, otherwise the next launch may run into it


def bisect_report(info: dict, timeout: float = 12.0) -> str:
    perms = profiles.app_effective(info["hash"])
    lines = [f"Appseal: root-cause search for {info['name']} ({info['path']})",
             "The app is launched several times in a row with different restrictions and closes itself.", ""]
    logdir = paths.cache_dir() / "diag"
    for n, (label, text) in enumerate(build_variants(info, perms), 1):
        lines.append(f"- {n}. {label}: {run_variant(text, timeout, keep_log=logdir / f'{n}.log')}")
    lines += ["", f"Full logs of every launch: {logdir}/<number>.log"]
    return "\n".join(lines)


def main(argv) -> int:
    import appimage_manager
    run = bool(argv) and argv[0] == "--run"
    argv = argv[1:] if run else argv
    if not argv:
        print("Usage: appseal --diagnose [--run] FILE.AppImage", file=sys.stderr)
        return 2
    path = pathlib.Path(argv[0]).expanduser()
    if not path.is_file():
        print(f"Appseal: file not found: {path}", file=sys.stderr)
        return 2
    info = appimage_manager.get_appimage_info(path)
    print(bisect_report(info) if run else report(info))
    return 0
