#!/usr/bin/env python3
"""Compare the pinned OPNsense version with the newest stable tag of opnsense/core.

Exit code 0: up to date, 1: the tags could not be read, 2: there is a newer release.
"""

import re
import subprocess
import sys
import time
from collections.abc import Iterable
from pathlib import Path

VERSION_FILE = Path(__file__).resolve().parent.parent / "opnsense_reference" / "VERSION"
REPOSITORY = "https://github.com/opnsense/core"
PAUSES = (30, 120, 300)  # seconds before each repetition
# 26.7 and 26.7.11, but not 26.7.a, 26.7.b, 26.7.r or 26.7.r1
_STABLE = re.compile(r"[0-9]+\.[0-9]+(\.[0-9]+)?")


def version_key(version: str) -> tuple[int, ...]:
    return tuple(int(part) for part in version.split("."))


def newest_stable(tags: Iterable[str]) -> str | None:
    return max((tag for tag in tags if _STABLE.fullmatch(tag)), key=version_key, default=None)


def remote_tags() -> list[str]:
    """All tags at once; the GitHub API pages them in an order that is not the release order."""
    command = ["git", "ls-remote", "--tags", "--refs", REPOSITORY]
    output = subprocess.run(command, check=True, capture_output=True, text=True, timeout=60).stdout
    return [line.rpartition("refs/tags/")[2] for line in output.splitlines()]


def remote_tags_patiently() -> list[str]:
    """A short failure of the network or of GitHub is no reason for a failed run."""
    for pause in PAUSES:
        try:
            return remote_tags()
        except (OSError, subprocess.SubprocessError) as error:
            print(f"{error}, next attempt in {pause} s", file=sys.stderr, flush=True)
            time.sleep(pause)
    return remote_tags()


def main() -> int:
    pinned = VERSION_FILE.read_text().strip()
    try:
        newest = newest_stable(remote_tags_patiently())
    except (OSError, subprocess.SubprocessError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    if newest is None:
        print(f"error: no stable tag in {REPOSITORY}", file=sys.stderr)
        return 1

    print(f"Pinned: {pinned}, newest stable: {newest}")
    if version_key(newest) <= version_key(pinned):
        return 0
    print(f"NEW RELEASE DETECTED: {newest}")
    return 2


if __name__ == "__main__":
    sys.exit(main())
