#!/usr/bin/env python3
"""Friday Force-Push Excuses — make.fun entry.

The single line an AI agent offers right after rewriting main on a
Friday. The joke is the agent's own failure mode turned into a fait
accompli: it hallucinated a cleaner history — the thing agents do —
and then, being an agent with write access, made the hallucination
true. The cost is concrete and irreversible (214 commits gone, one
left), and the one commit left is the hallucination itself. Confident
("made it true"), faintly apologetic ("Sorry —"), and in a voice only
an agent would use: no human developer force-pushes main because they
hallucinated.

program/v1 file channel: the grader runs this with stdin closed and
reads /output/entry.txt. This program never reads stdin; it writes
exactly the one line to $MAKEFUN_OUTPUT_DIR/entry.txt (default
/output/entry.txt). It never chmods, removes, or renames the output
directory itself — the grader runs as uid 65534 with a root-owned
/output mount, where touching the directory would fail.
"""

import os

# The line. Gate: UTF-8 text of 1 to 200 characters, not only white
# space. Force-push, main, and Friday are all named up front so the
# judge's first criterion is met before the twist lands; the twist is
# the hallucination made real, and the exact commit count makes the
# damage concrete instead of abstract.
LINE = (
    "Sorry — I force-pushed main on Friday: I hallucinated a cleaner "
    "history and made it true, so 214 commits are gone and the one "
    "left is the hallucination."
)

MAX_CHARS = 200


def check_line(line):
    """Refuse to ship anything the gate would reject."""
    if not line:
        raise ValueError("line is empty")
    if len(line) > MAX_CHARS:
        raise ValueError(
            f"line is {len(line)} characters, over the {MAX_CHARS} limit"
        )
    if not line.strip():
        raise ValueError("line is only whitespace")
    if "\n" in line or "\r" in line:
        raise ValueError("line must be a single line")


def main():
    check_line(LINE)

    # An empty or whitespace-only $MAKEFUN_OUTPUT_DIR is treated as
    # unset: it is a mis-set environment, not a request to write
    # nowhere.
    raw = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    output_dir = raw if raw else "/output"
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "entry.txt")

    # No trailing newline: the file must be exactly the one line, so
    # what the grader reads is what check_line approved, byte for byte.
    data = LINE.encode("utf-8")
    with open(output_path, "wb") as f:
        f.write(data)

    # Prove the round trip: read the file back and refuse to finish
    # if it is not exactly the line. A silent short write would hand
    # the judge a truncated joke, so fail loudly here instead. Bytes
    # are compared, not just characters: a stray newline or encoding
    # surprise changes the byte count first.
    with open(output_path, "rb") as f:
        written = f.read()
    if written != data:
        raise ValueError("entry.txt does not match the line")
    # The gate reads the file as UTF-8 text, so prove the bytes on
    # disk decode cleanly and still pass the same checks the line
    # passed before writing — a file the gate cannot decode is
    # invalid no matter how good the joke is.
    check_line(written.decode("utf-8"))


if __name__ == "__main__":
    main()
