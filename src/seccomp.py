"""Building a seccomp filter (classic BPF) for `bwrap --seccomp FD`.

The "blacklist" approach: everything is allowed except dangerous system calls, as in the
Flatpak filter. No libseccomp: the program is assembled by hand, and the call numbers
are checked against the kernel tables (ausyscall) for x86_64 and aarch64.

Always blocked: the kernel keyring (shared with the host), loading modules and
kernels, perf, bpf, NUMA policies, open_by_handle_at and other privileged calls.
If nested sandboxes are turned off, also unshare/setns/mount/chroot/pivot_root and
clone with namespace flags (Chromium/Electron build such a sandbox themselves).
A foreign architecture (32-bit int 0x80, x32) is rejected: otherwise the blacklist could be bypassed.
"""
import platform
import struct

EPERM, ENOSYS = 1, 38

SECCOMP_RET_ALLOW = 0x7FFF0000
SECCOMP_RET_ERRNO = 0x00050000

AUDIT_ARCH = {"x86_64": 0xC000003E, "aarch64": 0xC00000B7}

# name -> number
SYSCALLS = {
    "x86_64": dict(
        _sysctl=156, acct=163, add_key=248, bpf=321, chroot=161, clone=56, clone3=435,
        delete_module=176, finit_module=313, fsconfig=431, fsmount=432, fsopen=430, fspick=433,
        get_mempolicy=239, init_module=175, ioperm=173, iopl=172, kexec_file_load=320,
        kexec_load=246, keyctl=250, lookup_dcookie=212, mbind=237, migrate_pages=256,
        modify_ldt=154, mount=165, mount_setattr=442, move_mount=429, move_pages=279,
        nfsservctl=180, open_by_handle_at=304, open_tree=428, perf_event_open=298,
        pivot_root=155, quotactl=179, reboot=169, request_key=249, set_mempolicy=238,
        setns=308, swapoff=168, swapon=167, syslog=103, umount2=166, unshare=272, uselib=134,
    ),
    "aarch64": dict(
        acct=89, add_key=217, bpf=280, chroot=51, clone=220, clone3=435, delete_module=106,
        finit_module=273, fsconfig=431, fsmount=432, fsopen=430, fspick=433, get_mempolicy=236,
        init_module=105, kexec_file_load=294, kexec_load=104, keyctl=219, lookup_dcookie=18,
        mbind=235, migrate_pages=238, mount=40, mount_setattr=442, move_mount=429, move_pages=239,
        nfsservctl=42, open_by_handle_at=265, open_tree=428, perf_event_open=241, pivot_root=41,
        quotactl=60, reboot=142, request_key=218, set_mempolicy=237, setns=268, swapoff=225,
        swapon=224, syslog=116, umount2=39, unshare=97,
    ),
}

ALWAYS_BLOCKED = (
    "_sysctl", "acct", "add_key", "bpf", "delete_module", "finit_module", "get_mempolicy",
    "init_module", "ioperm", "iopl", "kexec_file_load", "kexec_load", "keyctl", "lookup_dcookie",
    "mbind", "migrate_pages", "modify_ldt", "move_pages", "nfsservctl", "open_by_handle_at",
    "perf_event_open", "quotactl", "reboot", "request_key", "set_mempolicy", "swapoff",
    "swapon", "syslog", "uselib",
)
NESTING_BLOCKED = (
    "chroot", "fsconfig", "fsmount", "fsopen", "fspick", "mount", "mount_setattr", "move_mount",
    "open_tree", "pivot_root", "setns", "umount2", "unshare",
)
# CLONE_NEWNS|NEWCGROUP|NEWUTS|NEWIPC|NEWUSER|NEWPID|NEWNET
CLONE_NS_MASK = 0x7E020000
X32_BIT = 0x40000000

# classic BPF opcodes
LD_W_ABS, JEQ_K, JSET_K, RET_K = 0x20, 0x15, 0x45, 0x06


class _Prog:
    """A mini-assembler with labels: jumps are counted relative to the next instruction."""

    def __init__(self):
        self.ins = []      # [code, jt_label|None, jf_label|None, k]
        self.labels = {}

    def label(self, name):
        self.labels[name] = len(self.ins)

    def ld(self, offset):
        self.ins.append([LD_W_ABS, None, None, offset])

    def jeq(self, k, jt, jf=None):
        self.ins.append([JEQ_K, jt, jf, k])

    def jset(self, k, jt, jf=None):
        self.ins.append([JSET_K, jt, jf, k])

    def ret(self, k):
        self.ins.append([RET_K, None, None, k])

    def assemble(self) -> bytes:
        out = []
        for i, (code, jt, jf, k) in enumerate(self.ins):
            def rel(lbl):
                if lbl is None:
                    return 0
                off = self.labels[lbl] - (i + 1)
                if not 0 <= off <= 255:
                    raise ValueError(f"jump {lbl!r} is out of range ({off})")
                return off
            out.append(struct.pack("<HBBI", code, rel(jt), rel(jf), k))
        return b"".join(out)


def build_filter(arch: str = None, nested_sandbox: bool = True) -> bytes:
    """The compiled program for `bwrap --seccomp`."""
    arch = arch or platform.machine()
    if arch not in AUDIT_ARCH:
        raise ValueError(f"the seccomp filter does not support the architecture {arch!r}")
    nums = SYSCALLS[arch]
    blocked = list(ALWAYS_BLOCKED)
    if not nested_sandbox:
        blocked += NESTING_BLOCKED
    blocked_nums = sorted({nums[n] for n in blocked if n in nums})

    p = _Prog()
    # 1. architecture
    p.ld(4)                                   # seccomp_data.arch
    p.jeq(AUDIT_ARCH[arch], "nr", "deny")
    p.label("nr")
    p.ld(0)                                   # seccomp_data.nr
    if arch == "x86_64":
        p.jset(X32_BIT, "deny")               # x32 ABI
    # 2. the blacklist
    for n in blocked_nums:
        p.jeq(n, "deny")
    if not nested_sandbox:
        # clone3 cannot be checked by flags (they are in a structure) -> ENOSYS, glibc falls back to clone
        p.jeq(nums["clone3"], "enosys")
        p.jeq(nums["clone"], "clone_flags")
        p.ret(SECCOMP_RET_ALLOW)
        p.label("clone_flags")
        p.ld(16)                              # args[0] (the low 32 bits) = flags
        p.jset(CLONE_NS_MASK, "deny")
    p.ret(SECCOMP_RET_ALLOW)
    p.label("deny")
    p.ret(SECCOMP_RET_ERRNO | EPERM)
    p.label("enosys")
    p.ret(SECCOMP_RET_ERRNO | ENOSYS)
    return p.assemble()
