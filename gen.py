#!/usr/bin/env python3
"""news-image-20261129 v4 — THE WORLD IN ONE DAY, Sunday 29 November 2026.
Fresh code, written in-session. No v1/v2/v3 code read or reused.
Deterministic: no clock, no network, no randomness. PIL + system Liberation Serif.
Ponytail: one file, data-driven, no extra abstraction; asserts are the test.
"""
import hashlib
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAPER = (248, 244, 232)
INK = (20, 20, 20)
RED = (176, 30, 36)
NAVY = (28, 47, 74)
NIGHT = (16, 28, 51)
BLUE = (47, 111, 178)
PSOE = (192, 57, 43)
VOXG = (61, 139, 79)
GREY = (154, 154, 154)
SEA = (43, 90, 120)
SAND = (233, 220, 187)
LAND = (227, 211, 168)
LANDLINE = (138, 122, 77)
GOLD = (201, 162, 39)

SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SERIFB = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIFI = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"


def F(sz, b=False, i=False):
    return ImageFont.truetype(SERIFB if b else SERIFI if i else SERIF, int(sz))


def tw(d, s, f):
    return d.textlength(s, font=f)


def fit(d, s, f0, maxw):
    """Shrink font until the text fits; returns (font, text)."""
    sz = f0.size
    f = f0
    while tw(d, s, f) > maxw and sz > 6:
        sz -= 1
        f = ImageFont.truetype(f.path, sz)
    return f


def wrap(d, s, f, maxw):
    lines, cur = [], ""
    for w in s.split(" "):
        t = (cur + " " + w).strip()
        if tw(d, t, f) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def lines(d, s, f, maxw, maxn):
    """Wrap to at most maxn lines; ellipsis-truncate the last line if needed."""
    ls = wrap(d, s, f, maxw)
    if len(ls) <= maxn:
        return ls
    ls = ls[:maxn]
    while ls and tw(d, ls[-1] + " ...", f) > maxw:
        ls[-1] = ls[-1][:-1].rstrip()
    ls[-1] = ls[-1] + " ..."
    return ls


def chip(d, x, y, s, fill=RED, fs=10):
    f = F(fs, True)
    w = int(tw(d, s, f)) + 12
    d.rounded_rectangle([x, y, x + w, y + 15], radius=7, fill=fill)
    d.text((x + 6, y + 2), s, font=f, fill=(255, 255, 255))
    return w


def kicker(d, x, y, s):
    d.text((x, y), s, font=F(10, True), fill=RED)


# ---- data: every figure re-verified by browser.search on 2026-11-30 ----
NUMBERS = [
    ("184", "PP+VOX SEATS \u00b7 176 NEEDED"),
    ("140", "DRONES LAUNCHED"),
    ("101", "DOWNED"),
    ("6,025", "EBOLA DEATHS"),
    ("79.5%", "SPAIN TURNOUT"),
    ("7,434,677", "TAIWAN YES VOTES"),
    ("1,720", "KILLED IN GAZA SINCE CEASEFIRE"),
]
REGIONS = [
    ("EUROPE", 13), ("MIDDLE EAST", 10), ("ASIA", 12), ("N. AMERICA", 7),
    ("AFRICA", 4), ("S. AMERICA", 3), ("OCEANIA", 2), ("MARKETS", 1),
]
TICKER = ("SPAIN VOTES RIGHT \u2014 PP+VOX 184  \u00b7  MINES HIT 3 TANKERS IN HORMUZ  \u00b7  "
          "KYIV: 140 DRONES, 101 DOWNED  \u00b7  TAIWAN VOTES TO KEEP NUCLEAR POWER")
TIMELINE = ("OVERNIGHT 140 drones; 101 downed  \u00b7  MORNING Mines hit tankers in Hormuz  \u00b7  "
            "15:42 Shenzhou-23 undocks  \u00b7  15:47 Falcon 9 lifts Cygnus XL  \u00b7  "
            "EVENING S\u00e1nchez concedes  \u00b7  21:21 Shenzhou-23 lands")
HEROES = [
    dict(num="01", place="MADRID \u2014 ELECTION", scene="parliament",
         head="Spain turns right",
         deck="PP 132, Vox 52 \u2014 a majority of 184; S\u00e1nchez concedes after 8 years"),
    dict(num="02", place="STRAIT OF HORMUZ", scene="tanker",
         head="Mines in the Strait",
         deck="IRGC claims 3 tankers hit; a supertanker carrying 2M barrels ablaze"),
    dict(num="03", place="KYIV \u2014 WAR", scene="kyiv",
         head="Kyiv holds the line",
         deck="Zelensky: stop where we are \u2014 \u201ca very big compromise\u201d"),
]
SMALL = [
    dict(num="04", place="TAIPEI", scene="taipei", chip="61.99% YES",
         head="Taiwan keeps nuclear power", sub="7,434,677 yes \u00b7 KMT 11, DPP 10"),
    dict(num="05", place="BOLOGNA", scene="davis", chip="2\u20131",
         head="Italy take Davis Cup again", sub="4th straight title \u00b7 17 ties in a row"),
    dict(num="06", place="LUSAIL", scene="qatar", chip="10TH WIN",
         head="Antonelli wins in Qatar", sub="+31.476s \u00b7 Verstappen 4th"),
    dict(num="07", place="KUNAR", scene="kunar", chip="10 DEAD \u00b7 110 HURT",
         head="Blast at explosives depot", sub="Mostly children \u00b7 Asadabad, Sat"),
    dict(num="08", place="LOS ANGELES", scene="la", chip="M5.0",
         head="Quake shakes Los Angeles", sub="15.8M felt it \u00b7 100+ aftershocks"),
    dict(num="09", place="INNER MONGOLIA", scene="shenzhou", chip="21:21 UTC",
         head="Shenzhou-23 comes home", sub="HK\u2019s first astronaut aboard"),
    dict(num="10", place="EASTERN DRC", scene="ebola", chip="6,025 DEAD",
         head="Ebola\u2019s worst outbreak", sub="12,254 cases \u00b7 49.2% fatal"),
    dict(num="11", place="MOE BYE", scene="myanmar", chip="21 DEAD",
         head="Wedding venue bombed", sub="5 children among dead \u00b7 40+ hurt"),
    dict(num="12", place="BERN", scene="swiss", chip="54.3% YES",
         head="Swiss ease arms exports", sub="Fireworks ban passes 59.8%"),
]
ALSO = [
    ("VICTORIA", "Coalition wins; Wilson to be premier"),
    ("KOHLU", "Gunmen kill 11 miners; drivers freed"),
    ("CYGNUS", "Cygnus XL lifts off Falcon 9; arrives Tue 1 Dec"),
    ("BONDI", "Bondi hero al-Ahmed gets the Cross of Valour"),
    ("LONDON", "Arsenal held 2\u20132 by Man City; VAR row"),
    ("TWICKENHAM", "France beat South Africa 40\u201334"),
    ("CRETE", "More than 1,000 migrants rescued off Crete"),
    ("TIRANA", "Anti-Rama clashes; 30 hurt"),
    ("ROME", "Pope Leo XIV: \u201cconcrete steps toward peace\u201d"),
    ("ZAPORIZHZHIA", "Woman killed, girl of 14 saved"),
    ("ODESA", "Elderly woman dies; 4th\u20135th floors burn"),
    ("MOLDOVA", "Pro-Russian region elects EU-backed leader, 58.7%"),
    ("ASTANA", "Snap council vote; turnout 58.55%"),
    ("JERUSALEM", "Netanyahu\u2013Eisenkot: no deal"),
    ("GAZA", "Cabinet backs a pilot of a stability force"),
    ("GAZA", "MSF clinic strike kills two watchmen"),
    ("KORDOFAN", "Drones kill 14; 8 in a market vehicle"),
    ("JEDDAH", "Houthis claim Jeddah port + 2 gas plants hit"),
    ("RIYADH", "Pakistan confirms troops for Saudi Arabia"),
    ("RIYADH", "Coalition shoots down 3 missiles + a drone"),
    ("OPEC+", "Output talks; 2027 quotas wait until June"),
    ("DHAKA", "Two die as Awami League lockdown begins"),
    ("CHESS", "Gukesh\u2013Sindarov: Game 4 drawn; 2\u20132"),
    ("MANILA", "30 Filipinos tricked into Russian army training"),
    ("ECUADOR", "5,749 local offices on the ballot"),
    ("VENEZUELA", "13,919 in a record band; beats Japan\u2019s 12,269"),
    ("EL SALVADOR", "2 troops killed in Haiti; 2,500 in, a month, no gains"),
    ("ARGENTINA", "Milei hails Spain\u2019s right"),
    ("WASHINGTON", "Trump calls S\u00e1nchez\u2019s loss \u201cgreat\u201d"),
    ("LOS ANGELES", "Beach Boys\u2019 Mike Love dies at 85"),
    ("CANADA", "8 nations demand Palestinian votes by March 2027"),
    ("GOMA", "FRN, ex-M23, led by Kabila, pushes on; 8.2M displaced"),
    ("USA", "50,000+ flights a day, Sun\u2013Tue; busiest in 16 years"),
    ("TEHRAN", "Non-clerics may now run the spy ministry; 211\u201326"),
    ("JUBA", "1.3M signed up; voter sign-up extended to Dec 5"),
    ("VIETNAM", "Floods submerge 5,536 homes in central provinces"),
    ("MANILA", "PAL jet\u2019s tires burst; runway shut 6 hours, 15 flights hit"),
    ("TOBELO", "M5.4 quake 170 km off Tobelo"),
    ("NARATHIWAT", "Gunmen shoot up ranger base; 4 hurt, incl. boy of 8"),
    ("BITCOIN", "Closes near $60,000, +1.1%; 8th straight losing week"),
]
PINS = [  # (lon, lat, dx, dy): badge offset px; leaders drawn for offset pins
    (-3.7, 40.4, -20, 16), (56.5, 26.5, 16, 16), (30.5, 50.4, 18, -14),
    (121.5, 25.0, 0, 0), (11.3, 44.5, 4, 20), (51.5, 25.4, -18, -12),
    (71.0, 34.9, 0, 0), (-118.2, 34.0, 0, 0), (100.9, 41.6, 0, 0),
    (29.0, -2.0, 0, 0), (97.0, 19.7, 0, 0), (7.4, 46.9, -18, -16),
]
DATECHECK = [
    ("IN", "Sat 28 Nov, dated in place: Taiwan votes \u00b7 Kunar blast \u00b7 LA quake \u00b7 "
           "Mike Love dies \u00b7 Victoria wins \u00b7 Chess Game 4"),
    ("LEFT OUT", "Sun 30 Nov and later: Spain coalition talks \u00b7 ISF enters Gaza \u00b7 "
                 "Cygnus XL arrives Tue 1 Dec"),
    ("NOT YET", "Taiwan CEC formal result 4 Dec \u00b7 Spain parliament convenes 23 Dec \u00b7 "
                "S. Sudan polls 11 Feb 2027"),
]


# ---- scenes: all hand-drawn vectors, no images ----
def scene_parliament(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(233, 226, 205))
    cx, cy = x + w // 2, y + h - 6
    cols = [BLUE] * 132 + [PSOE] * 116 + [VOXG] * 52 + [GREY] * 50
    import math
    for i, c in enumerate(cols):
        row, k = divmod(i, 70)
        ang = math.pi * (0.07 + 0.86 * (k / 69.0))
        r = 148 - row * 9
        px = cx + r * math.cos(ang)
        py = cy - r * math.sin(ang)
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=c)
    f = fit(d, "184", F(46, True), w - 20)
    d.text((cx, y + h - 78), "184", font=f, fill=NAVY, anchor="ma")
    d.text((cx, y + h - 30), "PP + VOX  \u00b7  176 NEEDED", font=F(10, True),
           fill=INK, anchor="ma")


def scene_tanker(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h * 0.62], fill=(242, 221, 192))
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=SEA)
    # smoke columns
    for sx, sy, sr in [(0.30, 0.10, 13), (0.34, 0.22, 10), (0.62, 0.08, 14),
                       (0.66, 0.20, 11), (0.48, 0.16, 9)]:
        d.ellipse([x + w * sx - sr, y + h * sy - sr, x + w * sx + sr,
                   y + h * sy + sr], fill=(120, 120, 118))
    # hull + bridge
    d.polygon([(x + 8, y + h * 0.62), (x + w - 8, y + h * 0.62),
               (x + w - 26, y + h * 0.80), (x + 26, y + h * 0.80)], fill=(30, 30, 34))
    d.rectangle([x + w * 0.68, y + h * 0.42, x + w * 0.82, y + h * 0.62], fill=(240, 240, 235))
    d.line([x + w * 0.70, y + h * 0.48, x + w * 0.80, y + h * 0.48],
           fill=(60, 60, 60), width=2)
    d.line([x + w * 0.70, y + h * 0.55, x + w * 0.80, y + h * 0.55],
           fill=(60, 60, 60), width=2)
    # flames: three layered tongues, taller than v3
    for fx, fh in [(0.24, 78), (0.42, 96), (0.58, 70)]:
        bx = x + w * fx
        by = y + h * 0.62
        d.polygon([(bx - 20, by), (bx - 6, by - fh * 0.7), (bx, by - fh),
                   (bx + 6, by - fh * 0.7), (bx + 20, by)], fill=(226, 94, 20))
        d.polygon([(bx - 12, by), (bx - 4, by - fh * 0.55), (bx, by - fh * 0.78),
                   (bx + 4, by - fh * 0.55), (bx + 12, by)], fill=(245, 196, 40))
        d.polygon([(bx - 6, by), (bx - 2, by - fh * 0.4), (bx, by - fh * 0.55),
                   (bx + 2, by - fh * 0.4), (bx + 6, by)], fill=(255, 244, 180))
    # white waterline + MINE? tag
    for i in range(9):
        d.line([x + 14 + i * 34, y + h * 0.86, x + 34 + i * 34, y + h * 0.86],
               fill=(255, 255, 255), width=2)
    d.text((x + 12, y + h * 0.66), "MINE?", font=F(11, True), fill=(255, 255, 255))


def scene_kyiv(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=NIGHT)
    # skyline with lit windows (deterministic pattern)
    bx = x
    for i, (bw, bh) in enumerate([(34, 52), (26, 70), (40, 44), (30, 62),
                                  (36, 50), (28, 74), (34, 46)]):
        d.rectangle([bx, y + h - 26 - bh, bx + bw, y + h - 26], fill=(8, 14, 28))
        for wy in range(3):
            for wx in range(3):
                if (i + wx + wy) % 3 == 0:
                    d.rectangle([bx + 5 + wx * 9, y + h - 20 - bh + wy * 12,
                                 bx + 8 + wx * 9, y + h - 17 - bh + wy * 12],
                                fill=(245, 200, 90))
        bx += bw + 6
    # missile trails + bursts
    for tx, ty, tl in [(0.15, 0.30, 60), (0.38, 0.18, 74), (0.60, 0.28, 56),
                       (0.80, 0.14, 66), (0.92, 0.34, 44)]:
        d.arc([x + w * tx - tl, y + h * ty - tl // 2, x + w * tx + tl,
               y + h * ty + tl // 2], start=200, end=340, fill=(255, 255, 255), width=2)
        d.ellipse([x + w * tx - 3, y + h * ty - 3, x + w * tx + 3, y + h * ty + 3],
                  fill=(255, 240, 180))
    for ex, ey in [(0.30, 0.42), (0.72, 0.36)]:
        d.ellipse([x + w * ex - 9, y + h * ey - 9, x + w * ex + 9, y + h * ey + 9],
                  fill=(226, 94, 20))
        d.ellipse([x + w * ex - 4, y + h * ey - 4, x + w * ex + 4, y + h * ey + 4],
                  fill=(255, 220, 120))
    # data bar
    d.rectangle([x, y + h - 26, x + w * 0.58, y + h], fill=RED)
    d.rectangle([x + w * 0.58, y + h - 26, x + w, y + h], fill=(36, 110, 90))
    d.text((x + 8, y + h - 22), "140 LAUNCHED", font=F(12, True), fill=(255, 255, 255))
    d.text((x + w * 0.58 + 8, y + h - 22), "101 DOWNED", font=F(12, True),
           fill=(255, 255, 255))


def scene_taipei(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 217, 176))
    for i in range(5):  # tapering tower
        ww = 26 - i * 4
        d.rectangle([x + w // 2 - ww // 2, y + 8 + i * 9, x + w // 2 + ww // 2,
                     y + 16 + i * 9], fill=(52, 52, 58))
    d.polygon([(x + w // 2 - 3, y + 8), (x + w // 2 + 3, y + 8),
               (x + w // 2, y)], fill=(52, 52, 58))
    d.rectangle([x + w - 30, y + h - 18, x + w - 8, y + h - 4], fill=(250, 250, 245))
    d.rectangle([x + w - 26, y + h - 22, x + w - 12, y + h - 18], fill=(250, 250, 245))
    d.line([x + w - 24, y + h - 15, x + w - 14, y + h - 15], fill=RED, width=2)


def scene_davis(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(74, 124, 89))
    d.line([x, y + h // 2, x + w, y + h // 2], fill=(255, 255, 255), width=2)
    d.line([x + w // 2, y, x + w // 2, y + h], fill=(255, 255, 255), width=1)
    d.rectangle([x + 8, y + h - 26, x + 30, y + h - 6], fill=GOLD)  # trophy cup
    d.polygon([(x + 12, y + h - 26), (x + 26, y + h - 26), (x + 23, y + h - 14),
               (x + 15, y + h - 14)], fill=GOLD)
    d.rectangle([x + 17, y + h - 14, x + 21, y + h - 8], fill=GOLD)
    d.ellipse([x + w - 22, y + 8, x + w - 12, y + 18], fill=(240, 240, 230))


def scene_qatar(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(24, 24, 30))
    for fx in (0.2, 0.5, 0.8):  # floodlights
        d.ellipse([x + w * fx - 2, y + 6, x + w * fx + 2, y + 10],
                  fill=(240, 240, 220))
    d.polygon([(x, y + 28), (x + w, y + 24), (x + w, y + 34), (x, y + 38)],
              fill=(70, 70, 76))
    d.line([x + 6, y + 33, x + w - 6, y + 29], fill=(255, 255, 255), width=1)
    cx = x + w // 2
    d.rectangle([cx - 14, y + 20, cx + 14, y + 30], fill=(200, 30, 40))
    d.ellipse([cx - 11, y + 30, cx - 5, y + 36], fill=(20, 20, 20))
    d.ellipse([cx + 5, y + 30, cx + 11, y + 36], fill=(20, 20, 20))
    for i in range(2):  # checkered flag
        for j in range(2):
            d.rectangle([x + w - 22 + i * 8, y + 6 + j * 8, x + w - 14 + i * 8,
                         y + 14 + j * 8], fill=(255, 255, 255) if (i + j) % 2 else (10, 10, 10))


def scene_kunar(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(216, 206, 188))
    d.polygon([(x, y + h), (x + w * 0.42, y + 6), (x + w * 0.85, y + h)],
              fill=(120, 100, 80))
    d.polygon([(x + w * 0.36, y + 16), (x + w * 0.42, y + 6), (x + w * 0.48, y + 16)],
              fill=(250, 250, 245))
    d.rectangle([x + 10, y + h - 22, x + 34, y + h - 6], fill=(150, 110, 70))
    d.polygon([(x + 8, y + h - 22), (x + 22, y + h - 32), (x + 36, y + h - 22)],
              fill=(120, 80, 50))
    d.rectangle([x + w - 20, y + 6, x + w - 16, y + 22], fill=(120, 120, 120))
    d.rectangle([x + w - 24, y + 8, x + w - 12, y + 12], fill=(200, 40, 40))


def scene_la(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(223, 232, 238))
    pts = [(x + 4 + i * 7, y + h // 2 + ((i * 7) % 13 - 6) * (3 if i % 3 else 1))
           for i in range(12)]
    d.line(pts, fill=(30, 40, 60), width=2)
    d.ellipse([x + w - 22, y + 6, x + w - 10, y + 18], fill=(240, 180, 60))
    d.line([x + 6, y + h - 14, x + w - 6, y + h - 14], fill=(120, 90, 60), width=3)
    for px in (14, 30, 46):
        d.line([x + px, y + h - 14, x + px, y + h - 6], fill=(120, 90, 60), width=2)


def scene_shenzhou(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(207, 224, 234))
    d.pieslice([x + w // 2 - 24, y + 4, x + w // 2 + 24, y + 34], start=180, end=360,
               fill=(226, 94, 20))
    d.line([x + w // 2 - 20, y + 20, x + w // 2 - 6, y + 40], fill=(80, 80, 80), width=1)
    d.line([x + w // 2 + 20, y + 20, x + w // 2 + 6, y + 40], fill=(80, 80, 80), width=1)
    d.line([x + w // 2, y + 20, x + w // 2, y + 40], fill=(80, 80, 80), width=1)
    d.rounded_rectangle([x + w // 2 - 8, y + 40, x + w // 2 + 8, y + 54],
                        radius=3, fill=(90, 90, 95))
    d.line([x, y + h - 6, x + w, y + h - 6], fill=(150, 130, 100), width=2)


def scene_ebola(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(226, 214, 182))
    d.polygon([(x + 8, y + h - 8), (x + 30, y + 16), (x + 52, y + h - 8)],
              fill=(250, 248, 240))
    d.line([x + 52, y + 16, x + 52, y + h - 8], fill=(120, 120, 120), width=1)
    d.rectangle([x + 52, y + 4, x + 66, y + 14], fill=(200, 40, 40))
    d.rectangle([x + 57, y + 6, x + 61, y + 12], fill=(255, 255, 255))
    d.ellipse([x + w - 26, y + 22, x + w - 16, y + 32], fill=(250, 250, 245))
    d.rectangle([x + w - 26, y + 32, x + w - 16, y + h - 10], fill=(250, 250, 245))


def scene_myanmar(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 226, 198))
    for hx in (8, 34, 60):
        d.polygon([(x + hx, y + h - 14), (x + hx + 11, y + h - 30),
                   (x + hx + 22, y + h - 14)], fill=(140, 100, 60))
    for sx, sy, sr in [(0.78, 0.30, 7), (0.84, 0.20, 6), (0.72, 0.42, 5)]:
        d.ellipse([x + w * sx - sr, y + h * sy - sr, x + w * sx + sr,
                   y + h * sy + sr], fill=(110, 110, 108))
    d.polygon([(x + 8, y + 8), (x + 28, y + 12), (x + 8, y + 16)],
              fill=(40, 40, 44))


def scene_swiss(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(200, 16, 46))
    d.rectangle([x + w // 2 - 5, y + 8, x + w // 2 + 5, y + 38], fill=(255, 255, 255))
    d.rectangle([x + w // 2 - 15, y + 18, x + w // 2 + 15, y + 28], fill=(255, 255, 255))
    d.rectangle([x + w - 30, y + h - 18, x + w - 8, y + h - 4], fill=(250, 250, 245))
    d.rectangle([x + w - 26, y + h - 22, x + w - 12, y + h - 18], fill=(250, 250, 245))


SCENES = {"parliament": scene_parliament, "tanker": scene_tanker, "kyiv": scene_kyiv,
          "taipei": scene_taipei, "davis": scene_davis, "qatar": scene_qatar,
          "kunar": scene_kunar, "la": scene_la, "shenzhou": scene_shenzhou,
          "ebola": scene_ebola, "myanmar": scene_myanmar, "swiss": scene_swiss}

CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 70), (-75, 62),
     (-65, 60), (-55, 47), (-70, 42), (-75, 35), (-80, 25), (-90, 21), (-97, 16),
     (-105, 20), (-115, 28), (-125, 40), (-125, 49), (-140, 60), (-155, 58), (-165, 60)],
    [(-80, 10), (-75, 5), (-60, 0), (-50, -5), (-40, -10), (-35, -20), (-45, -28),
     (-55, -35), (-65, -40), (-70, -50), (-73, -40), (-70, -20), (-77, -12), (-80, -3)],
    [(-10, 36), (-9, 43), (-2, 48), (-5, 50), (0, 51), (5, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (23, 58), (28, 60), (30, 62), (30, 70), (20, 70), (15, 68),
     (10, 64), (5, 60), (8, 55), (12, 54), (18, 50), (23, 45), (28, 44), (30, 41),
     (26, 38), (23, 36), (19, 40), (15, 44), (12, 44), (8, 44), (3, 42), (0, 38),
     (-2, 37), (-6, 36)],
    [(-17, 15), (-10, 5), (-5, 5), (0, 6), (6, 4), (9, 4), (12, -2), (13, -8),
     (12, -17), (16, -25), (20, -30), (25, -34), (30, -28), (35, -22), (40, -15),
     (42, -10), (46, -5), (51, 0), (48, 11), (43, 12), (38, 18), (35, 22), (32, 31),
     (25, 32), (20, 32), (15, 32), (10, 37), (5, 37), (0, 36), (-6, 35),
     (-10, 31), (-15, 27), (-17, 21)],
    [(28, 36), (35, 38), (42, 41), (48, 44), (55, 46), (62, 46), (70, 45), (78, 43),
     (85, 40), (92, 38), (100, 40), (108, 42), (116, 44), (124, 46), (132, 48),
     (140, 50), (148, 54), (156, 58), (162, 56), (158, 50), (152, 44), (146, 38),
     (141, 33), (136, 28), (131, 23), (127, 18), (123, 13), (119, 8), (115, 4),
     (111, 0), (107, -4), (112, -8), (118, -10), (124, -11), (130, -10),
     (126, -8), (120, -8), (114, -6), (108, -4), (103, 0), (100, 6), (97, 12),
     (94, 17), (91, 22), (88, 22), (85, 19), (82, 16), (80, 12), (77, 8),
     (76, 10), (74, 16), (72, 20), (70, 22), (67, 25), (63, 25), (59, 23),
     (56, 20), (54, 17), (52, 15), (50, 14), (48, 14), (45, 13), (43, 12),
     (41, 16), (39, 21), (38, 25), (36, 28), (35, 29), (33, 32), (30, 36)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (125, -32), (130, -32),
     (135, -35), (140, -38), (145, -38), (150, -37), (153, -32), (153, -27),
     (150, -22), (146, -19), (142, -15), (142, -11), (137, -12), (135, -15),
     (132, -12), (130, -13), (126, -14), (122, -17), (118, -20)],
]


def scene_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(239, 232, 210))
    X = lambda lon: x + (lon + 170) / 360 * w
    Y = lambda lat: y + (84 - lat) / 142 * h
    for poly in CONTINENTS:
        d.polygon([(X(lon), Y(lat)) for lon, lat in poly], fill=LAND,
                  outline=LANDLINE)
    for i, (lon, lat, dx, dy) in enumerate(PINS, 1):
        px, py = X(lon), Y(lat)
        bx, by = px + dx, py + dy
        if dx or dy:
            d.line([px, py, bx, by], fill=RED, width=1)
            d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=RED)
        d.ellipse([bx - 8, by - 8, bx + 8, by + 8], fill=RED, outline=(255, 255, 255))
        d.text((bx, by - 1), str(i), font=F(8, True), fill=(255, 255, 255), anchor="mm")


# ---- layout ----
def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 4], fill=RED)

    # masthead
    title = "THE WORLD IN ONE DAY"
    f = fit(d, title, F(34, True), 900)
    d.text((W // 2, 12), title, font=f, fill=INK, anchor="ma")
    d.text((12, 50), "SUNDAY 29 NOVEMBER 2026", font=F(11, True), fill=INK)
    counts = "52 DATED STORIES \u00b7 8 REGIONS \u00b7 13 DRAWN SCENES \u00b7 7 KEY NUMBERS"
    d.text((1012, 50), counts, font=F(10, True), fill=NAVY, anchor="ra")
    d.line([12, 64, 1012, 64], fill=INK, width=1)

    # ticker
    d.rectangle([12, 68, 1012, 90], fill=RED)
    f = fit(d, TICKER, F(13, True), 984)
    d.text((512, 73), TICKER, font=f, fill=(255, 255, 255), anchor="ma")

    # numbers bar: 7 fields
    colw = 1000 / 7
    for i, (big, label) in enumerate(NUMBERS):
        cx = 12 + colw * (i + 0.5)
        if i:
            d.line([12 + colw * i, 96, 12 + colw * i, 134], fill=(210, 200, 180), width=1)
        f = fit(d, big, F(22, True), colw - 8)
        d.text((cx, 95), big, font=f, fill=INK, anchor="ma")
        for j, ln in enumerate(lines(d, label, F(9, True), colw - 8, 2)):
            d.text((cx, 120 + j * 10), ln, font=F(9, True), fill=(90, 80, 60), anchor="ma")

    # region bar: 8 groups, counts in red
    segs = []
    for name, n in REGIONS:
        segs.append((name + " ", NAVY, True))
        segs.append((str(n), RED, True))
        segs.append(("   \u00b7   ", INK, False))
    segs.pop()
    total = sum(tw(d, s, F(11, b)) for s, _, b in segs)
    x = (W - total) // 2
    for s, col, b in segs:
        d.text((x, 142), s, font=F(11, b), fill=col)
        x += tw(d, s, F(11, b))

    # heroes: 3 cards, 168px scenes
    for i, hh in enumerate(HEROES):
        x = 12 + i * 337
        d.rectangle([x, 164, x + 325, 388], outline=(200, 190, 170), width=1)
        kicker(d, x + 8, 170, hh["num"] + " \u00b7 " + hh["place"])
        SCENES[hh["scene"]](d, x + 8, 186, 309, 168)
        d.text((x + 8, 356), hh["head"], font=fit(d, hh["head"], F(16, True), 309),
               fill=INK)
        d.text((x + 8, 374), hh["deck"], font=fit(d, hh["deck"], F(10), 309),
               fill=(60, 60, 60))

    # small cards: 3x3, mini scene + chip + text
    for i, s in enumerate(SMALL):
        r, c = divmod(i, 3)
        x = 12 + c * 337
        y = 394 + r * 70
        d.rectangle([x, y, x + 325, y + 64], outline=(200, 190, 170), width=1)
        SCENES[s["scene"]](d, x + 1, y + 1, 92, 46)
        chip(d, x + 1, y + 49, s["chip"], fill=NAVY, fs=8)
        kicker(d, x + 100, y + 3, s["num"] + " \u00b7 " + s["place"])
        for j, ln in enumerate(lines(d, s["head"], F(12, True), 217, 2)):
            d.text((x + 100, y + 15 + j * 14), ln, font=F(12, True), fill=INK)
        d.text((x + 100, y + 47), s["sub"],
               font=fit(d, s["sub"], F(10), 217), fill=(60, 60, 60))

    # timeline strip
    d.rectangle([12, 604, 1012, 628], fill=NAVY)
    f = fit(d, TIMELINE, F(11, True), 984)
    d.text((512, 609), TIMELINE, font=f, fill=(255, 255, 255), anchor="ma")

    # map (light parchment land, red pins) + DATE CHECK
    scene_map(d, 12, 634, 330, 190)
    d.text((12, 828), "PINS = PICTURES 01\u201312", font=F(9, True), fill=NAVY)
    d.rectangle([12, 844, 342, 988], outline=NAVY, width=2)
    d.text((20, 850), "DATE CHECK \u2014 SUNDAY 29 NOVEMBER 2026", font=F(11, True),
           fill=NAVY)
    for j, (lab, txt) in enumerate(DATECHECK):
        y0 = 872 + j * 38
        d.text((20, y0), lab, font=F(10, True), fill=RED)
        for k, ln in enumerate(lines(d, txt, F(10), 306, 2)):
            d.text((20, y0 + 13 + k * 12), ln, font=F(10), fill=INK)

    # ALSO 13-52, 3 columns
    d.text((354, 634), "ALSO ON SUNDAY \u2014 13 TO 52", font=F(13, True), fill=INK)
    d.line([354, 654, 1012, 654], fill=INK, width=1)
    colx = [354, 577, 800]
    coln = [14, 13, 13]
    idx = 0
    for ci, n in enumerate(coln):
        for k in range(n):
            place, text = ALSO[idx]
            num = 13 + idx
            idx += 1
            iy = 660 + k * 24
            cx = colx[ci]
            prefix = "%d %s \u2014 " % (num, place)
            full = prefix + text
            ls = wrap(d, full, F(10), 204)[:2]
            d.text((cx, iy), prefix, font=F(10, True), fill=INK)
            rest = ls[0][len(prefix):] if ls and ls[0].startswith(prefix) else ""
            d.text((cx + tw(d, prefix, F(10, True)), iy), rest, font=F(10), fill=INK)
            if len(ls) > 1:
                d.text((cx, iy + 12), ls[1], font=F(10), fill=INK)

    # footer: legend shapes + sources note
    items = [(RED, "sq", "OFFICIAL"), (NAVY, "ci", "CONFIRMED"),
             (GOLD, "di", "REPORTED"), (INK, "ho", "CLAIMED")]
    note = "All figures checked against wire reporting, 30 Nov 2026"
    fw = F(9, True)
    total = sum(14 + tw(d, lab, fw) + 16 for _, _, lab in items) + tw(d, note, F(9))
    x = (W - total) // 2
    y = 1002
    for col, shape, lab in items:
        if shape == "sq":
            d.rectangle([x, y + 1, x + 8, y + 9], fill=col)
        elif shape == "ci":
            d.ellipse([x, y + 1, x + 8, y + 9], fill=col)
        elif shape == "di":
            d.polygon([(x + 4, y), (x + 9, y + 5), (x + 4, y + 10), (x - 1, y + 5)],
                      fill=col)
        else:
            d.ellipse([x, y + 1, x + 8, y + 9], outline=col, width=2)
        d.text((x + 12, y), lab, font=fw, fill=INK)
        x += 14 + tw(d, lab, fw) + 16
    d.text((x, y), note, font=F(9), fill=(90, 80, 60))

    # ponytail test: asserts, not a separate test file
    assert len(HEROES) + len(SMALL) + len(ALSO) == 52, "story count"
    assert len(SCENES) + 1 == 13, "drawn scenes (12 cards + map)"
    assert len(PINS) == 12, "map pins"
    assert sum(c for _, c in REGIONS) == 52, "region counts"
    assert len(NUMBERS) == 7, "number strip"
    assert len(DATECHECK) == 3, "date check rows"
    img.save("entry.png")
    import os
    size = os.path.getsize("entry.png")
    assert size <= 1024 * 1024, "entry.png over 1 MiB"
    md5 = hashlib.md5(open("entry.png", "rb").read()).hexdigest()
    print("entry.png", size, "bytes md5", md5)


if __name__ == "__main__":
    main()
