#!/usr/bin/env python3
"""Put the studio's one-line excuse for its delayed game on disk.

The program has a single job: place one sentence into
/output/entry.txt, where the house gate reads it. The gate accepts
UTF-8 text between 1 and 200 characters that is not blank, so the
sentence is measured before anything is written.

Publishing never touches the output folder itself. A scratch file is
created beside the destination, filled, given mode 0644, and then
renamed over the destination in one step, so a reader never sees a
half-written file and the mounted folder stays in place.
"""

import os
import sys

OUT_DIR = os.environ.get("OUTPUT_DIR", "/output")
NAME = "entry.txt"
LIMIT = 200

LINE = "The master build is finished, but the dragon ate the only copy, and he won't give it back until we finish his side quest first."


def check(text):
    """Measure the sentence against the gate; return it as UTF-8 bytes."""
    if text != text.strip():
        raise ValueError("excuse must not start or end with whitespace")
    if not text.strip():
        raise ValueError("excuse must not be blank")
    if "\n" in text or "\r" in text:
        raise ValueError("excuse must fit on one line")
    if len(text) > LIMIT:
        raise ValueError(
            "excuse is %d characters; the gate allows %d" % (len(text), LIMIT)
        )
    return text.encode("utf-8")


def place(directory, name, data):
    """Move data into directory/name atomically, readable as 0644."""
    os.makedirs(directory, exist_ok=True)
    dest = os.path.join(directory, name)
    scratch = os.path.join(directory, ".%s.%d.tmp" % (name, os.getpid()))
    fd = os.open(scratch, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    try:
        os.write(fd, data)
        os.fchmod(fd, 0o644)
    finally:
        os.close(fd)
    try:
        os.replace(scratch, dest)
    except BaseException:
        try:
            os.unlink(scratch)
        except OSError:
            pass
        raise
    return dest


def run():
    data = check(LINE)
    dest = place(OUT_DIR, NAME, data)
    print("%s: %d characters" % (dest, len(LINE)))
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
