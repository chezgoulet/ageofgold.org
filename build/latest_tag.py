#!/usr/bin/env python3
"""Print the latest v* semver tag in the app repository.

Release candidates are ordinary Git tags even while their GitHub release is a
draft, so the site can build the newest candidate without waiting for a release
to be published. A final release outranks prereleases of the same version.
"""
from __future__ import annotations

import re
import subprocess
import sys

REMOTE = "https://github.com/chezgoulet/age-of-gold.git"


def key(tag: str):
    match = re.match(r"^v(\d+)\.(\d+)\.(\d+)(?:-(.*))?$", tag)
    if not match:
        return (-1,)
    major, minor, patch, pre = match.groups()
    if not pre:
        pre_key = (1,)
    else:
        parts = tuple((0, int(p)) if p.isdigit() else (1, p) for p in pre.split("."))
        pre_key = (0, parts)
    return (int(major), int(minor), int(patch), pre_key)


def main() -> int:
    remote = sys.argv[1] if len(sys.argv) > 1 else REMOTE
    out = subprocess.check_output(
        ["git", "ls-remote", "--tags", remote, "refs/tags/v*"], text=True
    )
    tags = {
        line.split("refs/tags/", 1)[1].removesuffix("^{}")
        for line in out.splitlines()
        if "refs/tags/" in line
    }
    print(max(tags, key=key) if tags else "")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
