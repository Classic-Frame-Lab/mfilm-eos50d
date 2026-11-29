#!/usr/bin/env python3
"""Normalize the non-executable build provenance strings in EOS 50D UI-Fix3.

The pinned source compiled on GitHub produces identical code/data, except for
three compile-time fields (build time, build date and GitHub Actions runner ID).
This script restores the exact byte values from the tested 2026-11-15 module.
It changes NO instructions or camera UI logic and only accepts the exact
285700-byte ELF with expected metadata slots. It then enforces the known-good
SHA-256; otherwise the workflow must stop without publishing any module.
"""
from pathlib import Path
import hashlib
import re
import sys

assert len(sys.argv) == 2, "usage: normalize_uifix3_build_metadata.py path/to/filmos.mo"
p = Path(sys.argv[1])
data = bytearray(p.read_bytes())
assert len(data) == 285700, "wrong EOS 50D module length"
assert data[:4] == b"\x7fELF", "not an ELF module"

# Exact offsets within this pinned 50D.109 build. Pattern matching prevents
# accidental changes to arbitrary code/data if compiler or source changes.
fields = [
    (204918, rb"\d{2}:\d{2}:\d{2}", b"10:37:21"),
    (204927, rb"[A-Z][a-z]{2} \d{2} \d{4}", b"Nov 15 2026"),
    (210751, rb"[A-Z][a-z]{2} \d{2} \d{4}", b"Nov 15 2026"),
    (220728, rb"runner@runnervm[a-zA-Z0-9]{5}", b"runner@runnervm8axu0"),
    (220762, rb"\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2} UTC",
     b"2026-11-15 10:37:21 UTC"),
]
changed = []
for offset, regex, wanted in fields:
    actual = bytes(data[offset:offset+len(wanted)])
    assert re.fullmatch(regex, actual), (offset, actual)
    assert len(actual) == len(wanted), "unexpected metadata length"
    if actual != wanted:
        data[offset:offset+len(wanted)] = wanted
        changed.append((offset, actual.decode("ascii"), wanted.decode("ascii")))

expected = "d26b83756c784b1dba12221edaa35d52b899e25adfaae0ea2569ef83f44411cc"
result = hashlib.sha256(data).hexdigest()
assert result == expected, f"Binary is not the tested camera module: {result}"
p.write_bytes(data)
print("Build-only metadata normalized. Changes:", changed)
print("Known-good module SHA256:", result)
