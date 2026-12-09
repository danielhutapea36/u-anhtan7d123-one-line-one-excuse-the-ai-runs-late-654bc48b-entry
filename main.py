#!/usr/bin/env python3
"""One Line, One Excuse: The AI Runs Late.

Writes a single short line to /output/entry.txt: the funniest excuse an
AI assistant can offer for being late to work.

The joke: an assistant asks another AI for directions and gets an essay
instead of a route. It is in an assistant's voice (one model asking
another), it is squarely about being late for work, and the punch lands
on the last words: a five-paragraph essay on walking.

Gate (RULES.txt): UTF-8 text of 1 to 140 characters, not only white
space, a single line. This entry is 96 characters.

Deterministic: stdlib only, no randomness, no network, no clock. The
same line is written on every run, byte for byte.
"""

import os
import sys

# The line, assembled from three fragments so the setup, the turn and
# the punch each read on their own.
_SETUP = "Sorry \u2014 I asked ChatGPT for the quickest route"
_TURN = " and it gave me a five-paragraph essay"
_PUNCH = " on walking."

LINE = _SETUP + _TURN + _PUNCH

MIN_CHARS = 1
MAX_CHARS = 140


def build_line() -> str:
    """Return the entry line."""
    return LINE


def validate(line: str) -> None:
    """Enforce the competition gate; raise ValueError on any breach."""
    if not isinstance(line, str):
        raise ValueError("entry must be text")
    if not (MIN_CHARS <= len(line) <= MAX_CHARS):
        raise ValueError(
            "entry must be %d-%d characters, got %d"
            % (MIN_CHARS, MAX_CHARS, len(line))
        )
    if not line.strip():
        raise ValueError("entry must not be only white space")
    if line != line.strip():
        raise ValueError("entry must not start or end with white space")
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be a single line")
    if any(ord(ch) < 0x20 and ch not in ("\t",) for ch in line):
        raise ValueError("entry must not contain control characters")
    if not any(ch.isalpha() for ch in line):
        raise ValueError("entry must contain letters")


def output_path() -> str:
    """Resolve the output file from MAKEFUN_OUTPUT_DIR, else /output."""
    base = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    return os.path.join(base, "entry.txt")


def write_entry(path: str, line: str) -> bytes:
    """Write the line with no trailing newline; read it back byte-wise."""
    data = line.encode("utf-8")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as handle:
        handle.write(data)
    with open(path, "rb") as handle:
        back = handle.read()
    if back != data:
        raise ValueError("read-back mismatch: wrote %d bytes, read %d"
                         % (len(data), len(back)))
    if back.decode("utf-8") != line:
        raise ValueError("read-back is not the same UTF-8 text")
    return data


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if "--self-test" in args:
        return run_self_tests()
    line = build_line()
    validate(line)
    data = write_entry(output_path(), line)
    print("%s (%d chars, %d bytes)" % (line, len(line), len(data)))
    return 0


def run_self_tests() -> int:
    """Gate edge cases: each must behave exactly as expected."""
    cases = [
        ("exact line passes", LINE, True),
        ("empty line fails", "", False),
        ("only spaces fails", "   ", False),
        ("141 chars fails", "x" * 141, False),
        ("140 chars passes", "y" * 140, True),
        ("newline fails", "one\ntwo", False),
        ("leading space fails", " late", False),
        ("trailing space fails", "late ", False),
        ("no letters fails", "12345", False),
        ("control char fails", "late\x07", False),
        ("punctuation only fails", "!", False),  # no letters: must fail
        ("em-dash line passes", "a \u2014 b", True),
        ("exact line is 96 chars", LINE, len(LINE) == 96),
    ]
    failed = 0
    for name, text, should_pass in cases:
        try:
            validate(text)
            ok = should_pass
        except ValueError:
            ok = not should_pass
        print(("PASS " if ok else "FAIL ") + name)
        failed += 0 if ok else 1
    print("%d/%d self-tests passed" % (len(cases) - failed, len(cases)))
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
