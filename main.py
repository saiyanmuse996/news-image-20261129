#!/usr/bin/env python3
"""news-image-20261129 v16 — build + self-check.
Renders 3x, asserts identical md5, writes entry.png, runs self-check."""
import hashlib
import io
import sys

from gen import build, self_check, WARN


def render_bytes():
    img = build('/tmp/v16-render-check.png')
    buf = io.BytesIO()
    img.save(buf, 'PNG')
    return buf.getvalue()


def main():
    blobs = [render_bytes() for _ in range(3)]
    md5s = [hashlib.md5(b).hexdigest() for b in blobs]
    print('render md5s:', md5s)
    assert md5s[0] == md5s[1] == md5s[2], 'NON-DETERMINISTIC RENDER'
    with open('entry.png', 'wb') as f:
        f.write(blobs[0])
    print('entry.png bytes:', len(blobs[0]), 'md5:', md5s[0])
    print('WARN count:', len(WARN))
    for w in WARN:
        print('  WARN:', w)
    from PIL import Image
    img = Image.open('entry.png')
    res = self_check(img)
    print('pins on land:', res['pins_on_land'])
    print('pins off land:', res['pins_off_land'])
    print('nudges:', res['nudges'])
    print('pin min distance:', res['pin_min_dist'])
    print('self-check warns:', res['warns'])


if __name__ == '__main__':
    main()
