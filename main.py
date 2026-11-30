#!/usr/bin/env python3
# v6 main: copy entry.png to /output/entry.png and verify sha256.
import hashlib, os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
DST = "/output/entry.png"

def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        h.update(f.read())
    return h.hexdigest()

def main():
    assert os.path.exists(SRC), "entry.png missing — run gen.py first"
    os.makedirs("/output", exist_ok=True)
    shutil.copyfile(SRC, DST)
    s1, s2 = sha256(SRC), sha256(DST)
    assert s1 == s2, f"sha256 mismatch: {s1} vs {s2}"
    print("ok", DST, s1, os.path.getsize(DST), "bytes")

if __name__ == "__main__":
    main()
