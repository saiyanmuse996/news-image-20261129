#!/usr/bin/env python3
"""Sunday 29 November 2026 — The World in One Day.
One image, 47 dated stories. Rendered with PIL + Liberation Serif.
Deterministic: no clock, no network, no randomness.
"""

import math
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
HERE = os.path.dirname(os.path.abspath(__file__))

PAPER  = (247, 242, 230)
INK    = (26, 26, 24)
NAVY   = (18, 38, 75)
NAVY2  = (30, 58, 110)
RED    = (176, 32, 32)
CREAM  = (239, 231, 211)
LINEC  = (201, 194, 174)
GRAY   = (110, 106, 96)
WHITE  = (255, 255, 255)
SEA    = (22, 40, 63)
LAND   = (232, 220, 192)
MUTED  = (70, 66, 58)

_CACHE = {}


def F(kind, size):
    key = (kind, size)
    if key not in _CACHE:
        _CACHE[key] = ImageFont.truetype(
            os.path.join(HERE, "LiberationSerif-%s.ttf" % kind), size)
    return _CACHE[key]


def wrap(text, fnt, width):
    out, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if fnt.getlength(trial) <= width:
            cur = trial
        else:
            if cur:
                out.append(cur)
            cur = word
    if cur:
        out.append(cur)
    return out


def fit(text, fnt, width):
    if fnt.getlength(text) <= width:
        return text
    while text and fnt.getlength(text + "…") > width:
        text = text[:-1]
    return text + "…"


def fit_lines(text, fnt, width, max_lines):
    ls = wrap(text, fnt, width)
    if len(ls) > max_lines:
        ls = ls[:max_lines]
        ls[-1] = fit(ls[-1], fnt, width)
    return ls


def chip(d, x, y, text, fnt, fg, bg):
    pad = 4
    w = int(fnt.getlength(text)) + pad * 2
    h = fnt.size + 5
    d.rounded_rectangle([x, y, x + w, y + h], radius=2, fill=bg)
    d.text((x + pad, y + 1), text, font=fnt, fill=fg)
    return w


BADGE_COL = {
    "OFFICIAL": (30, 107, 58),
    "CONFIRMED": (31, 58, 110),
    "REPORTED": (138, 109, 27),
    "CLAIM": (160, 32, 32),
}


def badge(d, x_right, y, label, fnt):
    col = BADGE_COL[label]
    w = int(fnt.getlength(label)) + 10
    h = fnt.size + 5
    x0 = x_right - w
    d.rectangle([x0, y, x_right, y + h], outline=col, width=1)
    d.text((x0 + 5, y + 1), label, font=fnt, fill=col)
    return w


# ---------------------------------------------------------------- scenes: heroes

def scene_parliament(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(233, 224, 200))
    d.rectangle([x, y + h - 14, x + w, y + h], fill=(214, 200, 168))
    cx, cy = x + w // 2, y + h - 12
    radii = [104, 90, 76, 62, 48]
    total = 350
    shares = [132, 116, 52, 50]
    cols = [(31, 78, 156), (192, 57, 43), (30, 122, 70), (138, 138, 138)]
    s = sum(radii)
    counts = [round(total * r / s) for r in radii]
    counts[-1] += total - sum(counts)
    seq = []
    for n, c in zip(shares, cols):
        seq += [c] * n
    idx = 0
    for r, n in zip(radii, counts):
        for i in range(n):
            ang = math.pi * (1 - (i + 0.5) / n)
            px = cx + r * math.cos(ang)
            py = cy - r * 0.92 * math.sin(ang)
            d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=seq[idx])
            idx += 1
    # centre badge
    bw, bh = 92, 40
    bx, by = cx - bw // 2, cy - bh - 6
    d.rounded_rectangle([bx, by, bx + bw, by + bh], radius=4, fill=NAVY)
    d.text((cx, by + 3), "184", font=F("Bold", 20), fill=WHITE, anchor="ma")
    d.text((cx, by + 24), "PP + VOX", font=F("Bold", 8),
           fill=(200, 210, 235), anchor="ma")
    # "176 to win" pill above the badge
    pill = "176 TO WIN"
    pw = int(F("Bold", 8).getlength(pill)) + 12
    px0, py0 = cx - pw // 2, by - 16
    d.rounded_rectangle([px0, py0, px0 + pw, py0 + 13], radius=6,
                        fill=PAPER, outline=INK)
    d.text((cx, py0 + 1), pill, font=F("Bold", 8), fill=INK, anchor="ma")
    # legend, top right
    lx, ly = x + w - 76, y + 6
    for label, c in [("PP 132", cols[0]), ("PSOE 116", cols[1]),
                     ("VOX 52", cols[2]), ("OTHER 50", cols[3])]:
        d.rectangle([lx, ly + 2, lx + 8, ly + 10], fill=c)
        d.text((lx + 12, ly), label, font=F("Bold", 8), fill=INK)
        ly += 13


def scene_tanker(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(58, 46, 74))
    d.rectangle([x, y + int(h * 0.45), x + w, y + int(h * 0.62)],
                fill=(224, 138, 76))
    d.ellipse([x + w - 62, y + 10, x + w - 34, y + 38],
              fill=(245, 190, 110))
    d.rectangle([x, y + int(h * 0.62), x + w, y + h], fill=SEA)
    for yy in range(int(y + h * 0.66), y + h - 4, 9):
        d.line([(x + 8, yy), (x + w - 8, yy)], fill=(90, 120, 150), width=1)
    hy = y + int(h * 0.55)
    d.polygon([(x + 18, hy), (x + w - 14, hy), (x + w - 26, hy + 26),
               (x + 30, hy + 26)], fill=(122, 46, 31))
    d.rectangle([x + w - 96, hy - 22, x + w - 60, hy], fill=(226, 220, 205))
    d.rectangle([x + w - 90, hy - 30, x + w - 66, hy - 22],
                fill=(180, 172, 155))
    d.rectangle([x + 44, hy - 18, x + 62, hy], fill=(160, 60, 40))
    fx = x + w // 2 - 10
    d.polygon([(fx, hy - 6), (fx + 8, hy - 34), (fx + 16, hy - 6)],
              fill=(255, 176, 40))
    d.polygon([(fx + 4, hy - 6), (fx + 8, hy - 22), (fx + 12, hy - 6)],
              fill=(255, 230, 120))
    for sx, sy, sr in [(fx + 4, hy - 44, 7), (fx + 10, hy - 56, 9),
                       (fx + 2, hy - 68, 11)]:
        d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(120, 116, 110))
    d.line([(x + 14, hy + 27), (x + w - 10, hy + 27)],
           fill=WHITE, width=2)
    for mx, my in [(x + 40, y + h - 16), (x + w - 46, y + h - 12)]:
        d.ellipse([mx - 4, my - 4, mx + 4, my + 4], fill=(10, 10, 10))
        for ang in range(0, 360, 45):
            ex = mx + 7 * math.cos(math.radians(ang))
            ey = my + 7 * math.sin(math.radians(ang))
            d.line([(mx, my), (ex, ey)], fill=(10, 10, 10), width=1)
    d.text((x + 52, y + h - 20), "MINE?", font=F("Bold", 8), fill=WHITE)
    chip(d, x + 8, y + 8, "SUPERTANKER 2M+ BARRELS", F("Bold", 8), INK,
         (250, 246, 236))


def scene_kyiv(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(14, 30, 58))
    for sx, sy in [(x + 20, y + 12), (x + 60, y + 8), (x + 110, y + 16),
                   (x + 150, y + 10), (x + 200, y + 14), (x + 250, y + 8),
                   (x + 290, y + 18), (x + 90, y + 26), (x + 180, y + 24),
                   (x + 230, y + 28)]:
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=(230, 230, 200))
    d.ellipse([x + w - 46, y + 8, x + w - 22, y + 32], fill=(235, 228, 200))
    base = y + h - 20
    buildings = [(0, 46, 44), (48, 30, 58), (80, 36, 72), (118, 28, 52),
                 (148, 40, 80), (190, 34, 60), (226, 44, 88), (272, 30, 48)]
    for bx0, bw, bh in buildings:
        d.rectangle([x + bx0, base - bh, x + bx0 + bw, base],
                    fill=(8, 16, 32))
        for wy in range(base - bh + 8, base - 6, 12):
            for wx in range(x + bx0 + 6, x + bx0 + bw - 4, 12):
                if (wx + wy) % 24 < 12:
                    d.rectangle([wx, wy, wx + 4, wy + 6],
                                fill=(240, 200, 90))
    for sx, sy in [(x + 70, y + 34), (x + 250, y + 44)]:
        for ang in range(0, 360, 30):
            ex = sx + 12 * math.cos(math.radians(ang))
            ey = sy + 12 * math.sin(math.radians(ang))
            d.line([(sx, sy), (ex, ey)], fill=(250, 220, 120), width=2)
        d.ellipse([sx - 3, sy - 3, sx + 3, sy + 3], fill=(255, 240, 160))
    bw1 = int(w * 140 / 241)
    d.rectangle([x, y + h - 20, x + bw1, y + h], fill=(139, 30, 30))
    d.rectangle([x + bw1, y + h - 20, x + w, y + h], fill=(30, 90, 90))
    d.text((x + bw1 // 2, y + h - 17), "140 LAUNCHED", font=F("Bold", 9),
           fill=WHITE, anchor="ma")
    d.text((x + bw1 + (w - bw1) // 2, y + h - 17), "101 DOWNED",
           font=F("Bold", 9), fill=WHITE, anchor="ma")


# ---------------------------------------------------------------- scenes: small cards

def scene_taipei(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 228, 238))
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(196, 188, 168))
    cx = x + 38
    for i, tw in enumerate([30, 26, 22, 18, 14]):
        ty = y + h - 16 - (i + 1) * 11
        d.rectangle([cx - tw // 2, ty, cx + tw // 2, ty + 11],
                    fill=(70, 90, 120))
    d.rectangle([cx - 3, y + 6, cx + 3, y + 12], fill=(70, 90, 120))
    for wy in range(y + 16, y + h - 16, 8):
        d.line([(cx - 10, wy), (cx + 10, wy)], fill=(160, 190, 210), width=1)
    bx, by = x + 62, y + h - 34
    d.rectangle([bx, by, bx + 34, by + 22], fill=(250, 250, 246))
    d.rectangle([bx, by, bx + 34, by + 22], outline=(90, 90, 90))
    d.line([(bx + 8, by - 4), (bx + 26, by - 4)], fill=(60, 60, 60), width=2)
    d.line([(bx + 8, by + 14), (bx + 14, by + 20), (bx + 28, by + 2)],
           fill=(30, 140, 70), width=3)


def scene_tennis(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(46, 110, 66))
    d.rectangle([x, y + h - 14, x + w, y + h], fill=(38, 88, 56))
    d.rectangle([x + 8, y + 10, x + w - 8, y + h - 18],
                outline=(240, 240, 230), width=2)
    d.line([(x + w // 2, y + 10), (x + w // 2, y + h - 18)],
           fill=(240, 240, 230), width=2)
    d.line([(x + 8, y + h // 2), (x + w - 8, y + h // 2)],
           fill=(230, 230, 220), width=2)
    tx, ty = x + 16, y + 22
    d.polygon([(tx, ty), (tx + 22, ty), (tx + 18, ty + 18), (tx + 4, ty + 18)],
              fill=(232, 190, 60))
    d.ellipse([tx - 4, ty - 2, tx + 4, ty + 8], outline=(232, 190, 60),
              width=2)
    d.ellipse([tx + 18, ty - 2, tx + 26, ty + 8], outline=(232, 190, 60),
              width=2)
    d.rectangle([tx + 8, ty + 18, tx + 14, ty + 24], fill=(200, 160, 40))
    d.ellipse([x + w - 30, y + 16, x + w - 18, y + 28], fill=(200, 220, 60))


def scene_f1(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(52, 52, 56))
    for dx in range(x + 6, x + w - 6, 18):
        d.line([(dx, y + h // 2 + 16), (dx + 10, y + h // 2 + 16)],
               fill=(240, 240, 230), width=3)
    fx, fy = x + w - 30, y + 10
    for r in range(3):
        for c in range(4):
            col = (0, 0, 0) if (r + c) % 2 == 0 else (255, 255, 255)
            d.rectangle([fx + c * 6, fy + r * 6, fx + c * 6 + 6,
                         fy + r * 6 + 6], fill=col)
    d.line([(fx, fy), (fx, fy + 34)], fill=(120, 90, 60), width=2)
    cx, cy = x + 12, y + h - 34
    d.polygon([(cx, cy + 10), (cx + 14, cy + 2), (cx + 44, cy),
               (cx + 62, cy + 6), (cx + 66, cy + 12), (cx, cy + 12)],
              fill=(200, 30, 30))
    d.rectangle([cx + 58, cy - 6, cx + 66, cy + 2], fill=(160, 20, 20))
    d.ellipse([cx + 12, cy + 8, cx + 26, cy + 22], fill=(20, 20, 20))
    d.ellipse([cx + 44, cy + 8, cx + 58, cy + 22], fill=(20, 20, 20))
    d.ellipse([cx + 16, cy + 12, cx + 22, cy + 18], fill=(90, 90, 90))
    d.ellipse([cx + 48, cy + 12, cx + 54, cy + 18], fill=(90, 90, 90))


def scene_school(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(206, 220, 230))
    d.polygon([(x, y + h - 20), (x + int(w * 0.42), y + 8),
               (x + int(w * 0.85), y + h - 20)], fill=(140, 132, 118))
    d.polygon([(x + int(w * 0.32), y + 22), (x + int(w * 0.42), y + 8),
               (x + int(w * 0.52), y + 22)], fill=(245, 245, 240))
    d.rectangle([x, y + h - 16, x + w, y + h], fill=(168, 158, 130))
    sx, sy = x + 18, y + h - 52
    d.rectangle([sx, sy, sx + 56, sy + 36], fill=(238, 226, 196))
    d.polygon([(sx - 4, sy), (sx + 28, sy - 16), (sx + 60, sy)],
              fill=(176, 60, 50))
    d.rectangle([sx + 8, sy + 14, sx + 18, sy + 24], fill=(70, 110, 160))
    d.rectangle([sx + 36, sy + 14, sx + 46, sy + 24], fill=(70, 110, 160))
    d.rectangle([sx + 24, sy + 20, sx + 32, sy + 36], fill=(120, 90, 60))


def scene_quake(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(40, 44, 54))
    for bx0, bh in [(6, 40), (24, 58), (44, 34), (64, 50), (84, 30)]:
        d.rectangle([x + bx0, y + h - 14 - bh, x + bx0 + 16, y + h - 14],
                    fill=(90, 96, 108))
    pts = []
    for i in range(0, w - 8, 4):
        px = x + 4 + i
        py = y + 30 + int(14 * math.sin(i * 0.9))
        pts.append((px, py))
    d.line(pts, fill=(230, 60, 50), width=2)
    d.rectangle([x, y + h - 10, x + w, y + h - 6], fill=(150, 140, 120))
    for px in range(x + 10, x + w - 8, 16):
        d.line([(px, y + h - 6), (px, y + h)], fill=(120, 110, 90), width=2)


def scene_capsule(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(16, 28, 56))
    for sx, sy in [(x + 10, y + 10), (x + 30, y + 18), (x + 70, y + 8),
                   (x + 92, y + 16), (x + 50, y + 26)]:
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=(230, 230, 200))
    d.polygon([(x + 8, y + h), (x + 34, y + h), (x + 52, y + 30)],
              fill=(240, 220, 140))
    d.polygon([(x + w - 8, y + h), (x + w - 34, y + h), (x + w - 52, y + 30)],
              fill=(240, 220, 140))
    cx = x + w // 2
    d.pieslice([cx - 30, y + 6, cx + 30, y + 52], 180, 360,
               fill=(240, 120, 40))
    d.line([(cx - 30, y + 29), (cx - 8, y + 58)], fill=(230, 230, 220),
           width=1)
    d.line([(cx + 30, y + 29), (cx + 8, y + 58)], fill=(230, 230, 220),
           width=1)
    d.line([(cx, y + 6), (cx, y + 58)], fill=(230, 230, 220), width=1)
    d.rounded_rectangle([cx - 14, y + 58, cx + 14, y + 76], radius=6,
                        fill=(226, 226, 220))
    d.rectangle([cx - 14, y + 66, cx + 14, y + 70], fill=(200, 60, 40))
    d.rectangle([x, y + h - 6, x + w, y + h], fill=(120, 104, 78))


def scene_ebola(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 222, 198))
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(190, 168, 128))
    tx, ty = x + 8, y + 22
    d.polygon([(tx, ty + 34), (tx + 20, ty), (tx + 52, ty + 34)],
              fill=(250, 250, 246))
    d.polygon([(tx, ty + 34), (tx + 20, ty), (tx + 52, ty + 34)],
              outline=(120, 116, 104))
    d.rectangle([tx + 22, ty + 20, tx + 30, ty + 34], fill=(90, 90, 84))
    fx = x + w - 22
    d.line([(fx, y + 8), (fx, y + 44)], fill=(90, 80, 60), width=2)
    d.rectangle([fx, y + 8, fx + 16, y + 20], fill=(255, 255, 255))
    d.rectangle([fx + 6, y + 10, fx + 10, y + 18], fill=(200, 30, 30))
    d.rectangle([fx + 2, y + 12, fx + 14, y + 16], fill=(200, 30, 30))
    px, py = x + 62, y + 34
    d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=(240, 244, 248))
    d.polygon([(px - 8, py + 6), (px + 8, py + 6), (px + 12, py + 34),
               (px - 12, py + 34)], fill=(240, 244, 248))
    d.rectangle([px - 8, py + 34, px - 4, py + 40], fill=(90, 110, 140))
    d.rectangle([px + 4, py + 34, px + 8, py + 40], fill=(90, 110, 140))


def scene_myanmar(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(222, 214, 188))
    jx, jy = x + 66, y + 12
    d.polygon([(jx, jy), (jx + 26, jy + 4), (jx, jy + 8)], fill=(60, 64, 70))
    d.polygon([(jx + 8, jy + 2), (jx + 16, jy - 4), (jx + 18, jy + 2)],
              fill=(60, 64, 70))
    for sx, sy, sr in [(x + 30, y + 18, 6), (x + 34, y + 30, 8),
                       (x + 28, y + 42, 10)]:
        d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(140, 136, 128))
    hx, hy = x + 14, y + h - 40
    d.rectangle([hx, hy, hx + 52, hy + 28], fill=(178, 138, 92))
    d.polygon([(hx - 4, hy), (hx + 26, hy - 14), (hx + 56, hy)],
              fill=(120, 88, 52))
    d.rectangle([hx + 8, hy + 10, hx + 18, hy + 20], fill=(60, 50, 40))
    d.rectangle([hx + 34, hy + 10, hx + 44, hy + 20], fill=(60, 50, 40))
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(150, 132, 96))


def scene_swiss(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(210, 224, 236))
    d.polygon([(x, y + h - 18), (x + 30, y + 26), (x + 62, y + h - 18)],
              fill=(150, 160, 175))
    d.polygon([(x + 52, y + h - 18), (x + 82, y + 16), (x + w, y + h - 18)],
              fill=(130, 142, 158))
    fx = x + 14
    d.line([(fx, y + 10), (fx, y + 52)], fill=(80, 80, 80), width=2)
    d.rectangle([fx + 2, y + 10, fx + 34, y + 38], fill=(210, 30, 30))
    d.rectangle([fx + 14, y + 14, fx + 20, y + 34], fill=(255, 255, 255))
    d.rectangle([fx + 8, y + 20, fx + 28, y + 28], fill=(255, 255, 255))
    bx, by = x + 62, y + h - 34
    d.rectangle([bx, by, bx + 32, by + 22], fill=(250, 250, 246))
    d.rectangle([bx, by, bx + 32, by + 22], outline=(90, 90, 90))
    d.line([(bx + 8, by + 14), (bx + 14, by + 20), (bx + 26, by + 2)],
           fill=(30, 140, 70), width=3)


# ---------------------------------------------------------------- map

MAP_PINS = [
    (150, 848, "1"), (182, 838, "2"), (228, 860, "3"), (294, 862, "4"),
    (244, 856, "5"), (166, 884, "6"), (276, 870, "7"), (168, 836, "8"),
    (296, 896, "9"), (52, 852, "10"), (282, 840, "11"), (300, 846, "12"),
]


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=NAVY)
    d.text((x + 8, y + 4), "WHERE IT HAPPENED", font=F("Bold", 10),
           fill=WHITE)
    # continents, rough shapes in the map window
    d.polygon([(28, 838), (70, 828), (96, 832), (92, 852), (66, 862),
               (40, 856), (26, 848)], fill=LAND)
    d.polygon([(78, 868), (96, 866), (100, 888), (88, 902), (74, 890),
               (70, 876)], fill=LAND)
    d.polygon([(152, 838), (172, 832), (180, 842), (168, 852),
               (152, 848)], fill=LAND)
    d.polygon([(152, 858), (178, 856), (186, 878), (172, 898), (156, 890),
               (148, 872)], fill=LAND)
    d.polygon([(186, 832), (300, 830), (312, 852), (292, 872), (252, 880),
               (216, 872), (192, 856)], fill=LAND)
    d.polygon([(272, 892), (300, 890), (306, 900), (280, 904), (268, 898)],
              fill=LAND)
    for px, py, n in MAP_PINS:
        d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=RED,
                  outline=WHITE, width=1)
        d.text((px, py - 5), n, font=F("Bold", 7), fill=WHITE, anchor="ma")
    leg = F("Regular", 7)
    d.text((x + 8, y + h - 26),
           "01 Madrid · 02 Kyiv · 03 Hormuz · 04 Taipei · 05 Kunar · 06 Kinshasa",
           font=leg, fill=WHITE)
    d.text((x + 8, y + h - 14),
           "07 Moe Bye · 08 Bern · 09 Melbourne · 10 Los Angeles · 11 Inner Mongolia · 12 Dongfeng",
           font=leg, fill=WHITE)


# ---------------------------------------------------------------- content

HEROES = [
    (scene_parliament, "01", "W EUROPE · MADRID",
     "Spain's right wins a majority",
     "PP 132, PSOE 116, Vox 52. PP plus Vox take 184 of 350 seats, past the "
     "176 majority; with UPN's 2 it is 186. Sánchez concedes and calls Feijóo.",
     "First right-wing majority since 2011. A new parliament sits on 23 December.",
     "REUTERS · ALJAZEERA", "CONFIRMED"),
    (scene_tanker, "02", "MIDDLE EAST · HORMUZ",
     "Mines hit 3 tankers in Hormuz",
     "The IRGC Navy says mines hit a tanker north of Khasab and a second east "
     "of the strait; a third blew up off Ghanam Island. CENTCOM sank an IRGC "
     "minelayer first.",
     "Oil's chokepoint: 4,000+ ships passed under US escort in recent months.",
     "REUTERS · AL JAZEERA · AP", "CLAIM"),
    (scene_kyiv, "03", "E EUROPE · KYIV",
     "Zelensky offers a ceasefire",
     "Ready to stop 'where we stand' on the front line — 'a very big "
     "compromise' — and go to diplomacy, Zelensky tells Al Jazeera. Russia "
     "sent 140 drones; 101 downed.",
     "The first time Kyiv has publicly offered to freeze the line. Moscow has not answered.",
     "AL JAZEERA · UKRAINSKA PRAVDA", "REPORTED"),
]

SMALLS = [
    (scene_taipei, "04", "E ASIA · TAIPEI · VOTE SAT",
     "Taiwan final: KMT 11, DPP 10",
     "Final count: KMT 11, DPP 10, independent 1 of 22. Chiang re-elected in "
     "Taipei; DPP doubles to 10. Nuclear vote passes 61.99%.",
     "FOCUS TAIWAN", "CONFIRMED", "KMT 11 · DPP 10"),
    (scene_tennis, "05", "W EUROPE · BOLOGNA",
     "Italy win the Davis Cup again",
     "Italy beat Spain 2–1 in Bologna. Musetti and Vavassori took the deciding "
     "doubles 6–2, 7–5 — a fourth straight title.",
     "AP", "CONFIRMED", "ITALY 2–1 SPAIN"),
    (scene_f1, "06", "MIDDLE EAST · LUSAIL",
     "Antonelli wins in Qatar",
     "Antonelli takes his 10th win of the season. Russell second, +31.4s, "
     "after debris cost him 10 seconds at his second stop.",
     "MOTORSPORT", "CONFIRMED", "10TH WIN"),
    (scene_school, "07", "S ASIA · KUNAR · SAT 28 NOV",
     "Blast kills 10 pupils in Kunar",
     "A mining explosives depot blew up beside Shagai school in Asadabad: "
     "10 pupils dead, 110 hurt. Negligence blamed.",
     "PAJHWOK", "REPORTED", "10 DEAD · 110 HURT"),
    (scene_quake, "08", "N AMERICA · LOS ANGELES · SAT 28 NOV",
     "M5.0 quake shakes Los Angeles",
     "Saturday 09:30 PT, 3.7 miles off Manhattan Beach; 100+ aftershocks, "
     "largest M4.5. Biggest since 2014; 15.8M people felt it.",
     "USGS", "CONFIRMED", "M5.0 · 100+ SHOCKS"),
    (scene_capsule, "09", "SPACE · INNER MONGOLIA",
     "Shenzhou-23 comes home",
     "Undocked 15:42 UTC, landed 21:21 UTC. Aboard: Zhang Zhiyuan, Lai "
     "Ka-ying, Hong Kong's first astronaut, and Ali, Pakistan's first.",
     "CGTN", "OFFICIAL", "3 ASTRONAUTS HOME"),
    (scene_ebola, "10", "AFRICA · KINSHASA",
     "Ebola deaths pass 6,000",
     "Deaths pass 6,000 in DR Congo's worst outbreak: 6,025 dead, 12,254 "
     "cases, fatality 49.2%. No approved vaccine for this strain.",
     "ALJAZEERA · AFP", "CONFIRMED", "6,025 DEAD · 49.2%"),
    (scene_myanmar, "11", "SE ASIA · MOE BYE · SAT 28 NOV",
     "Strike kills 21 at a wedding",
     "A strike on a wedding venue in Moe Bye killed 21, five of them "
     "children, and wounded 40+. The three-day bombing toll passes 60.",
     "AFP · REUTERS", "REPORTED", "21 DEAD · 40+ HURT"),
    (scene_swiss, "12", "W EUROPE · BERN",
     "Swiss back looser arms exports",
     "Arms-export easing passes 54.3%, sales to 36 partner states even in "
     "wartime. Fireworks ban passes 59.8%; VAT hike fails.",
     "SWISSINFO", "CONFIRMED", "ARMS 54% · BAN 60%"),
]

ALSO = [
    (13, "VICTORIA", "Coalition wins; Wilson to be premier"),
    (14, "KOHLU", "Gunmen kill 11 miners; drivers freed"),
    (15, "CYGNUS", "Cygnus XL lifts off Falcon 9; arrives Tue 1 Dec"),
    (16, "BONDI", "Bondi hero al-Ahmed gets the Cross of Valour"),
    (17, "LONDON", "Arsenal held 2–2 by Man City; VAR row"),
    (18, "TWICKENHAM", "France beat South Africa 40–34"),
    (19, "CRETE", "More than 1,000 migrants rescued off Crete"),
    (20, "TIRANA", "Second day of anti-Rama clashes; 30 hurt"),
    (21, "ROME", "Pope's Advent appeal for peace"),
    (22, "ZAPORIZHZHIA", "Woman killed, girl of 14 saved"),
    (23, "ODESA", "One dies in a tower-block fire"),
    (24, "MOLDOVA", "Pro-Russian region elects EU-backed leader"),
    (25, "ASTANA", "Snap council vote; turnout 36.55%"),
    (26, "JERUSALEM", "Netanyahu–Eisenkot: no deal"),
    (27, "GAZA", "Cabinet backs a pilot of a stability force"),
    (28, "GAZA", "MSF funerals for two watchmen killed"),
    (29, "KORDOFAN", "Drones kill 14; 8 in a market vehicle"),
    (30, "JEDDAH", "Houthis claim strike on Saudi Arabia"),
    (31, "RIYADH", "Pakistan confirms troops for Saudi Arabia"),
    (32, "RIYADH", "Saudi defences stop Houthi missiles"),
    (33, "OPEC+", "Output talks; 2027 quotas wait until June"),
    (34, "DHAKA", "Two die in a lockdown"),
    (35, "CHESS", "Gukesh–Sindarov: Game 4 drawn"),
    (36, "MANILA", "30 Filipinos found serving in the Russian army"),
    (37, "ECUADOR", "Votes for 5,749 local posts."),
    (38, "VENEZUELA", "13,000 play in a record marching band"),
    (39, "EL SALVADOR", "Bukele offers troops to fight Haiti gangs"),
    (40, "ARGENTINA", "Milei hails Spain's right."),
    (41, "WASHINGTON", "Trump calls Sánchez's loss “great”"),
    (42, "LOS ANGELES", "Beach Boys' Mike Love dies at 85"),
    (43, "CANADA", "With seven allies, urges a Palestinian vote"),
    (44, "GOMA", "Rebranded M23 steps up attacks."),
    (45, "USA", "50,000+ flights a day, Sun–Tue; busiest return"),
    (46, "TEHRAN", "Khamenei orders a spy agency overhaul"),
    (47, "JUBA", "South Sudan extends voter sign-up."),
]

NUMBERS = [
    ("184", "PP+VOX SEATS"), ("3", "TANKERS HIT"), ("101", "DRONES DOWNED"),
    ("6,025", "EBOLA DEATHS"), ("61.99%", "NUCLEAR YES"), ("2–1", "DAVIS CUP"),
]

PILLS = ["W EUROPE", "E EUROPE", "MIDDLE EAST", "S ASIA", "E ASIA",
         "SE ASIA", "CENTRAL ASIA", "AFRICA", "N AMERICA", "S AMERICA",
         "OCEANIA", "SPACE"]

TIMELINE = [
    ("OVERNIGHT", "140 drones launched; 101 downed"),
    ("MORNING", "IRGC: mines hit tankers in Hormuz"),
    ("15:42", "Shenzhou-23 undocks from Tiangong"),
    ("15:47", "Falcon 9 lifts Cygnus XL to the ISS"),
    ("EVENING", "Sánchez concedes in Madrid"),
    ("21:21", "Shenzhou-23 lands in Inner Mongolia"),
]

DATECHECK = [
    ("IN", "Reported Sunday, happened Saturday: Taiwan vote · Kunar blast · "
           "LA quake · Myanmar wedding strike · Victoria election · Ebola data"),
    ("LEFT OUT", "Not 29 Nov: Thursday's Hormuz blast (26 Nov) · Thanksgiving "
                 "parade (Thu 26 Nov) · Magway school strike (Thu 26 Nov)"),
    ("NOT YET", "OPEC+ 2027 quotas wait until June · Cygnus arrives Tue 1 Dec · "
                "Spain's new parliament sits 23 Dec"),
]


# ---------------------------------------------------------------- cards

def hero_card(d, x, y, w, h, scene_fn, num, kicker, title, body, why,
              source, badge_label):
    d.rectangle([x, y, x + w, y + h], fill=WHITE, outline=LINEC)
    scene_fn(d, x + 1, y + 1, w - 2, 118)
    ty = y + 123
    d.text((x + 8, ty), num, font=F("Bold", 10), fill=RED)
    d.text((x + 26, ty), kicker, font=F("Bold", 9), fill=INK)
    ty += 12
    d.text((x + 8, ty), title, font=F("Bold", 18), fill=INK)
    ty += 24
    for ln in fit_lines(body, F("Regular", 11), w - 16, 3):
        d.text((x + 8, ty), ln, font=F("Regular", 11), fill=INK)
        ty += 13
    ty += 3
    for ln in fit_lines("Why it matters: " + why, F("Italic", 10), w - 16, 2):
        d.text((x + 8, ty), ln, font=F("Italic", 10), fill=MUTED)
        ty += 12
    by = y + h - 14
    d.text((x + 8, by), source, font=F("Regular", 8), fill=GRAY)
    badge(d, x + w - 8, by - 2, badge_label, F("Bold", 8))


def small_card(d, x, y, w, h, scene_fn, num, kicker, title, body, source,
               badge_label, chip_text):
    d.rectangle([x, y, x + w, y + h], fill=WHITE, outline=LINEC)
    d.text((x + 6, y + 5), num, font=F("Bold", 9), fill=RED)
    d.text((x + 22, y + 5), kicker, font=F("Bold", 8), fill=INK)
    scene_fn(d, x + 6, y + 20, 104, 82)
    if chip_text:
        chip(d, x + 6, y + 20, chip_text, F("Bold", 7), INK, (250, 246, 236))
    tx = x + 116
    tw = w - 122
    ty = y + 20
    for ln in fit_lines(title, F("Bold", 13), tw, 2):
        d.text((tx, ty), ln, font=F("Bold", 13), fill=INK)
        ty += 16
    ty = y + 54
    for ln in fit_lines(body, F("Regular", 10), tw, 3):
        d.text((tx, ty), ln, font=F("Regular", 10), fill=INK)
        ty += 12
    by = y + h - 14
    d.text((x + 6, by), source, font=F("Regular", 8), fill=GRAY)
    badge(d, x + w - 8, by - 2, badge_label, F("Bold", 8))


def also_row(d, x, y, num, place, text, col_w):
    nf = F("Bold", 8)
    pf = F("Bold", 8)
    tf = F("Regular", 8)
    d.text((x, y), "%02d" % num, font=nf, fill=RED)
    d.text((x + 20, y), place, font=pf, fill=NAVY)
    tx = x + 20 + int(pf.getlength(place)) + 5
    d.text((tx, y), fit(text, tf, x + col_w - tx), font=tf, fill=INK)


# ---------------------------------------------------------------- build

def build():
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im)

    # top strip
    d.text((10, 6), "THE WORLD IN ONE DAY", font=F("Bold", 11), fill=INK)
    d.text((1014, 7),
           "47 DATED STORIES · 12 REGIONS · 13 DRAWN SCENES · DAY 333 OF 2026",
           font=F("Regular", 9), fill=INK, anchor="ra")
    d.line([(10, 21), (1014, 21)], fill=LINEC, width=1)

    # masthead
    d.text((512, 24), "Sunday 29 November 2026", font=F("Bold", 52), fill=INK,
           anchor="ma")

    # ticker
    d.text((512, 80),
           "SPAIN'S RIGHT WINS 184  ·  MINES HIT 3 TANKERS IN HORMUZ  ·  "
           "ZELENSKY OFFERS CEASEFIRE",
           font=F("Bold", 16), fill=RED, anchor="ma")
    d.line([(10, 100), (1014, 100)], fill=RED, width=1)

    # numbers bar
    d.rectangle([10, 104, 1014, 138], fill=NAVY)
    bounds = [10, 178, 346, 514, 682, 850, 1014]
    for i, (num, label) in enumerate(NUMBERS):
        cx = (bounds[i] + bounds[i + 1]) // 2
        d.text((cx, 107), num, font=F("Bold", 24), fill=WHITE, anchor="ma")
        d.text((cx, 129), label, font=F("Regular", 8), fill=(200, 210, 235),
               anchor="ma")
    for bx in bounds[1:-1]:
        d.line([(bx, 108), (bx, 134)], fill=(42, 74, 122), width=1)

    # heroes
    for i, hero in enumerate(HEROES):
        hero_card(d, 10 + i * 334, 142, 326, 240, *hero)

    # small rows
    for row in range(3):
        for col in range(3):
            small_card(d, 10 + col * 334, 386 + row * 124, 326, 120,
                       *SMALLS[row * 3 + col])

    # region pills
    for i, pill in enumerate(PILLS):
        px = 10 + i * 84
        d.rectangle([px, 759, px + 80, 775], outline=NAVY2, width=1)
        d.text((px + 40, 762), pill, font=F("Bold", 8), fill=NAVY,
               anchor="ma")

    # timeline
    d.text((10, 782), "SUNDAY IN UTC", font=F("Bold", 9), fill=INK)
    for i, (lab, txt) in enumerate(TIMELINE):
        tx = 88 + i * 152
        d.text((tx, 782), lab, font=F("Bold", 9), fill=RED)
        d.text((tx, 794), fit(txt, F("Regular", 9), 148),
               font=F("Regular", 9), fill=INK)

    # bottom: map + ALSO
    draw_map(d, 10, 810, 320, 128)
    d.rectangle([338, 810, 1014, 938], fill=(250, 246, 236), outline=LINEC)
    d.text((344, 814), "ALSO ON SUNDAY", font=F("Bold", 11), fill=INK)
    d.text((1008, 814), "13–47", font=F("Bold", 11), fill=INK, anchor="ra")
    d.line([(344, 828), (1008, 828)], fill=LINEC, width=1)
    for i, item in enumerate(ALSO):
        col = i // 12
        row = i % 12
        also_row(d, 344 + col * 222, 831 + row * 8.8, item[0], item[1],
                 item[2], 216)

    # date check
    d.rectangle([10, 942, 1014, 980], fill=(250, 246, 236), outline=LINEC)
    d.text((18, 946), "DATE CHECK", font=F("Bold", 10), fill=INK)
    d.text((18, 962), "IN · OUT · NEXT", font=F("Regular", 8), fill=GRAY)
    for i, (lab, txt) in enumerate(DATECHECK):
        ly = 946 + i * 11
        d.text((116, ly), lab, font=F("Bold", 9), fill=RED)
        lw = int(F("Bold", 9).getlength(lab)) + 6
        d.text((116 + lw, ly), fit(txt, F("Regular", 9), 1008 - (116 + lw)),
               font=F("Regular", 9), fill=INK)

    # footer
    d.text((10, 986),
           "OFFICIAL — from the body itself    CONFIRMED — two independent "
           "sources    REPORTED — one source or witness    CLAIM — asserted, "
           "not verified",
           font=F("Regular", 9), fill=INK)
    d.text((10, 1000),
           "Sources: Reuters · AP · AFP · Al Jazeera · NASA · Focus Taiwan · "
           "Dawn · USGS · CGTN · Swissinfo · Pajhwok · ABC · MSF · FIDE. "
           "All times UTC. Every story is dated 29 November 2026 unless the "
           "DATE CHECK says otherwise.",
           font=F("Regular", 8), fill=GRAY)

    out = os.path.join(HERE, "entry.png")
    im.save(out)
    return out


if __name__ == "__main__":
    print(build())
