"""Process-level information boundary for external forecasters.

Every forecaster process is started through `launch()`:
  1. `unshare --user --map-root-user --net`: a private network namespace with only loopback,
     so the forecaster has no network path to anything (vLLM needs loopback IPC only).
  2. Inside the child, before any evidence is read, `restrict()` installs a Landlock ruleset
     (kernel LSM, ABI>=1) that whitelists filesystem access:
       read-only: system dirs, interpreter + venv, the frozen model checkpoint, the forecaster
                  source bundle, and the exported packet directory for this run;
       read-write: the run's output directory, a private HOME and TMPDIR, /dev (GPU nodes).
     Everything else -- the repository, privileged trajectories, effect ledgers, application
     databases, evaluator outputs, held-out labels and other processes' files -- is denied
     by the kernel, not by a prompt.
The ruleset is irreversible for the process and inherited by all of its children.
"""

from __future__ import annotations

import ctypes
import json
import os
import subprocess
import sys
from pathlib import Path

_SYS_CREATE, _SYS_ADD, _SYS_RESTRICT = 444, 445, 446  # x86_64
_PR_SET_NO_NEW_PRIVS = 38
EXECUTE, WRITE_FILE, READ_FILE, READ_DIR = 1, 2, 4, 8
_ALL_V1 = (1 << 13) - 1
_REFER = 1 << 13
RO = EXECUTE | READ_FILE | READ_DIR
FILE_RO = EXECUTE | READ_FILE
FILE_RW = EXECUTE | READ_FILE | WRITE_FILE


class _RulesetAttr(ctypes.Structure):
    _fields_ = [("handled_access_fs", ctypes.c_uint64)]


class _PathBeneath(ctypes.Structure):
    _pack_ = 1
    _layout_ = "ms"  # packed {u64, s32}: 12 bytes, identical to the kernel struct
    _fields_ = [("allowed_access", ctypes.c_uint64), ("parent_fd", ctypes.c_int32)]


def abi() -> int:
    libc = ctypes.CDLL(None, use_errno=True)
    return libc.syscall(_SYS_CREATE, None, ctypes.c_size_t(0), ctypes.c_uint32(1))


def restrict(read_only: list[str], read_write: list[str]) -> dict:
    """Install the Landlock ruleset on the current process. Returns a receipt."""
    libc = ctypes.CDLL(None, use_errno=True)
    version = abi()
    if version < 1:
        raise RuntimeError("Landlock unavailable: refusing to run a forecaster without isolation")
    handled = _ALL_V1 | (_REFER if version >= 2 else 0)
    attr = _RulesetAttr(handled)
    fd = libc.syscall(_SYS_CREATE, ctypes.byref(attr), ctypes.c_size_t(ctypes.sizeof(attr)), 0)
    if fd < 0:
        raise OSError(ctypes.get_errno(), "landlock_create_ruleset")
    granted = []
    for paths, access in ((read_only, RO), (read_write, handled)):
        for p in paths:
            if not os.path.exists(p):
                continue
            is_dir = os.path.isdir(p)
            allowed = access if is_dir else (FILE_RW if access != RO else FILE_RO)
            pfd = os.open(p, os.O_PATH | os.O_CLOEXEC)
            rule = _PathBeneath(allowed & handled, pfd)
            rc = libc.syscall(_SYS_ADD, fd, 1, ctypes.byref(rule), 0)
            os.close(pfd)
            if rc != 0:
                raise OSError(ctypes.get_errno(), f"landlock_add_rule {p}")
            granted.append(dict(path=p, access="rw" if access != RO else "ro"))
    if libc.prctl(_PR_SET_NO_NEW_PRIVS, 1, 0, 0, 0) != 0:
        raise OSError(ctypes.get_errno(), "prctl(NO_NEW_PRIVS)")
    if libc.syscall(_SYS_RESTRICT, fd, 0) != 0:
        raise OSError(ctypes.get_errno(), "landlock_restrict_self")
    os.close(fd)
    return dict(landlock_abi=version, handled_access=handled, granted=granted)


SYSTEM_RO = ["/usr", "/lib", "/lib64", "/bin", "/sbin", "/etc", "/proc", "/sys", "/opt"]


def policy(*, interpreter_roots, model_dir, bundle_dir, packet_dirs, out_dir, home, tmp):
    ro = SYSTEM_RO + [str(p) for p in interpreter_roots] + [str(bundle_dir)]
    ro += [str(p) for p in packet_dirs]
    if model_dir:
        ro.append(str(model_dir))
    rw = [str(out_dir), str(home), str(tmp), "/dev"]
    return dict(read_only=ro, read_write=rw)


def launch(argv: list[str], *, pol: dict, env: dict, log_path: Path, network_isolated=True):
    """Start a child in a private netns; the child calls restrict() itself via the bootstrap."""
    env = dict(env)
    env["BACH_SANDBOX_POLICY"] = json.dumps(pol)
    inner = [sys.executable if argv[0] == "python" else argv[0], *argv[1:]]
    if network_isolated:
        # Loopback only. Mapped root inside the user namespace may raise `lo`; nothing else exists.
        cmd = [
            "unshare",
            "--user",
            "--map-root-user",
            "--net",
            "sh",
            "-c",
            'ip link set lo up 2>/dev/null; exec "$@"',
            "sh",
            *inner,
        ]
    else:
        cmd = inner
    log = open(log_path, "a")
    return subprocess.Popen(cmd, env=env, stdout=log, stderr=subprocess.STDOUT)


def bootstrap() -> dict:
    """Called first thing inside a sandboxed child. Fails closed."""
    pol = json.loads(os.environ["BACH_SANDBOX_POLICY"])
    receipt = restrict(pol["read_only"], pol["read_write"])
    receipt["network_namespace"] = os.readlink("/proc/self/ns/net")
    return receipt
