#!/usr/bin/env python3
"""news-image-20261129 v4 entry point. Pure stdlib: copy entry.png to
/output/entry.png and verify sha256. Fresh code, written in-session."""
import hashlib
import os
import shutil

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
DST = "/output/entry.png"


def main():
    with open(SRC, "rb") as f:
        digest = hashlib.sha256(f.read()).hexdigest()
    os.makedirs(os.path.dirname(DST), exist_ok=True)
    shutil.copyfile(SRC, DST)
    with open(DST, "rb") as f:
        check = hashlib.sha256(f.read()).hexdigest()
    assert digest == check, "copy mismatch"
    print("entry.png sha256", digest)


if __name__ == "__main__":
    main()
