import subprocess, sys, time, os, re, shutil

mon = subprocess.Popen(["gdbus", "monitor", "--session", "--dest", "org.freedesktop.portal.Desktop"],
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
time.sleep(1.5)
out = subprocess.run([
    "gdbus", "call", "--session", "--dest", "org.freedesktop.portal.Desktop",
    "--object-path", "/org/freedesktop/portal/desktop",
    "--method", "org.freedesktop.portal.Screenshot.Screenshot",
    "", '{"interactive": <false>}',
], capture_output=True, text=True)
print("call:", out.stdout.strip(), out.stderr.strip())
uri = None
deadline = time.time() + 20
while time.time() < deadline:
    line = mon.stdout.readline()
    if not line:
        break
    if "Response" in line or "uri" in line:
        print("MON:", line.strip())
        m = re.search(r"'uri': '([^']+)'", line)
        if m:
            uri = m.group(1)
            break
mon.kill()
if uri:
    path = uri.replace("file://", "")
    dest = sys.argv[1] if len(sys.argv) > 1 else "shot.png"
    shutil.copy(path, dest)
    print("saved", dest, os.path.getsize(dest))
else:
    print("no uri")
