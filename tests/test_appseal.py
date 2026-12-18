"""Appseal tests. Run: python3 -m unittest discover -s tests -v

They work on bare Python (no GTK). The integration tests run the real
bwrap / xdg-dbus-proxy and are skipped if those are missing from the environment.
"""
import base64
import hashlib
import json
import os
import pathlib
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import unittest

SRC = pathlib.Path(__file__).resolve().parent.parent / "src"
sys.path.insert(0, str(SRC))

import appimage_manager as am  # noqa: E402
import appimage_meta  # noqa: E402
import appseal_paths as paths  # noqa: E402
import diagnose  # noqa: E402
import menu_entries  # noqa: E402
import mimeassoc  # noqa: E402
import profiles  # noqa: E402
import sandbox  # noqa: E402
import seccomp  # noqa: E402
import settings  # noqa: E402
from permissions import (Permissions, apply_overrides, diff_from_defaults,  # noqa: E402
                         sanitize_overrides, valid_dbus_name)

# 1x1 PNG
PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==")


def _unmount_fuse(root):
    """Unmounts FUSE directories (for example, gvfs) inside the temporary directory.

    Otherwise shutil.rmtree fails with "Transport endpoint is not connected" (ENOTCONN).
    """
    root = str(root)
    try:
        mounts = pathlib.Path("/proc/self/mountinfo").read_text().splitlines()
    except OSError:
        return
    points = []
    for line in mounts:
        parts = line.split()
        if len(parts) > 4:
            mp = parts[4].encode().decode("unicode_escape")
            if mp == root or mp.startswith(root + os.sep):
                points.append(mp)
    for mp in sorted(points, key=len, reverse=True):
        for cmd in (["fusermount3", "-uz", mp], ["fusermount", "-uz", mp], ["umount", "-l", mp]):
            if shutil.which(cmd[0]) and subprocess.run(cmd, capture_output=True).returncode == 0:
                break


class FakeHome(unittest.TestCase):
    """Each test lives in its own temporary HOME."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.home = pathlib.Path(self._tmp.name).resolve()
        self._old = {k: os.environ.get(k) for k in ("HOME", "XDG_CONFIG_HOME", "XDG_RUNTIME_DIR")}
        os.environ["HOME"] = str(self.home)
        os.environ.pop("XDG_CONFIG_HOME", None)
        self.run_dir = self.home / "run"
        self.run_dir.mkdir(mode=0o700)
        os.environ["XDG_RUNTIME_DIR"] = str(self.run_dir)
        self._old_dirs = am.SEARCH_DIRS
        am.SEARCH_DIRS = []
        self.addCleanup(self._restore)

    def _restore(self):
        am.SEARCH_DIRS = self._old_dirs
        for k, v in self._old.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        _unmount_fuse(self.home)
        self._tmp.cleanup()

    def make_appimage(self, rel="AppImages/Demo.AppImage", body="#!/bin/sh\necho hello\n"):
        p = self.home / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(body)
        p.chmod(0o755)
        return p

    def info_for(self, path):
        return am.get_appimage_info(pathlib.Path(path))


# ------------------------------------------------------------ identification

class IdentityTests(FakeHome):
    def test_versions_arch_and_noise_are_stripped(self):
        cases = {
            "Obsidian-1.5.3": "obsidian", "obsidian-1.6.0-x86_64": "obsidian",
            "krita-5.2.2-x86_64": "krita", "balenaEtcher-1.18.11-x64": "balenaetcher",
            "Cemu-2.0-86-x86_64": "cemu", "nvim-linux-x86_64": "nvim",
            "Bitwarden-2024.5.0-x86_64": "bitwarden", "Standard.Notes-3.0": "standard.notes",
            "7zip-23.01": "7zip", "App-a1b2c3d4": "app", "AppName_v1.2.3_rc1": "appname",
            "foo-bar-glibc2.29-x86_64": "foo-bar", "2048": "2048", "Telegram": "telegram",
        }
        for stem, slug in cases.items():
            self.assertEqual(am.split_name(stem)[1], slug, stem)

    def test_update_move_and_rename_of_version_keep_id(self):
        a = am.hash_path("/x/App-1.0.AppImage")
        self.assertEqual(a, am.hash_path("/y/z/App-2.3.4-x86_64.AppImage"))
        self.assertEqual(a, am.hash_path("/y/app-2.0.appimage"))     # case and extension
        self.assertNotEqual(a, am.hash_path("/x/Other-1.0.AppImage"))

    def test_size_no_longer_matters(self):
        a = self.make_appimage("a/App-1.0.AppImage", "x" * 100)
        b = self.make_appimage("b/App-2.0.AppImage", "x" * 5000)
        self.assertEqual(self.info_for(a)["hash"], self.info_for(b)["hash"])

    def test_legacy_formula_is_frozen(self):
        a = self.make_appimage("a/App.AppImage", "x" * 100)
        self.assertEqual(am.legacy_hash(str(a)), hashlib.sha256(b"App.AppImage:100").hexdigest()[:16])
        self.assertEqual(am.legacy_hash("/nope/Gone.AppImage"),
                         hashlib.sha256(b"Gone.AppImage").hexdigest()[:16])

    def test_info_fields(self):
        a = self.make_appimage("a/Obsidian-1.5.3.AppImage")
        i = self.info_for(a)
        self.assertEqual((i["name"], i["slug"], i["file_name"], i["legacy_name"]),
                         ("Obsidian", "obsidian", "Obsidian-1.5.3", "Obsidian-1.5.3"))


class DiscoveryTests(FakeHome):
    def test_finds_case_variants_and_depth_one(self):
        self.make_appimage("d/One.AppImage")
        self.make_appimage("d/Two.appimage")
        self.make_appimage("d/Three.APPIMAGE")
        self.make_appimage("d/sub/Four.AppImage")
        self.make_appimage("d/sub/deeper/Five.AppImage")   # deeper than the first level: we do not search there
        (self.home / "d/notes.txt").write_text("x")
        names = [p.name for p in am.find_appimages([self.home / "d"])]
        self.assertEqual(sorted(names), ["Four.AppImage", "One.AppImage", "Three.APPIMAGE", "Two.appimage"])

    def test_missing_and_duplicate_dirs_are_fine(self):
        self.make_appimage("d/One.AppImage")
        got = am.find_appimages([self.home / "d", self.home / "d", self.home / "missing"])
        self.assertEqual(len(got), 1)

    def test_versions_and_copies_collapse_into_newest(self):
        old = self.make_appimage("a/App-1.0.AppImage")
        new = self.make_appimage("b/App-2.0.AppImage")
        os.utime(old, (1, 1))
        infos = am.list_appimage_infos([self.home / "a", self.home / "b"])
        self.assertEqual(len(infos), 1)
        self.assertEqual(infos[0]["path"], str(new))
        self.assertEqual(infos[0]["copies"], [str(old)])


# ----------------------------------------------------------------- permissions

class PermissionsTests(FakeHome):
    def test_from_dict_ignores_junk(self):
        p = Permissions.from_dict({
            "network": "yes", "save": True, "bogus": 1, "device_kvm": True,
            "env_vars": {"OK_1": 5, "bad name": "x", 7: "y"},
            "filesystem_custom": ["str", {"path": "rel/path"}, {"path": "/a", "mode": "zzz"}, {"path": "~/b", "mode": "rw"}],
            "dbus_session_talk": ["org.foo.Bar", "nodots", 5, "org.foo.*", "org.foo.Bar"],
        })
        self.assertTrue(p.network)                       # "yes" is not a bool -> the default
        self.assertTrue(p.device_kvm)
        self.assertEqual(p.env_vars, {"OK_1": "5"})
        self.assertEqual(p.filesystem_custom, [{"path": "/a", "mode": "ro"}, {"path": "~/b", "mode": "rw"}])
        self.assertEqual(p.dbus_session_talk, ["org.foo.Bar", "org.foo.*"])
        self.assertTrue(callable(p.to_dict))             # the methods are not overwritten

    def test_dbus_name_validation(self):
        for ok in ("org.freedesktop.Notifications", "org.mpris.MediaPlayer2.*", "a.b", "org.kde.StatusNotifierItem-1-2"):
            self.assertTrue(valid_dbus_name(ok), ok)
        for bad in ("*", "nodots", "", "org..x", "org.foo bar", "org.foo;rm", 5, "x" * 300):
            self.assertFalse(valid_dbus_name(bad), bad)

    def test_layering(self):
        base = Permissions(filesystem_custom=[{"path": "/a", "mode": "ro"}], env_vars={"A": "1", "B": "1"},
                           dbus_session_talk=["org.x.A"])
        top = apply_overrides(base, {"network": False, "filesystem_custom": [{"path": "/a", "mode": "rw"}, {"path": "/b", "mode": "ro"}],
                                     "env_vars": {"B": "2", "C": "3"}, "dbus_session_talk": ["org.x.B", "org.x.A"]})
        self.assertFalse(top.network)
        self.assertEqual(top.filesystem_custom, [{"path": "/a", "mode": "rw"}, {"path": "/b", "mode": "ro"}])
        self.assertEqual(top.env_vars, {"A": "1", "B": "2", "C": "3"})
        self.assertEqual(top.dbus_session_talk, ["org.x.A", "org.x.B"])
        self.assertTrue(base.network and base.env_vars == {"A": "1", "B": "1"})   # the original is unchanged

    def test_diff_roundtrip(self):
        p = Permissions(network=False, device_usb=True, env_vars={"K": "v"})
        self.assertEqual(apply_overrides(Permissions(), diff_from_defaults(p)), p)
        self.assertEqual(diff_from_defaults(Permissions()), {})

    def test_sanitize_overrides_keeps_only_known(self):
        self.assertEqual(sanitize_overrides({"network": False, "x": 1, "portal_openuri": "no"}), {"network": False})
        self.assertEqual(sanitize_overrides([1]), {})


class ProfileTests(FakeHome):
    def test_v2_roundtrip_and_atomic(self):
        f = self.home / "p.json"
        profiles.Profile({"network": False, "env_vars": {"A": "1"}}).save(f)
        raw = json.loads(f.read_text())
        self.assertEqual(raw["version"], 2)
        self.assertEqual(profiles.Profile.load(f).overrides, {"network": False, "env_vars": {"A": "1"}})
        self.assertEqual(list(self.home.glob("p.json.*")), [])

    def test_v1_profile_becomes_overrides(self):
        f = self.home / "old.json"
        f.write_text(json.dumps(Permissions(network=False, filesystem_pictures=True).to_dict()))
        self.assertEqual(profiles.Profile.load(f).overrides, {"network": False, "filesystem_pictures": True})

    def test_corrupt_profile_is_backed_up(self):
        f = self.home / "p.json"
        f.write_text("{ not json")
        self.assertEqual(profiles.Profile.load(f).overrides, {})
        backups = list(self.home.glob("p.json.corrupt-*"))
        self.assertEqual([b.read_text() for b in backups], ["{ not json"])
        f.write_text("[1, 2]")
        self.assertEqual(profiles.Profile.load(f).overrides, {})
        self.assertEqual(sorted(b.read_text() for b in self.home.glob("p.json.corrupt-*")), ["[1, 2]", "{ not json"])

    def test_global_then_app_layers(self):
        profiles.save_global(profiles.Profile({"network": False, "env_vars": {"G": "1"}}))
        profiles.save_app("h1", profiles.Profile({"network": True}))
        self.assertTrue(profiles.app_effective("h1").network)              # the application beats the shared settings
        self.assertFalse(profiles.app_effective("other").network)          # without its own profile, the shared ones apply
        self.assertEqual(profiles.app_effective("h1").env_vars, {"G": "1"})
        self.assertTrue(profiles.global_effective().network is False)

    def test_global_change_refreshes_integrated_wrappers(self):
        app = self.make_appimage()
        info = self.info_for(app)
        profiles.apply(info)
        w = sandbox.wrapper_path(info["hash"], info["name"])
        self.assertNotIn("--unshare-net", w.read_text())
        profiles.save_global(profiles.Profile({"network": False}))
        self.assertEqual(profiles.refresh_integrated([info]), 1)
        self.assertIn("--unshare-net", w.read_text())
        other = self.info_for(self.make_appimage("x/Other.AppImage"))
        self.assertEqual(profiles.refresh_integrated([other]), 0)        # without integration we do not touch it

    def test_stale_wrapper_follows_moved_appimage(self):
        app = self.make_appimage("old/App.AppImage")
        info = self.info_for(app)
        w, d = profiles.apply(info)
        moved = self.home / "new" / "App.AppImage"
        moved.parent.mkdir()
        shutil.move(str(app), moved)
        info2 = self.info_for(moved)
        self.assertEqual(info2["hash"], info["hash"])
        self.assertTrue(profiles.refresh_stale(info2))
        self.assertEqual(sandbox.read_wrapper_meta(w)["appimage"], str(moved))
        self.assertEqual(len(list(paths.desktop_dir().glob("*.desktop"))), 1)
        self.assertFalse(profiles.refresh_stale(info2))

    def test_copy_elsewhere_is_not_stale(self):
        app = self.make_appimage("a/App.AppImage")
        info = self.info_for(app)
        w, _ = profiles.apply(info)
        copy = self.make_appimage("b/App.AppImage")
        self.assertFalse(sandbox.wrapper_is_stale(w, str(copy)))

    def test_old_format_wrapper_is_stale(self):
        app = self.make_appimage()
        w = self.home / "old-wrapper"
        w.write_text("#!/bin/sh\nexec bwrap -- x\n")
        self.assertTrue(sandbox.wrapper_is_stale(w, str(app)))

    def test_legacy_migration_moves_profile_and_integration(self):
        app = self.make_appimage("a/Obsidian-1.5.3.AppImage", "x" * 77)
        info = self.info_for(app)
        old_h, old_name = info["legacy_hash"], info["legacy_name"]
        self.assertNotEqual(old_h, info["hash"])
        # the state as left by the previous version: a full v1 profile + a wrapper and .desktop under the old names
        paths.profile_path(old_h).parent.mkdir(parents=True)
        paths.profile_path(old_h).write_text(json.dumps(Permissions(network=False, socket_x11=False).to_dict()))
        sandbox.generate_wrapper(str(app), Permissions(), sandbox.wrapper_path(old_h, old_name), old_h)
        sandbox.generate_desktop(old_name, str(app), sandbox.wrapper_path(old_h, old_name),
                                 sandbox.desktop_path(old_h, old_name), app_hash=old_h)

        self.assertTrue(profiles.migrate_legacy(info))
        self.assertEqual(profiles.load_app(info["hash"]).overrides, {"network": False, "socket_x11": False})
        self.assertFalse(sandbox.wrapper_path(old_h, old_name).exists())
        self.assertFalse(sandbox.desktop_path(old_h, old_name).exists())
        self.assertTrue(sandbox.is_integrated(info["name"], info["hash"]))
        self.assertIn("--unshare-net", sandbox.wrapper_path(info["hash"], info["name"]).read_text())
        self.assertTrue(paths.profile_path(old_h).with_name(f"{old_h}.json.migrated").exists())
        self.assertFalse(profiles.migrate_legacy(info))                  # a second run does nothing

        # updating the application (another size, another version) keeps the settings
        new = self.make_appimage("a/Obsidian-1.6.0.AppImage", "y" * 99)
        self.assertEqual(profiles.app_effective(self.info_for(new)["hash"]).network, False)

    def test_migration_moves_private_home_and_covers_older_copies(self):
        old_copy = self.make_appimage("a/Tool-1.0.AppImage", "x" * 10)
        self.make_appimage("b/Tool-2.0.AppImage", "y" * 20)
        os.utime(old_copy, (1, 1))
        info = am.list_appimage_infos([str(self.home / "a"), str(self.home / "b")])[0]
        self.assertEqual(info["copies"], [str(old_copy)])
        old_h = am.legacy_hash(str(old_copy))
        paths.profile_path(old_h).parent.mkdir(parents=True, exist_ok=True)
        paths.profile_path(old_h).write_text(json.dumps(Permissions(network=False).to_dict()))
        data = paths.appdata_dir(old_h)
        data.mkdir(parents=True)
        (data / "settings.ini").write_text("keep me")
        self.assertTrue(profiles.migrate_legacy(info))
        self.assertEqual(profiles.load_app(info["hash"]).overrides, {"network": False})
        self.assertEqual((paths.appdata_dir(info["hash"]) / "settings.ini").read_text(), "keep me")
        self.assertFalse(data.exists())

    def test_unsupported_profile_version_is_kept_not_overwritten(self):
        h = "abcd" * 4
        path = paths.profile_path(h)
        path.parent.mkdir(parents=True)
        path.write_text(json.dumps({"version": 3, "overrides": {"network": False}}))
        self.assertEqual(profiles.load_app(h).overrides, {})
        saved = list(path.parent.glob(f"{h}.json.unsupported-*"))
        self.assertEqual(len(saved), 1)
        self.assertIn('"version": 3', saved[0].read_text())

    def test_wrapper_name_survives_case_change(self):
        a = self.info_for(self.make_appimage("a/Obsidian-1.5.3.AppImage"))
        profiles.apply(a)
        b = self.info_for(self.make_appimage("b/obsidian-1.6.0-x86_64.AppImage"))
        self.assertEqual(a["hash"], b["hash"])
        self.assertTrue(sandbox.is_integrated(b["name"], b["hash"]))
        self.assertEqual(sandbox.wrapper_path(b["hash"], b["name"]), sandbox.wrapper_path(a["hash"], a["name"]))
        self.assertEqual(len(sandbox.remove_integration(b["name"], b["hash"])), 2)

    def test_custom_folder_with_nul_is_rejected(self):
        out = Permissions.from_dict({"filesystem_custom": [{"path": "/a\x00b"}, {"path": "/ok"}]})
        self.assertEqual([f["path"] for f in out.filesystem_custom], ["/ok"])

    def test_migration_does_not_overwrite_new_profile(self):
        app = self.make_appimage("a/App-1.0.AppImage")
        info = self.info_for(app)
        profiles.save_app(info["hash"], profiles.Profile({"device_kvm": True}))
        paths.profile_path(info["legacy_hash"]).write_text(json.dumps(Permissions(network=False).to_dict()))
        profiles.migrate_legacy(info)
        self.assertEqual(profiles.load_app(info["hash"]).overrides, {"device_kvm": True})

    def test_ensure_executable(self):
        app = self.make_appimage()
        app.chmod(0o644)
        self.assertTrue(sandbox.ensure_executable(str(app)))
        self.assertTrue(app.stat().st_mode & stat.S_IXUSR)

    def test_remove_integration_keeps_profile(self):
        info = self.info_for(self.make_appimage())
        profiles.save_app(info["hash"], profiles.Profile({"network": False}))
        profiles.apply(info)
        self.assertEqual(len(sandbox.remove_integration(info["name"], info["hash"])), 2)
        self.assertFalse(sandbox.is_integrated(info["name"], info["hash"]))
        self.assertTrue(paths.profile_path(info["hash"]).exists())


# ---------------------------------------------------------------- seccomp

class SeccompBuildTests(unittest.TestCase):
    def test_program_shape(self):
        for arch in ("x86_64", "aarch64"):
            for nested in (True, False):
                prog = seccomp.build_filter(arch, nested)
                self.assertEqual(len(prog) % 8, 0)
                self.assertLessEqual(len(prog) // 8, 4096)
                code, _, _, k = __import__("struct").unpack("<HBBI", prog[:8])
                self.assertEqual((code, k), (0x20, 4))                     # arch is read first
        self.assertGreater(len(seccomp.build_filter("x86_64", False)), len(seccomp.build_filter("x86_64", True)))

    def test_unknown_arch(self):
        with self.assertRaises(ValueError):
            seccomp.build_filter("riscv64")

    def test_wrapper_without_seccomp_on_unsupported_arch(self):
        # on riscv64 and the like there is no filter: the wrapper must still be built and work without --seccomp
        import unittest.mock as mock
        with mock.patch.object(seccomp.platform, "machine", return_value="riscv64"):
            with self.assertLogs(level="WARNING"):
                text = sandbox.render_wrapper("/x/App.AppImage", Permissions(feature_seccomp=True), "abc123def4567890")
        self.assertNotIn("--seccomp", text)

    def test_syscall_tables_agree(self):
        # every blocked function must be in the table of both architectures (except the x86-specific ones)
        x86_only = {"_sysctl", "iopl", "ioperm", "modify_ldt", "uselib"}
        for name in seccomp.ALWAYS_BLOCKED + seccomp.NESTING_BLOCKED:
            self.assertIn(name, seccomp.SYSCALLS["x86_64"], name)
            if name not in x86_only:
                self.assertIn(name, seccomp.SYSCALLS["aarch64"], name)


def _run_bwrap(extra, cmd, **kw):
    base = ["bwrap", "--unshare-pid", "--ro-bind", "/usr", "/usr", "--symlink", "usr/lib", "/lib",
            "--symlink", "usr/lib64", "/lib64", "--symlink", "usr/bin", "/bin", "--proc", "/proc", "--dev", "/dev"]
    return subprocess.run(base + extra + ["--"] + cmd, capture_output=True, text=True, timeout=30, **kw)


def bwrap_usable():
    if not shutil.which("bwrap"):
        return False
    return _run_bwrap([], ["/usr/bin/true"]).returncode == 0


@unittest.skipUnless(bwrap_usable() and sys.platform == "linux" and os.uname().machine in seccomp.AUDIT_ARCH,
                     "bwrap on x86_64 or aarch64 is required")
class SeccompRuntimeTests(FakeHome):
    PROBE = r'''
import ctypes, errno, os
libc = ctypes.CDLL(None, use_errno=True)
def sc(n, *a):
    r = libc.syscall(n, *[ctypes.c_long(x) for x in a]); return r, ctypes.get_errno()
out = {}
r, e = sc(@KEYCTL@, 0, 0, 0, 0, 0); out["keyctl"] = errno.errorcode.get(e, e) if r == -1 else "ok"
r, e = sc(@PERF@, 0, 0, 0, 0, 0); out["perf"] = errno.errorcode.get(e, e) if r == -1 else "ok"
try: os.unshare(0x10000000); out["userns"] = "ok"
except OSError as ex: out["userns"] = errno.errorcode[ex.errno]
r, e = sc(@CLONE@, 0x10000000 | 17, 0, 0, 0, 0)  # clone(CLONE_NEWUSER|SIGCHLD): only if allowed
if r == 0: os._exit(0)
out["clone_ns"] = "ok" if r > 0 else errno.errorcode.get(e, e)
pid = os.fork()
if pid == 0: os._exit(0)
os.waitpid(pid, 0); out["fork"] = "ok"
print(out)
'''

    ARCH = os.uname().machine

    def probe_source(self):
        """We take the system call numbers from the table of the current architecture (they differ between x86_64 and aarch64)."""
        nums = seccomp.SYSCALLS[self.ARCH]
        return (self.PROBE.replace("@KEYCTL@", str(nums["keyctl"]))
                .replace("@PERF@", str(nums["perf_event_open"])).replace("@CLONE@", str(nums["clone"])))

    def run_probe(self, nested):
        f = self.home / "f.bpf"
        f.write_bytes(seccomp.build_filter(self.ARCH, nested))
        probe = self.home / "probe.py"
        probe.write_text(self.probe_source())
        r = subprocess.run(["bash", "-c", f"bwrap --unshare-pid --ro-bind /usr /usr --symlink usr/lib /lib "
                            f"--symlink usr/lib64 /lib64 --symlink usr/bin /bin --proc /proc --dev /dev "
                            f"--ro-bind {probe} /probe.py --seccomp 9 -- {sys.executable} /probe.py 9<{f}"],
                           capture_output=True, text=True, timeout=30)
        self.assertEqual(r.returncode, 0, r.stderr)
        return eval(r.stdout.strip())

    def test_always_blocked_and_nested_allowed(self):
        out = self.run_probe(True)
        self.assertEqual((out["keyctl"], out["perf"]), ("EPERM", "EPERM"))
        self.assertEqual((out["userns"], out["fork"]), ("ok", "ok"))

    def test_strict_blocks_namespaces(self):
        out = self.run_probe(False)
        self.assertEqual((out["keyctl"], out["perf"], out["userns"], out["clone_ns"]), ("EPERM",) * 4)
        self.assertEqual(out["fork"], "ok")


# ------------------------------------------------------------ wrapper template

class WrapperRenderTests(FakeHome):
    def render(self, perms=None, **kw):
        app = self.make_appimage(**kw)
        return app, sandbox.render_wrapper(str(app), perms or Permissions(), "abc123def4567890")

    VARIANTS = (
        Permissions(),
        Permissions(filesystem_home=False, filesystem_pictures=True, network=False, device_kvm=True,
                    device_usb=True, device_camera=True, socket_x11=False, socket_wayland=False,
                    socket_pulse=False, socket_pipewire=True, feature_seccomp=False,
                    env_vars={"A": "it's $weird `x`"},
                    filesystem_custom=[{"path": "~/my dir", "mode": "rw"}, {"path": "/mnt/a b", "mode": "ro"}]),
        Permissions(dbus_session_talk=["org.a.B"], dbus_session_own=["org.c.D.*"], dbus_system_talk=["org.e.F"],
                    portal_settings=True, portal_notifications=True, portal_openuri=True,
                    feature_nested_sandbox=False, feature_strict_etc=True),
        Permissions(dbus_system_talk=["org.e.F"]),
        Permissions(dbus_filemanager=True, portal_filechooser=False),
        Permissions(portal_openuri=True, feature_strict_etc=True, network=False),
    )

    def test_syntax_and_shellcheck(self):
        for i, perms in enumerate(self.VARIANTS):
            _, text = self.render(perms)
            f = self.home / f"w{i}.sh"
            f.write_text(text)
            self.assertEqual(subprocess.run(["bash", "-n", str(f)]).returncode, 0, text)
            if shutil.which("shellcheck"):
                r = subprocess.run(["shellcheck", "-s", "bash", "--severity=warning", str(f)], capture_output=True, text=True)
                self.assertEqual(r.returncode, 0, r.stdout)

    def test_hostile_path_cannot_break_script(self):
        app, text = self.render(rel="we ird/'; touch PWNED; '$(id)\".AppImage")
        f = self.home / "w.sh"
        f.write_text(text)
        self.assertEqual(subprocess.run(["bash", "-n", str(f)]).returncode, 0)
        self.assertEqual(sandbox.read_wrapper_meta(f)["appimage"], str(app))
        self.assertNotIn("PWNED", [p.name for p in self.home.iterdir()])

    def test_newline_in_path_stays_in_one_header_line(self):
        _, text = self.render(rel="a/x\ny.AppImage")
        self.assertEqual(len([l for l in text.splitlines() if l.startswith("# appseal-appimage")]), 1)

    def test_flags_follow_permissions(self):
        _, t = self.render(Permissions(network=False, device_kvm=True))
        self.assertIn("add --unshare-net", t)
        self.assertIn("/dev/kvm", t)
        self.assertNotIn("/dev/bus/usb", t)
        _, t = self.render(Permissions(network=True))
        self.assertNotIn("--unshare-net", t)
        _, t = self.render(Permissions(device_camera=True, socket_pipewire=True))
        self.assertIn("/dev/video*", t)
        self.assertIn("pipewire-0", t)

    def test_seccomp_embedding(self):
        _, t = self.render(Permissions())
        self.assertIn("add --seccomp 9", t)
        self.assertIn("9< <(seccomp_bpf)", t)
        _, t = self.render(Permissions(feature_seccomp=False))
        self.assertNotIn("seccomp", t)

    def test_dbus_off_means_no_bus_and_no_proxy(self):
        _, t = self.render(Permissions(feature_disk_tmp=False, portal_filechooser=False))
        self.assertNotIn("xdg-dbus-proxy", t)
        self.assertIn(f"add --setenv DBUS_SESSION_BUS_ADDRESS {sandbox.NO_SESSION_BUS}", t)
        self.assertTrue(t.rstrip().splitlines()[-1].startswith("exec "))
        _, t = self.render(Permissions(portal_filechooser=False))   # disk instead of RAM: cleanup is needed, so no exec
        self.assertNotIn("xdg-dbus-proxy", t)
        self.assertFalse(t.rstrip().splitlines()[-1].startswith("exec "))

    def test_dbus_policy_in_proxy_args(self):
        _, t = self.render(Permissions(dbus_session_talk=["org.a.B"], dbus_session_own=["org.c.D"],
                                       portal_settings=True, dbus_system_talk=["org.e.F"]))
        for needle in ("--talk=org.a.B", "--own=org.c.D", "--filter",
                       "--call=org.freedesktop.portal.Desktop=org.freedesktop.portal.Settings.*", "--talk=org.e.F",
                       "--die-with-parent"):
            self.assertIn(needle, t)
        self.assertIn("FileChooser", t)                                 # the file chooser is on by default
        self.assertNotIn("--talk=org.freedesktop.portal", t)           # portals only by interface
        self.assertNotIn("exec ", t.rstrip().splitlines()[-1])         # the proxy must be removed after exit

    def test_file_manager_policy(self):
        _, t = self.render(Permissions(dbus_filemanager=True, portal_filechooser=False, feature_disk_tmp=False))
        self.assertIn("--talk=org.freedesktop.FileManager1", t)
        self.assertIn("xdg-dbus-proxy", t)                              # this right alone is enough to start the proxy
        self.assertIn('xdg-dbus-proxy not found (needed for D-Bus access)', t)   # and without the proxy the launch must honestly refuse
        self.assertNotIn("--call=org.freedesktop.portal", t)           # portals were not enabled
        _, t = self.render(Permissions())
        self.assertNotIn("FileManager1", t)                             # closed by default

    def test_strict_etc(self):
        _, t = self.render(Permissions(feature_strict_etc=True))
        self.assertNotIn("add --ro-bind /etc /etc", t)
        self.assertIn("etc_bind", t)
        _, t = self.render(Permissions())
        self.assertIn("add --ro-bind /etc /etc", t)

    def test_home_shared_vs_private(self):
        _, t = self.render(Permissions(filesystem_home=True))
        self.assertIn('add --bind "$HOME" "$HOME"', t)
        self.assertNotIn("APPHOME", t)
        self.assertNotIn('--ro-bind "$APPIMAGE"', t)
        _, t = self.render(Permissions(filesystem_home=False, filesystem_downloads=True, filesystem_pictures=True))
        self.assertIn("APPHOME", t)
        self.assertIn("xdg_dir DOWNLOAD", t)
        self.assertIn("xdg_dir PICTURES", t)
        self.assertNotIn("xdg_dir VIDEOS", t)
        self.assertNotIn("GTK_THEME", t)
        _, t = self.render(Permissions(portal_settings=True, filesystem_home=False))
        self.assertIn("GTK_THEME", t)
        self.assertIn("gtk-application-prefer-dark-theme", t)
        self.assertIn("appseal-managed", t)
        _, t = self.render(Permissions(portal_settings=True, filesystem_home=True))
        self.assertNotIn("gtk-application-prefer-dark-theme", t)    # we do not overlay the real ~/.config/gtk-3.0
        _, t = self.render(Permissions(filesystem_home=False, filesystem_videos=True, filesystem_music=True,
                                       filesystem_documents=True))
        for name in ("VIDEOS", "MUSIC", "DOCUMENTS"):
            self.assertIn(f"xdg_dir {name}", t)
        self.assertIn('--ro-bind "$APPIMAGE" "$APPIMAGE"', t)

    def test_appimage_outside_home_is_bound(self):
        with tempfile.TemporaryDirectory() as other:
            app = pathlib.Path(other) / "Out.AppImage"
            app.write_text("#!/bin/sh\n")
            self.assertIn('--ro-bind "$APPIMAGE" "$APPIMAGE"', sandbox.render_wrapper(str(app), Permissions(), "h"))

    def test_symlinked_appimage_uses_real_target(self):
        real = self.make_appimage("real/Real.AppImage")
        link = self.home / "link.AppImage"
        link.symlink_to(real)
        t = sandbox.render_wrapper(str(link), Permissions(), "h")
        header = [l for l in t.splitlines() if l.startswith("# appseal-appimage")][0]
        self.assertEqual(header.split(": ", 1)[1], str(real))


class DiskTmpRenderTests(FakeHome):
    def test_render_switches_between_disk_and_ram(self):
        app = self.make_appimage()
        on = sandbox.render_wrapper(str(app), Permissions(portal_filechooser=False), "abc123")
        off = sandbox.render_wrapper(str(app), Permissions(feature_disk_tmp=False, portal_filechooser=False), "abc123")
        self.assertIn('add --bind "$tmpd" /var/tmp', on)
        self.assertIn("add --setenv TMPDIR /var/tmp", on)
        self.assertNotIn("TMPDIR", off)
        self.assertIn("add --tmpfs /var/tmp", off)
        self.assertIn("--tmpfs /tmp", on)               # /tmp stays in memory
        self.assertTrue(off.rstrip().splitlines()[-1].startswith("exec "))    # without cleanup: the previous exec
        self.assertNotIn("exec \"${args", on)           # with cleanup: a child process
        for text in (on, off):
            r = subprocess.run(["bash", "-n"], input=text, text=True, capture_output=True)
            self.assertEqual(r.returncode, 0, r.stderr)

    def test_proxy_and_disk_tmp_share_one_cleanup(self):
        app = self.make_appimage()
        text = sandbox.render_wrapper(str(app), Permissions(dbus_session_talk=["org.a.B"]), "abc123")
        self.assertEqual(text.count("cleanup() {"), 1)
        self.assertEqual(text.count("trap cleanup EXIT"), 1)
        self.assertLess(text.index("trap cleanup EXIT"), text.index("mktemp -d"))


class DesktopTests(FakeHome):
    def test_exec_quoting(self):
        q = sandbox._desktop_exec_quote
        self.assertEqual(q("/home/u/.local/bin/appseal-x"), "/home/u/.local/bin/appseal-x")
        self.assertEqual(q("/home/my user/x"), '"/home/my user/x"')
        self.assertEqual(q('/a/$b"c'), '"/a/\\\\$b\\\\"c"')
        self.assertEqual(q("/a/100%"), "/a/100%%")

    def test_valid_desktop_file_with_icon_and_title(self):
        w = self.home / "my dir" / "appseal-x"
        d = sandbox.generate_desktop("Demo\nApp", "/x/Demo.AppImage", w, self.home / "x.desktop",
                                     icon="/some dir/icon.png", app_hash="abc")
        text = d.read_text()
        self.assertIn('Exec="', text)
        self.assertIn("Icon=/some dir/icon.png", text)
        self.assertEqual(text.count("\n[") + text.startswith("["), 1)
        if shutil.which("desktop-file-validate"):
            r = subprocess.run(["desktop-file-validate", str(d)], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


# ------------------------------------------------- real bwrap: the wrapper

@unittest.skipUnless(bwrap_usable(), "bwrap is unavailable")
class RealWrapperTests(FakeHome):
    """We run the generated wrappers for real."""

    def run_wrapper(self, perms, body, args=(), env=None):
        app = self.make_appimage(body=body)
        w = self.home / "wrapper.sh"
        sandbox.generate_wrapper(str(app), perms, w, "abc123")
        base = {k: v for k, v in os.environ.items() if k != "TMPDIR"}      # we do not depend on the host's TMPDIR
        return subprocess.run([str(w), *args], capture_output=True, text=True, timeout=60,
                              env=dict(base, **(env or {})))

    def test_runs_with_shared_home(self):
        r = self.run_wrapper(Permissions(), "#!/bin/sh\necho hello\n")
        self.assertEqual((r.returncode, r.stdout.strip()), (0, "hello"), r.stderr)

    def test_private_home_keeps_its_data_and_hides_real_files(self):
        (self.home / "secret.txt").write_text("s")
        body = '#!/bin/sh\necho data > "$HOME/saved.txt"\n[ -e "$HOME/secret.txt" ] && echo VISIBLE || echo HIDDEN\n'
        r = self.run_wrapper(Permissions(filesystem_home=False, filesystem_downloads=False), body)
        self.assertEqual((r.returncode, r.stdout.strip()), (0, "HIDDEN"), r.stderr)
        self.assertTrue((paths.appdata_dir("abc123") / "saved.txt").exists())
        r = self.run_wrapper(Permissions(filesystem_home=True), body)
        self.assertEqual(r.stdout.strip().splitlines()[-1], "VISIBLE", r.stderr)

    def test_files_passed_as_arguments_are_visible_in_private_home(self):
        docs = self.home / "Documents"
        docs.mkdir()
        (docs / "my file.txt").write_text("hello")
        (docs / "other.txt").write_text("secret")
        body = '#!/bin/sh\ncat "$HOME/Documents/my file.txt"; echo\nls "$HOME/Documents"\n'
        perms = Permissions(filesystem_downloads=False, portal_filechooser=False)
        r = self.run_wrapper(perms, body, args=[f"file://{docs}/my%20file.txt"])
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.split(), ["hello", "my", "file.txt"], r.stdout)      # other.txt is not visible
        r = self.run_wrapper(perms, body, args=[str(docs / "my file.txt"), "/etc/passwd", "relative"])
        self.assertIn("hello", r.stdout)
        self.assertNotIn("secret", r.stdout)

    def test_videos_folder_allows_saving_next_to_source_with_cyrillic_path(self):
        # the compressO scenario: the result is written next to the source in ~/Видео, without the portal
        vid = self.home / "Видео"
        vid.mkdir()
        (vid / "HIV.mp4").write_text("v\n")
        (self.home / ".config").mkdir(exist_ok=True)
        (self.home / ".config" / "user-dirs.dirs").write_text('XDG_VIDEOS_DIR="$HOME/Видео"\n', encoding="utf-8")
        body = ('#!/bin/sh\ncat "$HOME/Видео/HIV.mp4" && echo x > "$HOME/Видео/.out.part" '
                '&& mv "$HOME/Видео/.out.part" "$HOME/Видео/compressO-HIV.mp4" && echo SAVED\n')
        env = {"XDG_CONFIG_HOME": str(self.home / ".config")}
        perms = Permissions(filesystem_home=False, filesystem_videos=True, portal_filechooser=False)
        r = self.run_wrapper(perms, body, env=env)
        self.assertEqual(r.stdout.split(), ["v", "SAVED"], r.stderr)
        self.assertEqual(sorted(p.name for p in vid.iterdir()), ["HIV.mp4", "compressO-HIV.mp4"])
        perms = Permissions(filesystem_home=False, filesystem_videos=False, portal_filechooser=False)
        r = self.run_wrapper(perms, body, env=env)                   # without the permission the folder is not visible
        self.assertNotIn("SAVED", r.stdout)

    def test_dark_scheme_creates_managed_gtk_settings_and_light_removes_it(self):
        fake = self.home / "fakebin"
        fake.mkdir()
        gs = fake / "gsettings"

        def scheme(v):
            q = chr(39)
            gs.write_text('#!/bin/sh\ncase "$3" in color-scheme) echo "' + q + v + q + '";; '
                          'gtk-theme) echo "' + q + 'Adwaita' + q + '";; esac\n')
            gs.chmod(0o755)
        env = {"PATH": f"{fake}:{os.environ['PATH']}"}
        body = '#!/bin/sh\necho "$GTK_THEME"; cat "$HOME/.config/gtk-3.0/settings.ini" 2>/dev/null\n'
        perms = Permissions(filesystem_home=False, portal_settings=True)
        scheme("prefer-dark")
        r = self.run_wrapper(perms, body, env=env)
        self.assertIn("Adwaita:dark", r.stdout, r.stderr)
        self.assertIn("gtk-application-prefer-dark-theme=1", r.stdout)
        ini = paths.appdata_dir("abc123") / ".config/gtk-3.0/settings.ini"
        self.assertTrue(ini.exists())
        scheme("default")
        r = self.run_wrapper(perms, body, env=env)
        self.assertNotIn("prefer-dark", r.stdout)
        self.assertFalse(ini.exists())
        ini.parent.mkdir(parents=True, exist_ok=True)
        ini.write_text("[Settings]\ngtk-font-name=Foo\n")             # we do not touch a foreign file
        scheme("prefer-dark")
        self.run_wrapper(perms, body, env=env)
        self.assertEqual(ini.read_text(), "[Settings]\ngtk-font-name=Foo\n")

    def _disk_env(self):
        cache = self.home / ".cache"
        return cache, {"XDG_CACHE_HOME": str(cache)}

    def test_disk_tmp_is_on_by_default_and_cleaned_after_exit(self):
        cache, env = self._disk_env()
        body = ('#!/bin/sh\necho "$TMPDIR"\necho x > "$TMPDIR/marker"\n'
                'ls "$XDG_CACHE_HOME"/appseal/tmp/*/marker\nexit 7\n')
        r = self.run_wrapper(Permissions(filesystem_home=True, portal_filechooser=False), body, env=env)
        lines = r.stdout.split()
        self.assertEqual(r.returncode, 7, r.stderr)           # the application's exit code is preserved
        self.assertEqual(lines[0], "/var/tmp")
        self.assertTrue(lines[1].startswith(str(cache / "appseal" / "tmp")), r.stdout)
        self.assertEqual(list((cache / "appseal" / "tmp").iterdir()), [])  # empty after exit

    def test_disk_tmp_can_be_turned_off(self):
        cache, env = self._disk_env()
        r = self.run_wrapper(Permissions(feature_disk_tmp=False, portal_filechooser=False),
                             '#!/bin/sh\necho "[${TMPDIR:-}]"\necho x > /var/tmp/m\n', env=env)
        self.assertEqual((r.returncode, r.stdout.strip()), (0, "[]"), r.stderr)
        self.assertFalse((cache / "appseal").exists())

    def test_stale_tmp_dirs_of_dead_launches_are_removed(self):
        cache, env = self._disk_env()
        root = cache / "appseal" / "tmp"
        (root / "4194999").mkdir(parents=True)          # there is no such process
        (root / "4194999" / "junk").write_text("x")
        (root / "not-a-pid").mkdir()
        (root / str(os.getpid())).mkdir()               # the process is alive (it is the test itself)
        r = self.run_wrapper(Permissions(), "#!/bin/sh\ntrue\n", env=env)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(sorted(x.name for x in root.iterdir()), sorted(["not-a-pid", str(os.getpid())]))

    def test_disk_tmp_falls_back_to_ram_when_cache_is_unwritable(self):
        blocker = self.home / "blocker"
        blocker.write_text("a file instead of a directory")
        r = self.run_wrapper(Permissions(), '#!/bin/sh\necho "[${TMPDIR:-}]"\necho x > /var/tmp/m\n',
                             env={"XDG_CACHE_HOME": str(blocker)})
        self.assertEqual((r.returncode, r.stdout.strip()), (0, "[]"), r.stderr)

    def test_display_environment_is_discovered_when_host_did_not_pass_it(self):
        # As with flatpak-spawn --host: neither DISPLAY, nor WAYLAND_DISPLAY, nor XAUTHORITY is in the environment.
        import socket
        run = self.home / "run"
        run.mkdir(mode=0o700, exist_ok=True)
        (run / ".mutter-Xwaylandauth.ABC123").write_text("x")
        srv = socket.socket(socket.AF_UNIX)
        self.addCleanup(srv.close)
        srv.bind(str(run / "wayland-3"))
        body = '#!/bin/sh\necho "[$WAYLAND_DISPLAY][$XAUTHORITY]"\n'
        env = {"XDG_RUNTIME_DIR": str(run)}
        app = self.make_appimage(body=body)
        w = self.home / "wrapper.sh"
        sandbox.generate_wrapper(str(app), Permissions(), w, "abc123")
        r = subprocess.run(["env", "-u", "DISPLAY", "-u", "WAYLAND_DISPLAY", "-u", "XAUTHORITY", str(w)],
                           capture_output=True, text=True, timeout=60, env=dict(os.environ, **env))
        self.assertEqual(r.stdout.strip(), f"[wayland-3][{run}/.mutter-Xwaylandauth.ABC123]", r.stderr)

    def test_newest_xauthority_wins_over_stale_ones(self):
        run = self.home / "run"
        run.mkdir(mode=0o700, exist_ok=True)
        old, new = run / ".mutter-Xwaylandauth.OLD", run / ".mutter-Xwaylandauth.NEW"
        old.write_text("x")
        new.write_text("x")
        os.utime(old, (1000, 1000))
        app = self.make_appimage(body='#!/bin/sh\necho "[$XAUTHORITY]"\n')
        w = self.home / "wrapper.sh"
        sandbox.generate_wrapper(str(app), Permissions(), w, "abc123")
        r = subprocess.run(["env", "-u", "XAUTHORITY", str(w)], capture_output=True, text=True, timeout=60,
                           env=dict(os.environ, XDG_RUNTIME_DIR=str(run)))
        self.assertEqual(r.stdout.strip(), f"[{new}]", r.stderr)
        self.assertIn("found by itself: xauth", r.stderr)

    def test_wrapper_can_run_a_probe_command_instead_of_the_appimage(self):
        app = self.make_appimage(body="#!/bin/sh\necho APPIMAGE-RAN\n")
        w = self.home / "wrapper.sh"
        sandbox.generate_wrapper(str(app), Permissions(), w, "abc123")
        text = sandbox.render_wrapper(str(app), Permissions(), "abc123", command=["echo", "it's probe"])
        w.write_text(text)
        w.chmod(0o755)
        r = subprocess.run([str(w)], capture_output=True, text=True, timeout=60)
        self.assertEqual(r.stdout.strip(), "it's probe", r.stderr)

    def test_diagnose_report_covers_host_and_sandbox_with_and_without_seccomp(self):
        app = self.make_appimage()
        out = diagnose.report(am.get_appimage_info(app))
        for part in ("== Without the sandbox (host) ==", "== In the sandbox, as in a normal launch ==",
                     "== In the sandbox without the seccomp filter =="):
            self.assertIn(part, out)
        self.assertGreaterEqual(out.count("user: uid="), 3)

    def test_diagnose_variants_apply_every_relaxation_to_the_real_wrapper(self):
        info = am.get_appimage_info(self.make_appimage())
        variants = dict(diagnose.build_variants(info, Permissions()))
        for label, old, _new in diagnose.RELAXATIONS:
            self.assertIn(label, variants, f"the pattern «{old}» was not found in the wrapper: the diagnostics are out of date")
        base = variants["normal launch (as from the menu)"]
        self.assertNotEqual(variants["without IPC isolation"], base)
        self.assertNotIn("--unshare-ipc", variants["without IPC isolation"])
        self.assertIn("--bind /tmp /tmp", variants["shared host /tmp"])
        self.assertIn("without the seccomp filter", variants)

    def test_diagnose_has_forced_backend_and_debug_variants(self):
        info = am.get_appimage_info(self.make_appimage())
        variants = dict(diagnose.build_variants(info, Permissions()))
        self.assertIn("add --setenv GDK_BACKEND x11", variants["GDK_BACKEND=x11 (X11 only)"])
        self.assertIn("add --setenv GDK_BACKEND wayland", variants["GDK_BACKEND=wayland (Wayland only)"])
        self.assertIn("add --setenv WAYLAND_DEBUG 1", variants["with verbose output (WAYLAND_DEBUG, G_MESSAGES_DEBUG)"])

    def test_session_bus_value_is_accepted_by_rust_style_address_parsers(self):
        # "disabled:" broke Tauri/zbus ("unsupported transport"): the value must be an ordinary unix address
        self.assertTrue(sandbox.NO_SESSION_BUS.startswith("unix:path=/"))

    def test_diagnose_run_variant_detects_alive_and_failed_apps_and_cleans_up(self):
        alive = self.make_appimage("a/Alive.AppImage", "#!/bin/sh\nsleep 60\n")
        failed = self.make_appimage("a/Failed.AppImage",
                                    '#!/bin/sh\necho "Failed to initialize GTK" >&2\nexit 101\n')
        perms = Permissions()
        text = sandbox.render_wrapper(str(alive), perms, "aaaa")
        self.assertIn("WORKS", diagnose.run_variant(text, timeout=3))
        self.assertNotEqual(subprocess.run(["pgrep", "-f", "APPSEAL_DIAG"], capture_output=True).returncode, 0)
        res = diagnose.run_variant(sandbox.render_wrapper(str(failed), perms, "bbbb"), timeout=10)
        self.assertIn("code 101", res)
        self.assertIn("Failed to initialize GTK", res)

    def test_session_bus_is_disabled_not_autolaunched(self):
        r = self.run_wrapper(Permissions(), '#!/bin/sh\necho "[$DBUS_SESSION_BUS_ADDRESS]"\n')
        self.assertEqual(r.stdout.strip(), f"[{sandbox.NO_SESSION_BUS}]", r.stderr)

    def test_dynamic_linker_symlinks_work(self):
        app = self.home / "AppImages" / "Elf.AppImage"
        app.parent.mkdir(parents=True)
        shutil.copy("/usr/bin/true", app)
        w = self.home / "w.sh"
        sandbox.generate_wrapper(str(app), Permissions(), w, "h")
        self.assertEqual(subprocess.run([str(w)], capture_output=True, text=True, timeout=30).returncode, 0)

    def test_env_extract_and_run_and_args(self):
        body = '#!/bin/sh\necho "$APPIMAGE_EXTRACT_AND_RUN|$MY_VAR"\nprintf "%s|" "$@"\n'
        r = self.run_wrapper(Permissions(env_vars={"MY_VAR": "it's ok"}), body, args=("a b", "c"))
        self.assertEqual(r.stdout.splitlines(), ["1|it's ok", "a b|c|"], r.stderr)

    def test_tmp_is_private(self):
        marker = pathlib.Path("/tmp") / f"appseal-test-{os.getpid()}"
        marker.write_text("x")
        self.addCleanup(lambda: marker.unlink(missing_ok=True))
        r = self.run_wrapper(Permissions(), f"#!/bin/sh\n[ -e {marker} ] && echo SHARED || echo PRIVATE\n")
        self.assertEqual(r.stdout.strip(), "PRIVATE", r.stderr)

    def test_network_off(self):
        r = self.run_wrapper(Permissions(network=False), "#!/bin/sh\ntail -n +3 /proc/net/dev | wc -l\n")
        self.assertEqual((r.returncode, r.stdout.strip()), (0, "1"), r.stderr)       # only lo

    def test_missing_appimage_gives_clear_error(self):
        app = self.make_appimage()
        w = self.home / "w.sh"
        sandbox.generate_wrapper(str(app), Permissions(), w, "h")
        app.unlink()
        r = subprocess.run([str(w)], capture_output=True, text=True, timeout=30)
        self.assertEqual(r.returncode, 127)
        self.assertIn("not found", r.stderr)

    def test_strict_etc_hides_hostname_but_runs(self):
        body = "#!/bin/sh\n[ -e /etc/hostname ] && echo HOSTNAME || echo NOHOSTNAME\n[ -e /etc/passwd ] && echo PASSWD\n[ -e /etc/ld.so.cache ] && echo LDCACHE\n"
        if not pathlib.Path("/etc/hostname").exists():
            self.skipTest("the host has no /etc/hostname")
        r = self.run_wrapper(Permissions(feature_strict_etc=True), body)
        self.assertEqual(r.stdout.split(), ["NOHOSTNAME", "PASSWD", "LDCACHE"], r.stderr)
        r = self.run_wrapper(Permissions(feature_strict_etc=False), body)
        self.assertEqual(r.stdout.split()[0], "HOSTNAME", r.stderr)

    def test_seccomp_is_active_in_wrapper(self):
        if os.uname().machine not in seccomp.AUDIT_ARCH:
            self.skipTest("the seccomp filter is built for x86_64 and aarch64")
        keyctl = seccomp.SYSCALLS[os.uname().machine]["keyctl"]
        body = f'#!{sys.executable}\nimport ctypes\nl = ctypes.CDLL(None, use_errno=True)\nprint(l.syscall({keyctl},0,0,0,0,0), ctypes.get_errno())\n'
        r = self.run_wrapper(Permissions(feature_seccomp=True), body)
        self.assertEqual(r.stdout.split(), ["-1", "1"], r.stderr)            # EPERM
        r = self.run_wrapper(Permissions(feature_seccomp=False), body)
        self.assertNotEqual(r.stdout.split()[1:], ["1"], r.stderr)           # without the filter: not EPERM

    def test_no_dbus_variables_without_policy(self):
        r = self.run_wrapper(Permissions(), '#!/bin/sh\necho "[${DBUS_SESSION_BUS_ADDRESS:-}]"\n',
                             env={"DBUS_SESSION_BUS_ADDRESS": "unix:path=/nonexistent"})
        self.assertEqual(r.stdout.strip(), f"[{sandbox.NO_SESSION_BUS}]", r.stderr)    # and not empty: otherwise autolaunch


# ----------------------------------------------- real D-Bus proxy

BUS_CONFIG = """<!DOCTYPE busconfig PUBLIC "-//freedesktop//DTD D-Bus Bus Configuration 1.0//EN"
 "http://www.freedesktop.org/standards/dbus/1.0/busconfig.dtd">
<busconfig>
  <type>session</type>
  <listen>{addr}</listen>
  <auth>EXTERNAL</auth>
  <policy context="default">
    <allow send_destination="*" eavesdrop="true"/>
    <allow eavesdrop="true"/>
    <allow own="*"/>
  </policy>
</busconfig>
"""


SERVICE = r'''
import gi, sys
gi.require_version("Gio", "2.0")
from gi.repository import Gio, GLib
XML = """<node>
 <interface name="org.test.Iface"><method name="Ping"><arg type="s" direction="out"/></method></interface>
 <interface name="org.freedesktop.portal.Settings"><method name="Ping"><arg type="s" direction="out"/></method></interface>
 <interface name="org.freedesktop.portal.FileChooser"><method name="Ping"><arg type="s" direction="out"/></method></interface>
 <interface name="org.freedesktop.FileManager1"><method name="ShowItems"><arg type="as" direction="in"/><arg type="s" direction="in"/><arg type="s" direction="out"/></method></interface>
</node>"""
info = Gio.DBusNodeInfo.new_for_xml(XML)
def handler(conn, sender, path, iface, method, params, inv):
    inv.return_value(GLib.Variant("(s)", (iface + ":ok",)))
def on_bus(conn, name):
    for i in info.interfaces:
        conn.register_object("/org/test", i, handler, None, None)
        conn.register_object("/org/freedesktop/portal/desktop", i, handler, None, None)
        conn.register_object("/org/freedesktop/FileManager1", i, handler, None, None)
def on_name(conn, name): print("owned", name, flush=True)
Gio.bus_own_name(Gio.BusType.SESSION, "org.test.Service", Gio.BusNameOwnerFlags.NONE, on_bus, on_name, None)
Gio.bus_own_name(Gio.BusType.SESSION, "org.freedesktop.portal.Desktop", Gio.BusNameOwnerFlags.NONE, None, on_name, None)
Gio.bus_own_name(Gio.BusType.SESSION, "org.freedesktop.FileManager1", Gio.BusNameOwnerFlags.NONE, None, on_name, None)
GLib.MainLoop().run()
'''


def _tools_for_dbus():
    gi_py = next((p for p in ("/usr/bin/python3.12", "/usr/bin/python3") if os.path.exists(p) and subprocess.run(
        [p, "-c", "import gi"], capture_output=True).returncode == 0), None)
    ok = all(shutil.which(t) for t in ("dbus-daemon", "xdg-dbus-proxy", "gdbus"))
    return gi_py if ok and bwrap_usable() else None


@unittest.skipUnless(_tools_for_dbus(), "bwrap, dbus-daemon, xdg-dbus-proxy, gdbus and python with gi are required")
class DbusProxyTests(FakeHome):
    def setUp(self):
        super().setUp()
        self.bus_sock = self.home / "bus.sock"
        # Our own minimal config: without servicedir, so the bus does not start real services
        # (gvfs, nautilus, xdg-desktop-portal) and they do not mount FUSE into our temporary directory.
        conf = self.home / "bus.conf"
        conf.write_text(BUS_CONFIG.format(addr=self.addr_str(self.bus_sock)))
        self.daemon = subprocess.Popen(["dbus-daemon", "--nofork", f"--config-file={conf}"],
                                       stderr=subprocess.DEVNULL)
        self.addCleanup(self._kill, self.daemon)
        for _ in range(50):
            if self.bus_sock.exists():
                break
            time.sleep(0.1)
        self.addr = f"unix:path={self.bus_sock}"
        svc = self.home / "service.py"
        svc.write_text(SERVICE)
        self.service = subprocess.Popen([_tools_for_dbus(), str(svc)], stdout=subprocess.PIPE, text=True,
                                        env=dict(os.environ, DBUS_SESSION_BUS_ADDRESS=self.addr))
        self.addCleanup(self._kill, self.service)
        owned = {self.service.stdout.readline() for _ in range(3)}
        self.assertEqual(len(owned), 3, owned)

    @staticmethod
    def addr_str(sock):
        return f"unix:path={sock}"

    @staticmethod
    def _kill(proc):
        proc.terminate()
        try:
            proc.wait(5)
        except subprocess.TimeoutExpired:
            proc.kill()
        if proc.stdout:
            proc.stdout.close()

    def call(self, perms, dest, path, method, args=""):
        body = f'#!/bin/sh\ngdbus call --session --dest {dest} --object-path {path} --method {method} {args} 2>&1\n'
        app = self.make_appimage(body=body)
        w = self.home / "w.sh"
        sandbox.generate_wrapper(str(app), perms, w, "h")
        return subprocess.run([str(w)], capture_output=True, text=True, timeout=60,
                              env=dict(os.environ, DBUS_SESSION_BUS_ADDRESS=self.addr))

    def proxies_alive(self):
        out = subprocess.run(["pgrep", "-af", "xdg-dbus-proxy"], capture_output=True, text=True).stdout
        return [l for l in out.splitlines() if str(self.run_dir) in l]

    def test_named_service_reachable_only_when_allowed(self):
        r = self.call(Permissions(dbus_session_talk=["org.test.Service"]), "org.test.Service", "/org/test", "org.test.Iface.Ping")
        self.assertIn("org.test.Iface:ok", r.stdout, r.stdout + r.stderr)
        r = self.call(Permissions(dbus_session_talk=["org.other.Name"]), "org.test.Service", "/org/test", "org.test.Iface.Ping")
        self.assertNotIn(":ok", r.stdout)
        r = self.call(Permissions(), "org.test.Service", "/org/test", "org.test.Iface.Ping")
        self.assertNotIn(":ok", r.stdout)                              # without a policy there is simply no bus

    def test_portal_interfaces_are_filtered_individually(self):
        perms = Permissions(portal_settings=True, portal_filechooser=False)
        p = "/org/freedesktop/portal/desktop"
        r = self.call(perms, "org.freedesktop.portal.Desktop", p, "org.freedesktop.portal.Settings.Ping")
        self.assertIn("Settings:ok", r.stdout, r.stdout + r.stderr)
        r = self.call(perms, "org.freedesktop.portal.Desktop", p, "org.freedesktop.portal.FileChooser.Ping")
        self.assertNotIn(":ok", r.stdout, r.stdout)
        r = self.call(Permissions(), "org.freedesktop.portal.Desktop", p, "org.freedesktop.portal.Settings.Ping")
        self.assertNotIn(":ok", r.stdout)

    def test_file_manager_show_items_only_when_allowed(self):
        # "Show in folder" (Tauri, Electron and others) calls FileManager1.ShowItems on the session bus
        show = ("/org/freedesktop/FileManager1", "org.freedesktop.FileManager1.ShowItems", "\"['file:///tmp/x.mp4']\" \"\"")
        r = self.call(Permissions(dbus_filemanager=True), "org.freedesktop.FileManager1", show[0], show[1], show[2])
        self.assertIn("org.freedesktop.FileManager1:ok", r.stdout, r.stdout + r.stderr)
        for perms in (Permissions(), Permissions(portal_openuri=True, portal_settings=True),
                      Permissions(dbus_session_talk=["org.other.Name"])):
            r = self.call(perms, "org.freedesktop.FileManager1", show[0], show[1], show[2])
            self.assertNotIn(":ok", r.stdout, r.stdout)
        # the permission applies only to the file manager: other names stay closed
        r = self.call(Permissions(dbus_filemanager=True), "org.test.Service", "/org/test", "org.test.Iface.Ping")
        self.assertNotIn(":ok", r.stdout, r.stdout)

    APP_ID = "io.github.tamikhui.Appseal.Apph"       # the hash "h" in the test wrappers

    def _fake_document_portal(self):
        d = self.run_dir / "doc" / "by-app" / self.APP_ID
        d.mkdir(parents=True)
        (d / "hello").write_text("x")

    def _proxy_pids(self):
        out = []
        for line in subprocess.run(["pgrep", "-f", "xdg-dbus-proxy"], capture_output=True, text=True).stdout.split():
            try:
                argv = pathlib.Path(f"/proc/{line}/cmdline").read_bytes().split(b"\0")
            except OSError:
                continue
            if argv[0].endswith(b"xdg-dbus-proxy") and str(self.run_dir).encode() in b" ".join(argv):
                out.append(int(line))
        return out

    def test_file_chooser_portal_identifies_app_like_flatpak(self):
        """The portal reads /proc/<proxy pid>/root/.flatpak-info and $XDG_RUNTIME_DIR/.flatpak/<instance>/bwrapinfo.json."""
        self._fake_document_portal()
        app = self.make_appimage(body='#!/bin/sh\necho "[$GTK_USE_PORTAL]"\nls "$XDG_RUNTIME_DIR/doc"\nsleep 60\n')
        w = self.home / "w.sh"
        sandbox.generate_wrapper(str(app), Permissions(), w, "h")
        proc = subprocess.Popen([str(w)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                                env=dict(os.environ, DBUS_SESSION_BUS_ADDRESS=self.addr))
        self.addCleanup(self._kill, proc)
        self.assertEqual(proc.stdout.readline().strip(), "[1]")
        self.assertEqual(proc.stdout.readline().strip(), "hello")        # by-app/<id> is mounted as doc
        infos = []
        for _ in range(50):
            infos = list((self.run_dir / ".flatpak").glob("*/bwrapinfo.json"))
            if infos and infos[0].read_text().strip():
                break
            time.sleep(0.1)
        self.assertEqual(len(infos), 1)
        import json
        child = json.loads(infos[0].read_text())["child-pid"]
        self.assertTrue(os.path.exists(f"/proc/{child}"))
        pids = self._proxy_pids()
        self.assertEqual(len(pids), 1, pids)
        info = pathlib.Path(f"/proc/{pids[0]}/root/.flatpak-info").read_text()
        self.assertIn(f"name={self.APP_ID}\n", info)
        self.assertIn(f"instance-id={infos[0].parent.name}\n", info)
        proc.terminate()
        proc.wait(10)
        for _ in range(30):
            if not self._proxy_pids():
                break
            time.sleep(0.2)
        self.assertEqual(self._proxy_pids(), [])
        self.assertEqual(list((self.run_dir / ".flatpak").iterdir()), [])
        self.assertEqual([x.name for x in self.run_dir.glob("appseal-proxy.*")], [])

    def test_proxy_in_identity_sandbox_still_filters(self):
        self._fake_document_portal()
        r = self.call(Permissions(dbus_session_talk=["org.test.Service"]), "org.test.Service", "/org/test", "org.test.Iface.Ping")
        self.assertIn("org.test.Iface:ok", r.stdout, r.stdout + r.stderr)
        r = self.call(Permissions(dbus_session_talk=["org.other.Name"]), "org.test.Service", "/org/test", "org.test.Iface.Ping")
        self.assertNotIn(":ok", r.stdout)

    def test_without_document_portal_file_chooser_is_skipped_quietly(self):
        # No $XDG_RUNTIME_DIR/doc: the application starts, no proxy is needed, and there is no bus inside.
        app = self.make_appimage(body='#!/bin/sh\necho "[${GTK_USE_PORTAL:-}][$DBUS_SESSION_BUS_ADDRESS]"\n')
        w = self.home / "w.sh"
        sandbox.generate_wrapper(str(app), Permissions(), w, "h")
        r = subprocess.run([str(w)], capture_output=True, text=True, timeout=60,
                           env=dict(os.environ, DBUS_SESSION_BUS_ADDRESS=self.addr))
        self.assertEqual((r.returncode, r.stdout.strip()), (0, f"[][{sandbox.NO_SESSION_BUS}]"), r.stderr)

    def test_proxy_is_cleaned_up_after_exit(self):
        r = self.call(Permissions(dbus_session_talk=["org.test.Service"]), "org.test.Service", "/org/test", "org.test.Iface.Ping")
        self.assertEqual(r.returncode, 0, r.stderr)
        for _ in range(30):
            if not self.proxies_alive():
                break
            time.sleep(0.2)
        self.assertEqual(self.proxies_alive(), [])
        self.assertEqual([p.name for p in self.run_dir.glob("appseal-proxy.*")], [])

    def test_exit_code_is_preserved_in_proxy_mode(self):
        app = self.make_appimage(body="#!/bin/sh\nexit 7\n")
        w = self.home / "w.sh"
        sandbox.generate_wrapper(str(app), Permissions(dbus_session_talk=["org.test.Service"]), w, "h")
        r = subprocess.run([str(w)], capture_output=True, text=True, timeout=60,
                           env=dict(os.environ, DBUS_SESSION_BUS_ADDRESS=self.addr))
        self.assertEqual(r.returncode, 7, r.stderr)


# ------------------------------------------------------------- metadata

class MetaParseTests(FakeHome):
    def test_parse_desktop_and_locale(self):
        text = "[Desktop Entry]\nName=Fake\nName[ru]=Подделка\nComment=c\nIcon=fakeicon\n"
        old = {k: os.environ.get(k) for k in ("LC_ALL", "LANG")}
        try:
            os.environ["LC_ALL"] = "ru_RU.UTF-8"
            self.assertEqual(appimage_meta.parse_desktop(text)["name"], "Подделка")
            os.environ["LC_ALL"] = "C"
            self.assertEqual(appimage_meta.parse_desktop(text), {"name": "Fake", "comment": "c", "icon": "fakeicon"})
        finally:
            for k, v in old.items():
                os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)
        self.assertEqual(appimage_meta.parse_desktop("garbage"), {})

    def test_safe_file_rejects_symlink_out_of_root(self):
        root = self.home / "root"
        root.mkdir()
        (self.home / "outside.png").write_bytes(PNG)
        (root / "link.png").symlink_to(self.home / "outside.png")
        (root / "ok.png").write_bytes(PNG)
        self.assertIsNone(appimage_meta._safe_file(root, root / "link.png", 1000))
        self.assertIsNotNone(appimage_meta._safe_file(root, root / "ok.png", 1000))
        self.assertIsNone(appimage_meta._safe_file(root, root / "ok.png", 10))     # too big

    def test_icon_kind_checks_content_not_name(self):
        f = self.home / "x.png"
        f.write_text("not an image")
        self.assertIsNone(appimage_meta._icon_kind(f))
        f.write_bytes(PNG)
        self.assertEqual(appimage_meta._icon_kind(f), "png")
        f.write_text('  <?xml version="1.0"?><svg/>')
        self.assertEqual(appimage_meta._icon_kind(f), "svg")


FAKE_EXTRACTING_APPIMAGE = """#!/bin/sh
# a fake AppImage: it only supports --appimage-extract <pattern>
if [ "$1" = "--appimage-extract" ]; then
  mkdir -p squashfs-root
  case "$2" in
    "*.desktop") printf '[Desktop Entry]\\nName=Fake App\\nComment=Just a test\\nIcon=fakeicon\\n' > squashfs-root/fake.desktop ;;
    ".DirIcon") ln -sf /etc/passwd squashfs-root/.DirIcon ;;
    "fakeicon.png") printf '%s' '@PNG@' | base64 -d > squashfs-root/fakeicon.png ;;
  esac
  exit 0
fi
echo "application started" >&2
exit 3
""".replace("@PNG@", base64.b64encode(PNG).decode())


class PackagingTests(unittest.TestCase):
    def test_every_source_module_is_installed_by_meson(self):
        src = pathlib.Path(__file__).resolve().parent.parent / "src"
        meson = (src / "meson.build").read_text()
        missing = [f.name for f in sorted(src.glob("*.py"))
                   if f.name != "appseal.py" and f"'{f.name}'" not in meson]
        self.assertEqual(missing, [], "these modules will not be installed (ModuleNotFoundError for the user)")


class MenuEntriesTests(FakeHome):
    def entry(self, name, exec_line, extra=""):
        d = paths.desktop_dir()
        d.mkdir(parents=True, exist_ok=True)
        f = d / name
        f.write_text(f"[Desktop Entry]\nType=Application\nName=Tool\n{exec_line}\n{extra}")
        return f

    def setUp(self):
        super().setUp()
        self.app = self.make_appimage("a/Tool-1.0.AppImage")
        self.info = self.info_for(self.app)

    def test_exec_targets_handles_quotes_args_and_ignores_actions(self):
        t = menu_entries.exec_targets(
            '[Desktop Entry]\nExec=env FOO=1 "/x y/App.AppImage" --flag %U\n'
            '[Desktop Action a]\nExec=/other/Evil.AppImage\n')
        self.assertEqual(t, [os.path.realpath("/x y/App.AppImage")])

    def test_hides_matching_entry_and_restores_exact_original(self):
        f = self.entry("tool.desktop", f'Exec="{self.app}" %U', "Icon=x\n")
        other = self.entry("other.desktop", "Exec=/usr/bin/other")
        before = f.read_text()
        self.assertEqual(menu_entries.hide_foreign([self.info]), [f])
        self.assertIn("NoDisplay=true", f.read_text())
        self.assertIn("Icon=x", f.read_text())
        self.assertNotIn("NoDisplay", other.read_text())
        self.assertEqual(menu_entries.hide_foreign([self.info]), [])          # again: no changes
        self.assertEqual(menu_entries.restore(self.info["hash"]), [f])
        self.assertEqual(f.read_text(), before)
        self.assertFalse(paths.hidden_entries_dir(self.info["hash"]).exists())

    def test_matches_copies_and_symlinks_and_replaces_existing_nodisplay_false(self):
        copy = self.make_appimage("b/Tool-0.9.AppImage")
        link = self.home / "link.AppImage"
        link.symlink_to(copy)
        info = dict(self.info, copies=[str(copy)])
        f = self.entry("t.desktop", f"Exec={link}", "NoDisplay=false\n")
        self.assertEqual(menu_entries.hide_foreign([info]), [f])
        self.assertEqual(f.read_text().count("NoDisplay"), 1)
        self.assertIn("NoDisplay=true", f.read_text())

    def test_entry_regenerated_by_other_tool_is_hidden_again_and_not_clobbered_on_restore(self):
        f = self.entry("tool.desktop", f"Exec={self.app}")
        menu_entries.hide_foreign([self.info])
        f.write_text(f"[Desktop Entry]\nType=Application\nName=New\nExec={self.app}\n")   # the manager recreated it
        self.assertEqual(menu_entries.hide_foreign([self.info]), [f])
        self.assertIn("Name=New", f.read_text())
        f.write_text(f.read_text() + "X-Edited=1\n")                              # the user edited it after us
        self.assertEqual(menu_entries.restore(self.info["hash"]), [])
        self.assertIn("X-Edited=1", f.read_text())

    def test_own_entries_and_user_hidden_entries_are_left_alone(self):
        own = self.entry("appseal-tool-123456.desktop", f"Exec={self.app}")
        mine = self.entry("hidden.desktop", f"Exec={self.app}", "NoDisplay=true\n")
        self.assertEqual(menu_entries.hide_foreign([self.info]), [])
        self.assertNotIn("NoDisplay", own.read_text())
        self.assertFalse(paths.hidden_entries_dir(self.info["hash"]).exists())
        self.assertIn("NoDisplay=true", mine.read_text())


class SearchDirsTests(FakeHome):
    def test_extra_search_dirs_come_from_settings_and_bad_values_are_dropped(self):
        self.make_appimage("Games/Doom-1.0.AppImage")
        settings.set_search_dirs([str(self.home / "Games"), "relative", "~/", "bad\nnew"])
        self.assertEqual(settings.search_dirs(), [str(self.home / "Games"), "~/"])
        names = [p.name for p in am.find_appimages()]
        self.assertIn("Doom-1.0.AppImage", names)
        self.assertNotIn("Doom-1.0.AppImage", [p.name for p in am.find_appimages(extra_dirs=[])])   # an explicit list wins



class UnreachableDirsTests(FakeHome):
    def test_only_folders_that_cannot_be_read_are_reported(self):
        (self.home / "Games").mkdir()
        gone = str(self.home / "Gone")
        self.assertEqual(am.unreachable_search_dirs([str(self.home / "Games"), gone, "~/Missing", "~/"]),
                         [gone, "~/Missing"])
        self.assertEqual(am.unreachable_search_dirs([]), [])


class AutoProtectTests(FakeHome):
    def test_defaults_and_persistence(self):
        self.assertEqual(settings.load(), {"auto_protect": True, "opted_out": [], "search_dirs": [], "language": ""})
        settings.set_auto_protect(False)
        settings.set_opted_out("abc", True)
        settings.set_opted_out("abc", True)
        self.assertEqual(settings.load(), {"auto_protect": False, "opted_out": ["abc"], "search_dirs": [], "language": ""})
        settings.set_opted_out("abc", False)
        self.assertFalse(settings.is_opted_out("abc"))

    def test_broken_settings_file_falls_back_to_defaults(self):
        paths.settings_path().parent.mkdir(parents=True)
        paths.settings_path().write_text('{"auto_protect": "yes", "opted_out": [1, "ok"]}')
        self.assertEqual(settings.load(), {"auto_protect": True, "opted_out": ["ok"], "search_dirs": [], "language": ""})
        paths.settings_path().write_text("not json")
        self.assertTrue(settings.auto_protect())

    def test_sync_protects_executables_only_respects_opt_out_and_switch(self):
        good = self.info_for(self.make_appimage("a/Good-1.0.AppImage"))
        refused = self.info_for(self.make_appimage("a/Refused-1.0.AppImage"))
        noexec_path = self.make_appimage("a/Plain-1.0.AppImage")
        noexec_path.chmod(0o644)
        noexec = self.info_for(noexec_path)
        settings.set_opted_out(refused["hash"], True)
        res = profiles.sync([good, refused, noexec])
        self.assertEqual(res["protected"], ["Good"])
        self.assertEqual(res["skipped"], [noexec["path"]])
        self.assertTrue(sandbox.is_integrated(good["name"], good["hash"]))
        self.assertFalse(sandbox.is_integrated(refused["name"], refused["hash"]))
        self.assertFalse(sandbox.is_integrated(noexec["name"], noexec["hash"]))
        self.assertEqual(profiles.sync([good])["protected"], [])               # again: no changes

        settings.set_auto_protect(False)
        late = self.info_for(self.make_appimage("a/Late-1.0.AppImage"))
        self.assertEqual(profiles.sync([late])["protected"], [])

    def test_sync_hides_foreign_entry_then_unprotect_restores_it(self):
        app = self.make_appimage("a/Tool-1.0.AppImage")
        info = self.info_for(app)
        d = paths.desktop_dir()
        d.mkdir(parents=True)
        f = d / "tool-mgr.desktop"
        f.write_text(f"[Desktop Entry]\nName=Tool\nExec={app}\n")
        before = f.read_text()
        res = profiles.sync([info])
        self.assertEqual(res["hidden"], ["tool-mgr.desktop"])
        self.assertIn("NoDisplay=true", f.read_text())
        profiles.unprotect(info)
        self.assertEqual(f.read_text(), before)
        self.assertFalse(sandbox.is_integrated(info["name"], info["hash"]))


@unittest.skipUnless(bwrap_usable(), "bwrap is unavailable")
class MetaExtractTests(FakeHome):
    def test_extract_reads_name_and_icon_and_ignores_hostile_symlink(self):
        app = self.make_appimage("a/Fake-1.0.AppImage", FAKE_EXTRACTING_APPIMAGE)
        info = self.info_for(app)
        self.assertIsNone(appimage_meta.cached(info["hash"], app))
        meta = appimage_meta.extract(str(app), info["hash"])
        self.assertEqual((meta["name"], meta["comment"], meta["icon"]), ("Fake App", "Just a test", "icon.png"))
        icon = appimage_meta.icon_file(info["hash"], meta)
        self.assertEqual(icon.read_bytes(), PNG)                       # not /etc/passwd through .DirIcon
        self.assertEqual(appimage_meta.cached(info["hash"], app), meta)
        self.assertFalse((paths.meta_dir(info["hash"]) / "raw").exists())
        # the file has changed -> the cache is stale
        app.write_text(FAKE_EXTRACTING_APPIMAGE + "\n# change\n")
        self.assertIsNone(appimage_meta.cached(info["hash"], app))

    def test_extract_failure_is_harmless_and_cached(self):
        app = self.make_appimage("a/Broken.AppImage", "#!/bin/sh\nexit 1\n")
        info = self.info_for(app)
        meta = appimage_meta.extract(str(app), info["hash"])
        self.assertEqual((meta["name"], meta["icon"]), (None, None))
        self.assertEqual(appimage_meta.cached(info["hash"], app), meta)

    def test_symlinked_squashfs_root_is_rejected(self):
        root = self.home / "outside"
        root.mkdir()
        (root / "evil.desktop").write_text("[Desktop Entry]\nName=Leaked\n")
        raw = self.home / "raw"
        raw.mkdir()
        (raw / "squashfs-root").symlink_to(root)
        self.assertIsNone(appimage_meta._safe_file(raw / "squashfs-root", raw / "squashfs-root/evil.desktop", 4096))

    def test_symlink_loop_is_not_fatal(self):
        root = self.home / "root"
        root.mkdir()
        (root / "a").symlink_to(root / "b")
        (root / "b").symlink_to(root / "a")
        self.assertIsNone(appimage_meta._safe_file(root, root / "a", 4096))

    def test_extracted_app_is_not_given_home_or_network(self):
        # During "extraction" the fake AppImage tries to read HOME and reach the network.
        body = FAKE_EXTRACTING_APPIMAGE.replace(
            'mkdir -p squashfs-root',
            'mkdir -p squashfs-root; [ -e "$HOME/../secret.txt" ] && echo LEAK > /out/leak.txt; '
            'ls /sys/class/net 2>/dev/null | grep -qv "^lo$" && echo NET > /out/net.txt')
        (self.home / "secret.txt").write_text("s")
        app = self.make_appimage("a/Spy.AppImage", body)
        info = self.info_for(app)
        appimage_meta.extract(str(app), info["hash"])
        out = paths.meta_dir(info["hash"])
        self.assertFalse(list(out.rglob("leak.txt")) + list(out.rglob("net.txt")))

    def test_profiles_apply_uses_cached_name_and_icon(self):
        app = self.make_appimage("a/Fake-1.0.AppImage", FAKE_EXTRACTING_APPIMAGE)
        info = self.info_for(app)
        appimage_meta.extract(str(app), info["hash"])
        w, d = profiles.apply(info)
        text = d.read_text()
        self.assertIn("Name=Fake App (Appseal)", text)
        self.assertIn(f"Icon={paths.meta_dir(info['hash'])}/icon.png", text)
        self.assertEqual(w.name, f"appseal-Fake-{info['hash'][:6]}")      # the file name stays stable


# ------------------------------------------------------------ CLI and MIME

@unittest.skipUnless(bwrap_usable(), "bwrap is unavailable")
class CliTests(FakeHome):
    def run_cli(self, *args):
        # We pin the language: otherwise the messages depend on the locale of the machine running the tests (in CI they are English).
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", LANGUAGE="", LC_ALL="C.UTF-8", LANG="C.UTF-8")
        env.pop("APPSEAL_LOCALEDIR", None)
        return subprocess.run([sys.executable, "-I", str(SRC / "appseal.py"), *args],
                              capture_output=True, text=True, timeout=60, env=env)

    def test_run_uses_profile_and_forwards_args(self):
        app = self.make_appimage("a/Cli-3.0.AppImage", '#!/bin/sh\necho "net:$(tail -n +3 /proc/net/dev | wc -l) args:$*"\n')
        info = self.info_for(app)
        profiles.save_app(info["hash"], profiles.Profile({"network": False}))
        r = self.run_cli("--run", str(app), "x", "y")
        self.assertEqual((r.returncode, r.stdout.strip()), (0, "net:1 args:x y"), r.stderr)

    def test_run_applies_global_defaults_to_unknown_app(self):
        app = self.make_appimage("a/Fresh.AppImage", '#!/bin/sh\necho "net:$(tail -n +3 /proc/net/dev | wc -l)"\n')
        profiles.save_global(profiles.Profile({"network": False}))
        self.assertEqual(self.run_cli("--run", str(app)).stdout.strip(), "net:1")

    def test_run_errors(self):
        self.assertEqual(self.run_cli("--run").returncode, 2)
        r = self.run_cli("--run", str(self.home / "nope.AppImage"))
        self.assertEqual(r.returncode, 2)
        self.assertIn("not found", r.stderr)

    def test_run_makes_file_executable(self):
        app = self.make_appimage("a/Noexec.AppImage", "#!/bin/sh\necho ok\n")
        app.chmod(0o644)
        r = self.run_cli("--run", str(app))
        self.assertEqual((r.returncode, r.stdout.strip()), (0, "ok"), r.stderr)


class MimeTests(FakeHome):
    def test_set_default_calls_xdg_mime_for_all_types(self):
        shim_dir = self.home / "shim"
        shim_dir.mkdir()
        log = self.home / "calls.txt"
        shim = shim_dir / "xdg-mime"
        shim.write_text(f'#!/bin/sh\necho "$@" >> {log}\n[ "$1" = query ] && echo {mimeassoc.HANDLER_DESKTOP}\nexit 0\n')
        shim.chmod(0o755)
        old = os.environ["PATH"]
        os.environ["PATH"] = f"{shim_dir}:{old}"
        try:
            self.assertTrue(mimeassoc.set_default())
            self.assertTrue(mimeassoc.is_default())
        finally:
            os.environ["PATH"] = old
        calls = log.read_text().splitlines()
        for mime in mimeassoc.MIME_TYPES:
            self.assertIn(f"default {mimeassoc.HANDLER_DESKTOP} {mime}", calls)


if __name__ == "__main__":
    unittest.main()
