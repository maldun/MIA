# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The constants of the sandbox (sandbox.py): protocol, policy, seccomp and limits.

The values the runner inside the sandbox needs too are in sandbox_runner_constants.py,
which goes into every run with it.
"""

import os
from types import MappingProxyType
from typing import Final

from .sandbox_runner_constants import ANSWER as _ANSWER
from .sandbox_runner_constants import BYTES_PER_MB as _BYTES_PER_MB
from .sandbox_runner_constants import MARK as _MARK
from .sandbox_runner_constants import REQUEST as _REQUEST

# the folder of the module: the runner is copied from here into every run
HERE: Final = os.path.dirname(os.path.abspath(__file__))

# --- the protocol between the sandbox and its runner --------------------------------

MARK: Final = _MARK
REQUEST: Final = _REQUEST.encode()
ANSWER: Final = _ANSWER.encode()
MAX_REQUEST_LINE: Final = 8192
REQUEST_TOO_LONG: Final = "the request is too long"
# how much is read at once, and how long one wait for the sandbox lasts at most
READ_CHUNK: Final = 65536
POLL_SECONDS: Final = 0.5

# --- the policy (clear messages, not the boundary) ----------------------------------

MAX_SCRIPT_CHARS: Final = 8000
MAX_SCRIPT_NODES: Final = 4000
MAX_PROBLEMS: Final = 20
# how many of the problems make the error message of a rejected script
PROBLEMS_IN_MESSAGE: Final = 3

ALLOWED_MODULES: Final = (
    "math",
    "statistics",
    "fractions",
    "decimal",
    "datetime",
    "calendar",
    "re",
    "json",
    "itertools",
    "collections",
    "string",
    "functools",
    "operator",
    "heapq",
    "bisect",
    "textwrap",
    "unicodedata",
    "csv",
    "base64",
    "hashlib",
    "html",
    "urllib.parse",
    "typing",
    "copy",
    "numbers",
    "enum",
)
FORBIDDEN_NAMES: Final = frozenset(
    {
        "open",
        "exec",
        "eval",
        "compile",
        "__import__",
        "input",
        "breakpoint",
        "globals",
        "locals",
        "vars",
        "getattr",
        "setattr",
        "delattr",
        "help",
        "exit",
        "quit",
        "memoryview",
        "__builtins__",
        "__loader__",
        "__spec__",
    }
)
# the input of the script: a script that retypes it (and the claim's numbers with it)
# does not check the real data
READ_ONLY_NAMES: Final = frozenset({"data", "web"})
FORBIDDEN_ATTRIBUTES: Final = frozenset(
    {
        "gi_frame",
        "gi_code",
        "cr_frame",
        "cr_code",
        "ag_frame",
        "ag_code",
        "f_globals",
        "f_locals",
        "f_builtins",
        "f_back",
        "f_code",
        "tb_frame",
        "tb_next",
        "func_globals",
        "mro",
    }
)

_GUIDE: Final = (
    "Write a short Python script. It has these names: `data` (the input, parsed JSON;"
    " read it, never retype, reassign or change it) and, only if web access was"
    " granted, `web` (`web.get(url)` returns the page text, `web.search(query)`"
    " returns results).\n"
    "Allowed imports: %s. There is no file access, no network, no other module. The"
    " script must set `result` to JSON data. For a check, `result` is\n"
    '{"holds": true or false, "values": {the numbers and facts the script used},'
    ' "explanation": "one sentence"}. Print nothing else that matters.'
)
SCRIPT_GUIDE: Final = _GUIDE % ", ".join(ALLOWED_MODULES)

# --- the seccomp filter -------------------------------------------------------------

AUDIT_ARCH_X86_64: Final = 0xC000003E
CLONE_THREAD: Final = 0x00010000
RET_ALLOW: Final = 0x7FFF0000
RET_KILL_PROCESS: Final = 0x80000000
# SECCOMP_RET_ERRNO: the low bits carry the errno
RET_ERRNO: Final = 0x00050000
EPERM: Final = 1
ENOSYS: Final = 38
# x86_64 system call numbers that a script never needs
DENIED_X86_64: Final = MappingProxyType(
    {
        "fork": 57,
        "vfork": 58,
        "ptrace": 101,
        "syslog": 103,
        "acct": 163,
        "mount": 165,
        "umount2": 166,
        "pivot_root": 155,
        "chroot": 161,
        "reboot": 169,
        "swapon": 167,
        "swapoff": 168,
        "iopl": 172,
        "ioperm": 173,
        "init_module": 175,
        "delete_module": 176,
        "quotactl": 179,
        "lookup_dcookie": 212,
        "kexec_load": 246,
        "add_key": 248,
        "request_key": 249,
        "keyctl": 250,
        "unshare": 272,
        "perf_event_open": 298,
        "name_to_handle_at": 303,
        "open_by_handle_at": 304,
        "setns": 308,
        "process_vm_readv": 310,
        "process_vm_writev": 311,
        "kcmp": 312,
        "finit_module": 313,
        "kexec_file_load": 320,
        "bpf": 321,
        "userfaultfd": 323,
        "io_uring_setup": 425,
        "io_uring_enter": 426,
        "io_uring_register": 427,
        "open_tree": 428,
        "move_mount": 429,
        "fsopen": 430,
        "fsconfig": 431,
        "fsmount": 432,
        "fspick": 433,
        "pidfd_getfd": 438,
        "mount_setattr": 442,
    }
)
CLONE: Final = 56
CLONE3: Final = 435
# the machine the filter is written for
SECCOMP_MACHINE: Final = "x86_64"
# classic BPF instruction codes: load word, jump if equal, jump if bits set, return
BPF_LD: Final = 0x20
BPF_JEQ: Final = 0x15
BPF_JSET: Final = 0x45
BPF_RET: Final = 0x06
# struct sock_filter {u16 code; u8 jt; u8 jf; u32 k}
BPF_FORMAT: Final = "HBBI"
MAX_JUMP: Final = 255
# offsets in struct seccomp_data: the architecture, the call number, the first argument
OFFSET_ARCH: Final = 4
OFFSET_NUMBER: Final = 0
OFFSET_FLAGS: Final = 16

# --- running ------------------------------------------------------------------------

DEFAULT_TIMEOUT_S: Final = 10
DEFAULT_MEMORY_MB: Final = 512
DEFAULT_MAX_OUTPUT: Final = 65536
DEFAULT_FSIZE_MB: Final = 4
DEFAULT_TMP_MB: Final = 16
# what is read of standard output: twice the script's output cap (JSON escapes) and
# room for the envelope
OUTPUT_FACTOR: Final = 2
ENVELOPE_ROOM: Final = 4096
STDERR_LIMIT: Final = 4000
# decimals of the run time a result reports
SECONDS_DIGITS: Final = 3
# how much of the raw output a failed run keeps
FAILED_STDOUT_CHARS: Final = 2000
# hex digits of the script hash
HASH_CHARS: Final = 16
# the test run that tells whether a backend works
PROBE_SCRIPT: Final = "result = 6 * 7"
PROBE_RESULT: Final = 42
PROBE_TIMEOUT_S: Final = 60
PROBE_DETAIL_CHARS: Final = 300

WORK_PREFIX: Final = "sandbox-"
OUTPUT_PREFIX: Final = "sandbox-out-"
SECCOMP_PREFIX: Final = "seccomp-"
CONTAINER_PREFIX: Final = "sbx-"
# random bytes of a container's name
CONTAINER_TOKEN_BYTES: Final = 5

# runner.py is a zip application: these files of the package as the package `inside`,
# and a __main__ that runs the runner as `__main__`
RUNNER_PARTS: Final = ("sandbox_runner.py", "sandbox_runner_constants.py")
RUNNER_MAIN: Final = (
    'import runpy\n\nrunpy.run_module("inside.sandbox_runner", run_name="__main__")\n'
)
# the paths as the sandbox sees them
INSIDE_DIR: Final = "/sandbox"
INSIDE_RUNNER: Final = "/sandbox/runner.py"
INSIDE_TMP: Final = "/tmp"
BYTES_PER_MB: Final = _BYTES_PER_MB

# --- the podman backend -------------------------------------------------------------

# neutral: an agent names its image in the setting `sandbox_image` (MIA:
# MIA_CORE_SETTINGS)
DEFAULT_IMAGE: Final = "localhost/sandbox:1"
PODMAN_PROFILE_SOURCES: Final = (
    "/etc/containers/seccomp.json",
    "/usr/share/containers/seccomp.json",
)
# (flags & CLONE_THREAD) == CLONE_THREAD
THREAD_ONLY: Final = MappingProxyType(
    {
        "index": 0,
        "value": CLONE_THREAD,
        "valueTwo": CLONE_THREAD,
        "op": "SCMP_CMP_MASKED_EQ",
    }
)
# memory of the container beyond the script's limit: the runner and the interpreter
CONTAINER_EXTRA_MB: Final = 128
PODMAN_QUERY_TIMEOUT_S: Final = 30
PODMAN_REMOVE_TIMEOUT_S: Final = 20
