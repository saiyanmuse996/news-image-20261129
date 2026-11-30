#!/usr/bin/env python3
"""Copy the built entry.png to /output/entry.png (stdlib only)."""
import os
import shutil
import sys

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
DST = "/output/entry.png"

if __name__ == "__main__":
    if not os.path.exists(SRC):
        print("missing entry.png", file=sys.stderr)
        sys.exit(1)
    os.makedirs("/output", exist_ok=True)
    shutil.copyfile(SRC, DST)
    print("copied", SRC, "->", DST)
