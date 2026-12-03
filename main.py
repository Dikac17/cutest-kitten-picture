#!/usr/bin/env python3
"""Cutest Kitten Picture Showdown — entrypoint (stdlib only).

Copies the pre-rendered entry image (entry.png, shipped in this repo,
rendered at build time by draw.py) to /output/entry.png, after verifying
it is exactly the image this entry was built from: PNG signature, IHDR
1024x1024, size at most 1 MiB, and the expected SHA-256 digest.

No third-party imports: only hashlib, os, shutil, struct and sys, so it
runs in the grader's bare Python 3.13 image (no extra packages, no fonts
needed at run time).
"""

import hashlib
import os
import shutil
import struct
import sys

EXPECTED_SHA256 = "08f4691c2f436c2b1165d71f2b3f66e9977109f476e7eb96301f834ec79289a0"
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1048576
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def fail(message):
    print("main.py: error: " + message, file=sys.stderr)
    return 1


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    outdir = "/output"
    target = os.path.join(outdir, "entry.png")

    if not os.path.isfile(source):
        return fail("entry.png not found next to main.py: " + source)

    with open(source, "rb") as fh:
        data = fh.read()

    if len(data) > MAX_BYTES:
        return fail("entry.png is %d bytes, over the 1 MiB cap" % len(data))

    if data[:8] != PNG_SIGNATURE:
        return fail("entry.png is not a PNG file")

    if len(data) < 33 or data[12:16] != b"IHDR":
        return fail("entry.png has no IHDR chunk")

    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        return fail("entry.png is %dx%d, expected 1024x1024"
                    % (width, height))

    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_SHA256:
        return fail("entry.png sha256 mismatch: got " + digest)

    os.makedirs(outdir, exist_ok=True)
    shutil.copyfile(source, target)

    # Re-read the copy and prove it landed whole: a truncated or
    # half-written output must fail loudly instead of being judged.
    with open(target, "rb") as fh:
        copied = fh.read()
    if len(copied) != len(data):
        return fail("copied file is %d bytes, expected %d"
                    % (len(copied), len(data)))
    if hashlib.sha256(copied).hexdigest() != EXPECTED_SHA256:
        return fail("copied file sha256 mismatch")

    print("wrote %s (%d bytes, sha256 %s)" % (target, len(data), digest))
    return 0


if __name__ == "__main__":
    sys.exit(main())
