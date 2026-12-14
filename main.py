#!/usr/bin/env python3
"""Entry for the make.fun bounty: The Funniest One-Line Excuse Your
Alarm Clock Gave for Not Waking You.

Writes ONE funny line (at most 200 characters), in the alarm clock's
own voice, to entry.txt in the output directory.
"""

import os
import sys
import unicodedata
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
MIN_CHARS = 1
# Substrings that would turn the spoken excuse into a link or markup.
FORBIDDEN_MARKERS = ("http://", "https://", "www.", "](", "<a ", "href=")


def validate(line: str) -> str:
    """Enforce the gate rules: one line, 1..200 characters, not blank.

    Length is counted in Unicode code points (Python's ``len`` on a
    ``str``), matching how the 200-character gate is specified, so the
    em dash in the excuse counts as exactly one character. Control
    characters, tabs and other invisible formatting are rejected: the
    entry is one plain spoken line, and anything invisible could make
    the graded text differ from what a reader sees.
    """
    if not isinstance(line, str):
        raise TypeError("entry line must be a string")
    cleaned = line.strip()
    if not cleaned:
        raise ValueError("entry line must not be blank")
    if "\n" in cleaned or "\r" in cleaned:
        raise ValueError("entry must be exactly one line")
    if not MIN_CHARS <= len(cleaned) <= MAX_CHARS:
        raise ValueError(
            f"entry line is {len(cleaned)} characters, "
            f"outside the {MIN_CHARS}..{MAX_CHARS} limit"
        )
    for char in cleaned:
        category = unicodedata.category(char)
        # Cc = control, Cf = format (zero-width, bidi overrides),
        # Zl/Zp = line/paragraph separators: none belong in one line.
        if category in {"Cc", "Cf", "Zl", "Zp"}:
            raise ValueError(
                f"entry line contains forbidden character U+{ord(char):04X}"
            )
    if "  " in cleaned:
        raise ValueError("entry line must use single spaces")
    lowered = cleaned.casefold()
    for marker in FORBIDDEN_MARKERS:
        if marker in lowered:
            raise ValueError("entry line must not contain links or markup")
    return cleaned


def output_dir() -> Path:
    """Where the grader expects entry.txt.

    MAKEFUN_OUTPUT_DIR wins; otherwise the harness mounts /output.
    Never write under the repository root (it is mounted read-only).

    A whitespace-only or empty MAKEFUN_OUTPUT_DIR is treated as unset
    rather than as a relative directory literally named " ", and a
    leading ``~`` is expanded. If the chosen path exists but is a
    regular file, fail loudly instead of writing somewhere unexpected.
    """
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    chosen = Path(env_dir).expanduser() if env_dir else Path("/output")
    if chosen.exists() and not chosen.is_dir():
        raise NotADirectoryError(f"output path is not a directory: {chosen}")
    return chosen


def write_entry(target: Path, line: str) -> None:
    """Write ``line`` plus one trailing newline, then prove it landed.

    The payload is encoded once as UTF-8 bytes and written to a
    temporary sibling file that is atomically renamed over
    ``entry.txt``, so a crash mid-write can never leave a truncated
    entry behind. Afterwards the file is read back and compared
    byte-for-byte with the intended payload; any mismatch (partial
    write, encoding surprise, filesystem mangling) raises instead of
    silently submitting the wrong text.
    """
    payload = (line + "\n").encode("utf-8")
    tmp = target.with_name(target.name + ".tmp")
    try:
        with open(tmp, "wb") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp, target)
    finally:
        # No-op after a successful replace; cleans up on failure.
        tmp.unlink(missing_ok=True)
    written = target.read_bytes()
    if written != payload:
        raise OSError(
            f"read-back mismatch for {target}: "
            f"wrote {len(payload)} bytes, read {len(written)} bytes"
        )


def main() -> int:
    line = validate(LINE)
    out = output_dir()
    out.mkdir(parents=True, exist_ok=True)
    write_entry(out / "entry.txt", line)
    print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
