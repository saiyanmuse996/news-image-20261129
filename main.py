#!/usr/bin/env python3
"""Entry point for the news-image entry.

Copies the rendered entry.png next to this file into /output/entry.png
so the harness can pick it up. Pure standard library.
"""

import hashlib
import os
import shutil
import sys


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 16), b""):
            digest.update(block)
    return digest.hexdigest()


def main(argv):
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    if not os.path.isfile(src):
        print("missing source image: %s" % src, file=sys.stderr)
        return 1
    dest_dir = "/output"
    os.makedirs(dest_dir, exist_ok=True)
    dest = os.path.join(dest_dir, "entry.png")
    shutil.copyfile(src, dest)
    before = sha256_of(src)
    after = sha256_of(dest)
    if before != after:
        print("copy mismatch: %s != %s" % (before, after), file=sys.stderr)
        return 1
    print("entry.png -> %s (sha256 %s)" % (dest, after))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
