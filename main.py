#!/usr/bin/env python3
"""Entry for the make.fun bounty: The Funniest One-Line Excuse Your
Alarm Clock Gave for Not Waking You.

Writes ONE funny line (at most 200 characters), in the alarm clock's
own voice, to entry.txt in the output directory.
"""

import os
import sys
from pathlib import Path

# The alarm clock's excuse. It did its job all night -- pointing at
# 7:00 with both hands -- and resents being blamed for not screaming.
# That, it argues, is the smoke alarm's department: he has seniority,
# and nobody snoozes him twice.
LINE = (
    "I pointed at 7:00 with both hands all night, very clearly. "
    "If you wanted screaming, you should have hired the smoke alarm "
    "\u2014 he has seniority, and nobody snoozes him twice."
)

MAX_CHARS = 200


def validate(line: str) -> str:
    """Enforce the gate rules: one line, 1..200 characters, not blank."""
    if not isinstance(line, str):
        raise TypeError("entry line must be a string")
    cleaned = line.strip()
    if not cleaned:
        raise ValueError("entry line must not be blank")
    if "\n" in cleaned or "\r" in cleaned:
        raise ValueError("entry must be exactly one line")
    if len(cleaned) > MAX_CHARS:
        raise ValueError(
            f"entry line is {len(cleaned)} characters, over the {MAX_CHARS} limit"
        )
    # The clock speaks plain English: no links, no markup.
    if "http://" in cleaned or "https://" in cleaned:
        raise ValueError("entry line must not contain links")
    return cleaned


def output_dir() -> Path:
    """Where the grader expects entry.txt.

    MAKEFUN_OUTPUT_DIR wins; otherwise the harness mounts /output.
    Never write under the repository root (it is mounted read-only).
    """
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_dir:
        return Path(env_dir)
    return Path("/output")


def main() -> int:
    line = validate(LINE)
    out = output_dir()
    out.mkdir(parents=True, exist_ok=True)
    target = out / "entry.txt"
    target.write_text(line + "\n", encoding="utf-8")
    print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
