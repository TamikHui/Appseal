#!/usr/bin/env python3
"""Diagnostics for "no window opens in the sandbox".

Run it in a regular terminal on the host (not inside Flatpak):

    python3 tools/diagnose.py                       # check the display inside the sandbox
    python3 tools/diagnose.py ~/AppImages/X.AppImage  # plus launch the AppImage itself

For each sandbox variant (all Appseal settings and individual bwrap flags) a probe is run:
can X11 and Wayland be opened from inside. With a path to an AppImage it is also launched for
a few seconds (windows may flash) — success means no "Failed to initialize" appears.
The script installs nothing and changes no settings; temporary files go to ~/.cache/appseal/diag.
"""
import os
import pathlib
import shutil
import signal
import subprocess
import sys
import tempfile
import time

SRC = pathlib.Path(__file__).resolve().parent.parent / "src"
for cand in (SRC, pathlib.Path("/app/share/appseal"), pathlib.Path("/usr/share/appseal")):
    if (cand / "sandbox.py").exists():
        sys.path.insert(0, str(cand))
        break

import sandbox  # noqa: E402
from permissions import Permissions  # noqa: E402

PROBE = r'''#!/usr/bin/env python3
import ctypes, ctypes.util, os, socket, subprocess, sys

def lib(*names):
    for n in names:
        try:
            return ctypes.CDLL(n)
        except OSError:
            pass

out = []
x11 = lib("libX11.so.6")
if x11:
    x11.XOpenDisplay.restype = ctypes.c_void_p
    out.append("X11=" + ("ok" if x11.XOpenDisplay(None) else "FAIL"))
else:
    out.append("X11=no libX11")
wl = lib("libwayland-client.so.0")
if wl:
    wl.wl_display_connect.restype = ctypes.c_void_p
    out.append("Wayland=" + ("ok" if wl.wl_display_connect(None) else "FAIL"))
else:
    out.append("Wayland=no libwayland")
for ver in ("3.0", "4.0"):
    for be in ("x11", "wayland"):
        code = ("import gi\ngi.require_version('Gtk','%s')\nfrom gi.repository import Gtk\n"
                "import sys\nsys.exit(0 if Gtk.init_check()[0] else 3)" % ver) if ver == "3.0" else (
                "import gi\ngi.require_version('Gtk','4.0')\nfrom gi.repository import Gtk\n"
                "import sys\nsys.exit(0 if Gtk.init_check() else 3)")
        try:
            r = subprocess.run([sys.executable, "-c", code], env=dict(os.environ, GDK_BACKEND=be),
                               capture_output=True, timeout=20)
            err = [ln for ln in r.stderr.decode(errors="replace").splitlines()
                   if ln.strip() and "dconf" not in ln and "a11y" not in ln]
            if r.returncode == 0:
                res = "ok"
            elif "No module named" in " ".join(err) or "not available" in " ".join(err):
                res = "no gi"
            else:
                res = "FAIL" + (f" ({err[-1][:70]})" if err else "")
            out.append(f"GTK{ver[0]}/{be}={res}")
        except Exception as e:
            out.append(f"GTK{ver[0]}/{be}=error {e.__class__.__name__}")
print(" ".join(out))
print("env: DISPLAY=%s WAYLAND_DISPLAY=%s XAUTHORITY=%s XDG_RUNTIME_DIR=%s" % tuple(
    os.environ.get(k, "-") for k in ("DISPLAY", "WAYLAND_DISPLAY", "XAUTHORITY", "XDG_RUNTIME_DIR")))
xs = [f for f in os.listdir("/tmp/.X11-unix")] if os.path.isdir("/tmp/.X11-unix") else None
print("sockets in /tmp/.X11-unix:", xs)
xa = os.environ.get("XAUTHORITY")
print("XAUTHORITY is readable:", bool(xa and os.access(xa, os.R_OK)))
'''

# (name, permission overrides, edits to the wrapper text)
VARIANTS = [
    ("default", {}, []),
    ("without seccomp", {"feature_seccomp": False}, []),
    ("X11 only", {"socket_wayland": False}, []),
    ("Wayland only", {"socket_x11": False}, []),
    ("without network", {"network": False}, []),
    ("without home folder", {"filesystem_home": False}, []),
    ("without --unshare-ipc", {}, [("--unshare-ipc ", "")]),
    ("without --unshare-pid", {}, [("--unshare-pid ", "")]),
    ("without --new-session", {}, [("--new-session ", "")]),
    ("everything off", {"feature_seccomp": False},
     [("--unshare-ipc ", ""), ("--unshare-pid ", ""), ("--new-session ", "")]),
]


def make_wrapper(target, overrides, edits, out):
    perms = Permissions(**overrides)
    sandbox.generate_wrapper(str(target), perms, out, "d1a9d1a9d1a9d1a9")
    text = out.read_text()
    text = text.replace("args=(bwrap ", "args=(bwrap --die-with-parent ", 1)   # so the trial launch leaves no processes behind
    for old, new in edits:
        text = text.replace(old, new, 1)
    out.write_text(text)
    out.chmod(0o755)


def run_probe(wrapper):
    r = subprocess.run([str(wrapper)], capture_output=True, text=True, timeout=120)
    lines = [ln for ln in r.stdout.splitlines() if ln.strip()]
    if r.returncode != 0 and not lines:
        return "failed to start: " + (r.stderr.strip().splitlines() or ["?"])[-1]
    return lines[0] if lines else "no output"


def run_real(wrapper, seconds=8):
    log = tempfile.TemporaryFile()
    p = subprocess.Popen([str(wrapper)], stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
    end = time.monotonic() + seconds
    while time.monotonic() < end and p.poll() is None:
        time.sleep(0.2)
    alive = p.poll() is None
    if alive:
        os.killpg(p.pid, signal.SIGTERM)
        try:
            p.wait(5)
        except subprocess.TimeoutExpired:
            os.killpg(p.pid, signal.SIGKILL)
    log.seek(0)
    text = log.read().decode(errors="replace")
    if "Failed to initialize" in text or "cannot open display" in text.lower():
        return "FAIL (GTK did not start)"
    return "works" if alive else f"exited with code {p.returncode}"


def main():
    if shutil.which("bwrap") is None:
        print("bwrap (bubblewrap) not found.")
        return 1
    if os.path.exists("/.flatpak-info"):
        print("Run the script in a regular terminal on the host, not inside Flatpak.")
        return 1
    app = pathlib.Path(sys.argv[1]).expanduser().resolve() if len(sys.argv) > 1 else None
    if app and not (app.is_file() and os.access(app, os.X_OK)):
        print(f"File not found or not executable: {app}")
        return 1
    work = pathlib.Path.home() / ".cache/appseal/diag"
    work.mkdir(parents=True, exist_ok=True)
    probe = work / "probe.py"
    probe.write_text(PROBE)
    probe.chmod(0o755)

    print("== host environment ==")
    for k in ("XDG_SESSION_TYPE", "DISPLAY", "WAYLAND_DISPLAY", "XAUTHORITY", "XDG_RUNTIME_DIR", "GDK_BACKEND"):
        print(f"  {k}={os.environ.get(k, '-')}")
    print("  bwrap:", subprocess.run(["bwrap", "--version"], capture_output=True, text=True).stdout.strip())
    print()
    print("== display probe inside the sandbox ==")
    for name, overrides, edits in VARIANTS:
        w = work / "probe-wrapper"
        make_wrapper(probe, overrides, edits, w)
        print(f"[{name}]\n    {run_probe(w)}")
    if app:
        print()
        print(f"== launching {app.name} ({8} s per variant) ==")
        for name, overrides, edits in VARIANTS:
            w = work / "real-wrapper"
            make_wrapper(app, overrides, edits, w)
            print(f"[{name}] {run_real(w)}")
    print()
    print("Please send the entire output.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
