#!/usr/bin/env python3
"""THE WORLD IN ONE DAY - Sunday 29 November 2026.
Hand-built broadsheet: 46 dated stories, 12 regions, 13 drawn scenes.
Deterministic: no clock, no network, no randomness. Pure PIL.
Run: python3 gen.py  ->  writes entry.png next to this file.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024

PAPER = (246, 241, 227)
CARD = (255, 253, 246)
NAVY = (15, 34, 68)
NAVY2 = (28, 58, 102)
RED = (179, 35, 27)
INK = (24, 24, 22)
MUTE = (96, 92, 80)
LINE = (206, 198, 176)
GOLD = (176, 132, 40)
GREEN = (30, 107, 52)
AMBER = (138, 90, 0)
SKY = (214, 230, 240)
SEA = (46, 98, 140)

_fcache = {}


def F(size, bold=False, italic=False):
    key = (size, bold, italic)
    if key not in _fcache:
        name = "LiberationSerif-Bold.ttf" if bold else (
            "LiberationSerif-Italic.ttf" if italic else "LiberationSerif-Regular.ttf")
        _fcache[key] = ImageFont.truetype(os.path.join(HERE, name), size)
    return _fcache[key]


def tw(draw, s, font):
    return draw.textlength(s, font=font)


def wrap(draw, s, font, maxw):
    """Greedy word wrap, returns list of lines."""
    words, lines, cur = s.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if tw(draw, t, font) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit(draw, s, font_sizes, maxw, maxlines, bold=True):
    """Largest size from font_sizes whose wrap fits maxlines; returns (font, lines)."""
    for sz in font_sizes:
        f = F(sz, bold=bold)
        ls = wrap(draw, s, f, maxw)
        if len(ls) <= maxlines:
            return f, ls
    f = F(font_sizes[-1], bold=bold)
    return f, wrap(draw, s, f, maxw)[:maxlines]


def text(draw, xy, s, font, fill=INK, anchor="la"):
    draw.text(xy, s, font=font, fill=fill, anchor=anchor)


def track(draw, x, y, s, font, fill, spacing=2):
    """Letterspaced caps, left anchored."""
    cx = x
    for ch in s:
        draw.text((cx, y), ch, font=font, fill=fill)
        cx += draw.textlength(ch, font=font) + spacing
    return cx


def track_w(draw, s, font, spacing=2):
    return sum(draw.textlength(c, font=font) + spacing for c in s) - spacing


def rule(draw, x0, y, x1, color=NAVY, width=1):
    draw.line([(x0, y), (x1, y)], fill=color, width=width)


def badge(draw, x, y, label, color):
    f = F(8, bold=True)
    w = int(tw(draw, label, f)) + 10
    draw.rounded_rectangle([x, y, x + w, y + 13], radius=2, outline=color, width=1)
    draw.text((x + 5, y + 2), label, font=f, fill=color)
    return w


STATUS_COLOR = {"OFFICIAL": GREEN, "CONFIRMED": NAVY2, "REPORTED": AMBER, "CLAIM": RED}

# ---------------------------------------------------------------- data
# (num, region, place, headline, deck, why, sources, status, scene, date_tag)
HEROES = [
    (1, "W EUROPE", "MADRID", "Spain's right wins a majority",
     "PP 132, PSOE 116, Vox 52. PP plus Vox take 184 of 350 seats, past the 176 majority. Sanchez concedes and calls Feijoo; turnout near 80%, the highest in four decades.",
     "First right-wing majority since 2011. A new parliament sits on 23 December.",
     "REUTERS · AL JAZEERA", "CONFIRMED", "parliament", ""),
    (2, "MIDDLE EAST", "HORMUZ", "Mines hit 3 tankers in Hormuz",
     "The IRGC Navy says mines struck a supertanker north of Khasab and a second vessel east of the strait; a third exploded off Ghanam Island and was abandoned. No ship named, no independent confirmation.",
     "CENTCOM says it destroyed an IRGC minelayer before any mines were laid; the main lanes stay mine-free.",
     "REUTERS · AL JAZEERA · AP", "CLAIM", "tanker", ""),
    (3, "E EUROPE", "KYIV", "Zelensky offers a ceasefire",
     "Ready to stop \u201cwhere we are\u201d along the current front line \u2014 \u201ca very big compromise\u201d. Russia launched 140 drones overnight; Ukraine says 101 were downed.",
     "The first time Kyiv has publicly offered to freeze the line. Moscow has not answered.",
     "AL JAZEERA · UKRAINSKA PRAVDA", "REPORTED", "kyiv", ""),
]

CARDS = [
    (4, "E ASIA", "TAIPEI", "Taiwan count ends: KMT 11, DPP 10",
     "Final count: KMT 11, DPP 10, independent 1 of 22. Chiang Wan-an re-elected in Taipei, 53.7%; Taichung flips to the DPP. Nuclear referendum passes 61.99%.",
     "FOCUS TAIWAN", "CONFIRMED", "ballot", "VOTE SAT"),
    (5, "W EUROPE", "BOLOGNA", "Italy win the Davis Cup again",
     "Italy beat Spain 2\u20131 in Bologna. Musetti and Vavassori took the deciding doubles 6\u20132, 7\u20135 \u2014 a fourth straight title, the first since the USA in 1968\u201372.",
     "AP", "CONFIRMED", "tennis", ""),
    (6, "MIDDLE EAST", "LUSAIL", "Antonelli wins in Qatar",
     "Antonelli takes his 10th win of the season and the world title. Russell second, +31.476s, after debris cost him 10 seconds at his second stop; Piastri third.",
     "MOTORSPORT", "CONFIRMED", "race", ""),
    (7, "S ASIA", "KUNAR", "Blast kills 10 pupils in Kunar",
     "A mining explosives depot blew up beside a school in Asadabad: 10 pupils dead, 110 hurt, mostly children. Negligence blamed.",
     "PAJHWOK", "REPORTED", "school", "SAT 28 NOV"),
    (8, "N AMERICA", "LOS ANGELES", "M5.0 quake shakes Los Angeles",
     "Saturday 09:30 PT, 3.7 miles off Manhattan Beach; 100+ aftershocks, largest M4.5. Biggest since 2014; flames at the Chevron refinery, glass at LAX.",
     "USGS", "CONFIRMED", "quake", "SAT 28 NOV"),
    (9, "SPACE", "INNER MONGOLIA", "Shenzhou-23 comes home",
     "Undocked 15:42 UTC, landed 21:21 UTC. Aboard: Zhang Zhiyuan, Lai Ka-ying, Hong Kong's first astronaut, and Muhammad Zeeshan Ali, Pakistan's first, first foreigner on Tiangong.",
     "CGTN", "OFFICIAL", "capsule", ""),
    (10, "S ASIA", "KOHLU", "Gunmen kill 11 miners in Kohlu",
     "Eleven coal miners from the Chamalang mines were abducted from two pickups in Hosri and shot dead; the drivers were freed. No group has claimed it.",
     "DAWN", "REPORTED", "mine", ""),
    (11, "AFRICA", "WEST KORDOFAN", "Drones kill 14 in West Kordofan",
     "Two strikes: eight dead in a vehicle heading to Ghubeish market, six at a restaurant in Khuwairat. An observatory blames army drones; AFP could not verify.",
     "AFP", "REPORTED", "drone", ""),
    (12, "W EUROPE", "BERN", "Swiss back looser arms exports",
     "Arms-export easing passes 54.3%, letting sales to 36 partner states even in wartime. The fireworks ban passes 59.8%; the VAT hike for a 13th pension fails 55.2%.",
     "SWISSINFO", "CONFIRMED", "swiss", ""),
]

ALSO = [
    (13, "VICTORIA", "Coalition wins; Wilson, 36, to be premier."),
    (14, "MYANMAR", "Wedding-house strike kills 21; 60 dead in 3 days."),
    (15, "CYGNUS", "Cygnus XL lifts off on Falcon 9; arrives 1 Dec."),
    (16, "BONDI", "Bondi hero al-Ahmed gets the Cross of Valour."),
    (17, "LONDON", "Arsenal held 2\u20132 by Man City; VAR row."),
    (18, "TWICKENHAM", "France beat South Africa 40\u201334."),
    (19, "CRETE", "More than 1,000 migrants rescued off Crete."),
    (20, "TIRANA", "Second day of anti-Rama clashes; 30 hurt."),
    (21, "ROME", "Pope's Advent appeal for peace."),
    (22, "ZAPORIZHZHIA", "Woman killed, girl of 14 saved in a strike."),
    (23, "ODESA", "One dies in a tower-block fire."),
    (24, "MOLDOVA", "Pro-Russian region elects an EU backer."),
    (25, "ASTANA", "Snap council vote; turnout 36.55%."),
    (26, "JERUSALEM", "Netanyahu\u2013Eisenkot: no deal."),
    (27, "GAZA", "Cabinet backs a pilot of a stability force."),
    (28, "GAZA", "MSF funerals for two watchmen killed; toll 17."),
    (29, "JEDDAH", "Houthis claim strikes on Saudi Arabia."),
    (30, "RIYADH", "Pakistan confirms troops for Saudi Arabia."),
    (31, "RIYADH", "Saudi defences stop Houthi missiles."),
    (32, "OPEC+", "Output talks: 2027 quotas wait until June."),
    (33, "DHAKA", "Two die in a lockdown."),
    (34, "CHESS", "Gukesh\u2013Sindarov: Game 4 drawn; Sindarov leads 3\u20132."),
    (35, "MANILA", "30 Filipinos found serving in the Russian army."),
    (36, "ECUADOR", "Votes for 5,749 local posts."),
    (37, "VENEZUELA", "13,000 play in a record marching band."),
    (38, "EL SALVADOR", "Bukele offers troops to fight Haiti gangs."),
    (39, "ARGENTINA", "Milei hails Spain's right."),
    (40, "WASHINGTON", "Trump calls S\u00e1nchez's loss \u201cgreat news\u201d."),
    (41, "LOS ANGELES", "Beach Boys' Mike Love dies at 85."),
    (42, "CANADA", "With seven allies, urges a Palestinian vote."),
    (43, "GOMA", "Rebranded M23 steps up attacks."),
    (44, "USA", "Storms leave 5,280 flights late."),
    (45, "TEHRAN", "Khamenei orders a spy agency overhaul."),
    (46, "JUBA", "South Sudan extends voter sign-up."),
]

REGIONS = ["W EUROPE", "E EUROPE", "MIDDLE EAST", "S ASIA", "E ASIA",
           "SE ASIA", "CENTRAL ASIA", "AFRICA", "N AMERICA", "S AMERICA",
           "OCEANIA", "SPACE"]

NUMBERS = [("184", "PP+VOX SEATS"), ("3", "TANKERS HIT"),
           ("101", "DRONES DOWNED"), ("61.99%", "NUCLEAR YES"),
           ("2\u20131", "DAVIS CUP"), ("11", "MINERS KILLED")]

TIMELINE = [
    ("OVERNIGHT", "Russia launches 140 drones; 101 downed"),
    ("MORNING", "IRGC: mines hit tankers in Hormuz"),
    ("15:42", "Shenzhou-23 undocks from Tiangong"),
    ("15:47", "Falcon 9 lifts Cygnus XL to the ISS"),
    ("EVENING", "S\u00e1nchez concedes in Madrid"),
    ("21:21", "Shenzhou-23 lands in Inner Mongolia"),
]

# map pins: (num, label, x 0..1, y 0..1) on the map panel
PINS = [
    (1, "Madrid", 0.44, 0.28), (2, "Kyiv", 0.56, 0.22),
    (3, "Hormuz", 0.66, 0.42), (4, "Taipei", 0.86, 0.42),
    (5, "Kunar", 0.72, 0.38), (6, "Kohlu", 0.70, 0.42),
    (7, "W Kordofan", 0.55, 0.55), (8, "Bern", 0.48, 0.26),
    (9, "Melbourne", 0.90, 0.82), (10, "Moe Bye", 0.80, 0.48),
    (11, "Los Angeles", 0.12, 0.40), (12, "Cape Canaveral", 0.22, 0.42),
]

# ---------------------------------------------------------------- scenes
def _sky(d, x, y, w, h, top, bot):
    for i in range(h):
        t = i / max(1, h - 1)
        c = tuple(int(top[k] + (bot[k] - top[k]) * t) for k in range(3))
        d.line([(x, y + i), (x + w, y + i)], fill=c)


def scene_parliament(d, x, y, w, h):
    _sky(d, x, y, w, h, (232, 222, 196), (246, 241, 227))
    cx, cy = x + w // 2, y + h - 6
    for r, (col, n) in [(100, ((31, 74, 143), 9)), (78, ((179, 35, 27), 7)),
                        (56, ((46, 125, 61), 5))]:
        for i in range(n):
            ang = math.pi * (0.10 + 0.80 * i / max(1, n - 1))
            px = cx + r * math.cos(ang)
            py = cy - r * 0.50 * math.sin(ang)
            d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=col)
    d.rectangle([cx - 26, cy - 14, cx + 26, cy - 2], fill=NAVY)
    d.text((cx, cy - 8), "184", font=F(11, bold=True), fill=(255, 255, 255), anchor="mm")


def scene_tanker(d, x, y, w, h):
    _sky(d, x, y, w, h, (240, 200, 150), (214, 160, 110))
    d.rectangle([x, y + int(h * 0.62), x + w, y + h], fill=SEA)
    for i in range(3):
        d.line([(x, y + int(h * 0.66) + i * 4), (x + w, y + int(h * 0.66) + i * 4)],
               fill=(70, 130, 170), width=1)
    hx, hy = x + int(w * 0.18), y + int(h * 0.30)
    d.polygon([(hx, hy + 26), (hx + int(w * 0.62), hy + 26),
               (hx + int(w * 0.56), hy + 52), (hx + int(w * 0.06), hy + 52)],
              fill=(40, 40, 44))
    d.rectangle([hx + int(w * 0.10), hy, hx + int(w * 0.16), hy + 26], fill=(40, 40, 44))
    d.rectangle([hx + int(w * 0.42), hy + 6, hx + int(w * 0.48), hy + 26], fill=(40, 40, 44))
    fx, fy = hx + int(w * 0.30), hy - 6
    for (dx, dy, s, col) in [(0, 0, 16, (255, 120, 30)), (6, 4, 12, (255, 170, 40)),
                             (-6, 5, 10, (255, 90, 20)), (2, -6, 9, (255, 200, 80))]:
        d.ellipse([fx + dx - s // 2, fy + dy - s // 2, fx + dx + s // 2, fy + dy + s // 2], fill=col)
    for mx, my in [(x + int(w * 0.82), y + int(h * 0.30)), (x + int(w * 0.74), y + int(h * 0.20))]:
        d.ellipse([mx - 3, my - 3, mx + 3, my + 3], fill=(30, 30, 34))
        d.line([(mx - 5, my), (mx + 5, my)], fill=(30, 30, 34), width=1)
        d.line([(mx, my - 5), (mx, my + 5)], fill=(30, 30, 34), width=1)


def scene_kyiv(d, x, y, w, h):
    _sky(d, x, y, w, h, (252, 214, 130), (240, 170, 90))
    d.rectangle([x, y + int(h * 0.62), x + w, y + h], fill=(38, 60, 110))
    bx = x + 4
    for bw, bh in [(16, 34), (12, 48), (20, 30), (10, 56), (18, 38), (14, 26)]:
        d.rectangle([bx, y + h - bh, bx + bw, y + h], fill=(20, 28, 52))
        bx += bw + 3
    d.polygon([(x + int(w * 0.62), y + int(h * 0.62)), (x + int(w * 0.66), y + int(h * 0.30)),
               (x + int(w * 0.70), y + int(h * 0.62))], fill=(20, 28, 52))
    d.ellipse([x + int(w * 0.66) - 2, y + int(h * 0.30) - 2,
               x + int(w * 0.66) + 2, y + int(h * 0.30) + 2], fill=(255, 210, 90))
    d.rectangle([x, y + int(h * 0.10), x + w, y + int(h * 0.16)], fill=(31, 74, 143))
    d.rectangle([x, y + int(h * 0.16), x + w, y + int(h * 0.22)], fill=(255, 210, 90))


def scene_ballot(d, x, y, w, h):
    _sky(d, x, y, w, h, (214, 230, 240), (236, 240, 244))
    bx, by, bw, bh = x + int(w * 0.22), y + int(h * 0.30), int(w * 0.56), int(h * 0.55)
    d.rectangle([bx, by, bx + bw, by + bh], fill=(255, 255, 255), outline=NAVY, width=2)
    d.line([(bx + 6, by + 2), (bx + bw - 6, by + 2)], fill=NAVY, width=2)
    d.line([(bx + int(bw * 0.28), by - 8), (bx + int(bw * 0.42), by + 12),
            (bx + int(bw * 0.78), by - 22)], fill=GREEN, width=4)
    d.text((x + w // 2, y + h - 8), "KMT 11 \u00b7 DPP 10", font=F(10, bold=True),
           fill=NAVY, anchor="mb")


def scene_tennis(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(58, 130, 84))
    d.rectangle([x + 6, y + 6, x + w - 6, y + h - 6], outline=(255, 255, 255), width=1)
    d.line([(x + w // 2, y + 6), (x + w // 2, y + h - 6)], fill=(255, 255, 255), width=1)
    d.line([(x + 6, y + h // 2), (x + w - 6, y + h // 2)], fill=(255, 255, 255), width=1)
    d.ellipse([x + int(w * 0.62), y + int(h * 0.22), x + int(w * 0.62) + 9,
               y + int(h * 0.22) + 9], fill=(220, 235, 60), outline=(150, 170, 40))
    cx, cy = x + int(w * 0.30), y + int(h * 0.62)
    d.polygon([(cx - 10, cy - 8), (cx + 10, cy - 8), (cx + 6, cy + 8), (cx - 6, cy + 8)],
              outline=(255, 215, 90), width=2)
    d.rectangle([cx - 2, cy + 8, cx + 2, cy + 16], fill=(255, 215, 90))


def scene_race(d, x, y, w, h):
    _sky(d, x, y, w, h, (220, 232, 240), (240, 240, 238))
    d.polygon([(x, y + h), (x + int(w * 0.30), y + int(h * 0.35)),
               (x + int(w * 0.75), y + int(h * 0.30)), (x + w, y + h)],
              fill=(52, 52, 56))
    d.line([(x + int(w * 0.42), y + int(h * 0.42)), (x + int(w * 0.58), y + int(h * 0.72))],
           fill=(255, 255, 255), width=2)
    d.line([(x + int(w * 0.55), y + int(h * 0.44)), (x + int(w * 0.68), y + int(h * 0.70))],
           fill=(255, 255, 255), width=2)
    cx, cy = x + int(w * 0.50), y + int(h * 0.62)
    d.polygon([(cx - 18, cy - 6), (cx + 16, cy - 6), (cx + 20, cy + 2), (cx - 14, cy + 2)],
              fill=(179, 35, 27))
    d.ellipse([cx - 10, cy + 1, cx - 4, cy + 7], fill=(20, 20, 22))
    d.ellipse([cx + 8, cy + 1, cx + 14, cy + 7], fill=(20, 20, 22))
    for i in range(4):
        for j in range(2):
            if (i + j) % 2 == 0:
                d.rectangle([x + w - 22 + i * 5, y + 6 + j * 5,
                             x + w - 17 + i * 5, y + 11 + j * 5], fill=(20, 20, 22))


def scene_school(d, x, y, w, h):
    _sky(d, x, y, w, h, (226, 232, 238), (244, 240, 228))
    d.polygon([(x, y + h), (x + int(w * 0.30), y + int(h * 0.30)),
               (x + int(w * 0.62), y + int(h * 0.30)), (x + w, y + h)], fill=(120, 110, 96))
    d.rectangle([x + int(w * 0.30), y + int(h * 0.52), x + int(w * 0.62), y + h],
                fill=(196, 178, 140))
    d.polygon([(x + int(w * 0.26), y + int(h * 0.52)), (x + int(w * 0.46), y + int(h * 0.34)),
               (x + int(w * 0.66), y + int(h * 0.52))], fill=(140, 50, 40))
    for wx in (0.34, 0.44, 0.54):
        d.rectangle([x + int(w * wx), y + int(h * 0.60), x + int(w * wx) + 7,
                     y + int(h * 0.72)], fill=(60, 80, 110))
    d.ellipse([x + int(w * 0.70), y + int(h * 0.12), x + int(w * 0.70) + 12,
               y + int(h * 0.12) + 12], fill=(250, 200, 90))


def scene_quake(d, x, y, w, h):
    _sky(d, x, y, w, h, (240, 226, 200), (250, 240, 220))
    bx = x + 4
    for bw, bh in [(14, 40), (18, 58), (12, 34), (20, 48), (14, 30)]:
        d.rectangle([bx, y + h - bh, bx + bw, y + h], fill=(70, 70, 78))
        bx += bw + 3
    cx = x + int(w * 0.30)
    d.line([(cx, y + int(h * 0.55)), (cx + 6, y + int(h * 0.70)),
            (cx + 12, y + int(h * 0.45)), (cx + 18, y + int(h * 0.72)),
            (cx + 26, y + int(h * 0.52)), (cx + 34, y + int(h * 0.68))],
           fill=RED, width=2)
    d.line([(x, y + int(h * 0.62)), (x + w, y + int(h * 0.62))], fill=(120, 110, 96), width=1)


def scene_capsule(d, x, y, w, h):
    _sky(d, x, y, w, h, (16, 26, 52), (48, 72, 120))
    for sx, sy in [(0.15, 0.18), (0.35, 0.10), (0.60, 0.22), (0.82, 0.12), (0.92, 0.30)]:
        d.ellipse([x + int(w * sx) - 1, y + int(h * sy) - 1,
                   x + int(w * sx) + 1, y + int(h * sy) + 1], fill=(255, 255, 255))
    cx, cy = x + w // 2, y + int(h * 0.30)
    d.pieslice([cx - 26, cy - 20, cx + 26, cy + 20], 180, 360, fill=(230, 90, 40))
    d.line([(cx - 26, cy), (cx - 8, cy + 22)], fill=(255, 255, 255), width=1)
    d.line([(cx + 26, cy), (cx + 8, cy + 22)], fill=(255, 255, 255), width=1)
    d.line([(cx, cy - 4), (cx, cy + 22)], fill=(255, 255, 255), width=1)
    d.rounded_rectangle([cx - 12, cy + 20, cx + 12, cy + 40], radius=5, fill=(200, 200, 205))
    d.rectangle([cx - 12, cy + 28, cx + 12, cy + 31], fill=(179, 35, 27))
    d.rectangle([x, y + int(h * 0.82), x + w, y + h], fill=(190, 160, 110))


def scene_mine(d, x, y, w, h):
    _sky(d, x, y, w, h, (232, 220, 190), (244, 238, 220))
    d.polygon([(x, y + h), (x + int(w * 0.28), y + int(h * 0.35)),
               (x + int(w * 0.55), y + int(h * 0.35)), (x + w, y + h)], fill=(110, 96, 76))
    d.polygon([(x + int(w * 0.45), y + h), (x + int(w * 0.68), y + int(h * 0.50)),
               (x + w, y + h)], fill=(88, 76, 60))
    d.rectangle([x + int(w * 0.30), y + int(h * 0.62), x + int(w * 0.62), y + int(h * 0.72)],
                fill=(60, 60, 64))
    d.rectangle([x + int(w * 0.34), y + int(h * 0.66), x + int(w * 0.40), y + int(h * 0.72)],
                fill=(30, 30, 34))
    d.rectangle([x + int(w * 0.48), y + int(h * 0.66), x + int(w * 0.54), y + int(h * 0.72)],
                fill=(30, 30, 34))
    d.ellipse([x + int(w * 0.80), y + int(h * 0.14), x + int(w * 0.80) + 10,
               y + int(h * 0.14) + 10], fill=(250, 200, 90))


def scene_drone(d, x, y, w, h):
    _sky(d, x, y, w, h, (238, 224, 196), (248, 240, 224))
    d.rectangle([x, y + int(h * 0.72), x + w, y + h], fill=(196, 164, 110))
    d.line([(x, y + int(h * 0.72)), (x + w, y + int(h * 0.72))], fill=(150, 120, 80), width=1)
    cx, cy = x + int(w * 0.55), y + int(h * 0.28)
    d.ellipse([cx - 8, cy - 4, cx + 8, cy + 4], fill=(50, 50, 56))
    d.line([(cx - 22, cy - 8), (cx - 8, cy - 2)], fill=(50, 50, 56), width=2)
    d.line([(cx + 8, cy - 2), (cx + 22, cy - 8)], fill=(50, 50, 56), width=2)
    d.ellipse([cx - 24, cy - 11, cx - 18, cy - 5], outline=(50, 50, 56), width=1)
    d.ellipse([cx + 18, cy - 11, cx + 24, cy - 5], outline=(50, 50, 56), width=1)
    d.line([(cx, cy + 4), (cx + 4, cy + 14)], fill=(50, 50, 56), width=1)
    vx, vy = x + int(w * 0.22), y + int(h * 0.62)
    d.rectangle([vx, vy, vx + 16, vy + 7], fill=(120, 40, 36))
    d.ellipse([vx + 2, vy + 7, vx + 6, vy + 11], fill=(20, 20, 22))
    d.ellipse([vx + 10, vy + 7, vx + 14, vy + 11], fill=(20, 20, 22))


def scene_swiss(d, x, y, w, h):
    _sky(d, x, y, w, h, (216, 228, 240), (240, 242, 246))
    d.polygon([(x, y + h), (x + int(w * 0.30), y + int(h * 0.45)),
               (x + int(w * 0.60), y + int(h * 0.45)), (x + w, y + h)], fill=(150, 160, 175))
    d.polygon([(x + int(w * 0.55), y + h), (x + int(w * 0.78), y + int(h * 0.55)),
               (x + w, y + h)], fill=(130, 142, 158))
    d.ellipse([x + int(w * 0.72), y + int(h * 0.10), x + int(w * 0.72) + 11,
               y + int(h * 0.10) + 11], fill=(250, 200, 90))
    cx, cy = x + int(w * 0.30), y + int(h * 0.34)
    d.rectangle([cx - 14, cy - 14, cx + 14, cy + 14], fill=(200, 30, 30))
    d.rectangle([cx - 3, cy - 10, cx + 3, cy + 10], fill=(255, 255, 255))
    d.rectangle([cx - 10, cy - 3, cx + 10, cy + 3], fill=(255, 255, 255))


SCENES = {"parliament": scene_parliament, "tanker": scene_tanker, "kyiv": scene_kyiv,
          "ballot": scene_ballot, "tennis": scene_tennis, "race": scene_race,
          "school": scene_school, "quake": scene_quake, "capsule": scene_capsule,
          "mine": scene_mine, "drone": scene_drone, "swiss": scene_swiss}

# ---------------------------------------------------------------- cards
def hero_card(d, x, y, w, h, st):
    num, region, place, head, deck, why, src, status, scene, _tag = st
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=LINE, width=1)
    SCENES[scene](d, x + 1, y + 1, w - 2, 80)
    d.rectangle([x + 1, y + 81, x + w - 1, y + 82], fill=RED)
    cy = y + 88
    d.text((x + 10, cy), "%02d" % num, font=F(11, bold=True), fill=RED)
    kx = x + 34
    track(d, kx, cy + 1, region + "  \u00b7  " + place, F(9, bold=True), NAVY2, spacing=1)
    cy += 15
    f, lines = fit(d, head, [19, 18, 17], w - 20, 2)
    for ln in lines:
        d.text((x + 10, cy), ln, font=f, fill=NAVY)
        cy += int(f.size * 1.05)
    cy += 2
    deck_max = 4 if len(lines) == 1 else 3
    df = F(10)
    for ln in wrap(d, deck, df, w - 20)[:deck_max]:
        d.text((x + 10, cy), ln, font=df, fill=INK)
        cy += 12
    cy += 2
    wf = F(10, italic=True)
    for ln in wrap(d, "Why it matters: " + why, wf, w - 20)[:2]:
        d.text((x + 10, cy), ln, font=wf, fill=(90, 40, 30))
        cy += 12
    d.text((x + 10, y + h - 14), src, font=F(8), fill=MUTE)
    badge(d, x + w - 66, y + h - 15, status, STATUS_COLOR[status])
    return y + h


def small_card(d, x, y, w, h, st):
    num, region, place, head, deck, src, status, scene, tag = st
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=LINE, width=1)
    SCENES[scene](d, x + 1, y + 1, 88, h - 2)
    tx = x + 96
    twd = w - 104
    cy = y + 7
    d.text((tx, cy), "%02d" % num, font=F(10, bold=True), fill=RED)
    kx = tx + 24
    kick = region + " \u00b7 " + place
    if tag:
        kick += " \u00b7 " + tag
    track(d, kx, cy + 1, kick, F(8, bold=True), NAVY2, spacing=0)
    cy += 14
    f, lines = fit(d, head, [13, 12], twd, 2)
    for ln in lines:
        d.text((tx, cy), ln, font=f, fill=NAVY)
        cy += int(f.size * 1.05)
    cy += 1
    df = F(9)
    for ln in wrap(d, deck, df, twd)[:4]:
        d.text((tx, cy), ln, font=df, fill=INK)
        cy += 11
    d.text((tx, y + h - 13), src, font=F(8), fill=MUTE)
    badge(d, x + w - 62, y + h - 14, status, STATUS_COLOR[status])
    return y + h


def numbers_bar(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=NAVY)
    n = len(NUMBERS)
    cw = w / n
    for i, (big, lab) in enumerate(NUMBERS):
        cx = x + cw * i + cw / 2
        d.text((cx, y + 2), big, font=F(16, bold=True), fill=(255, 255, 255), anchor="ma")
        d.text((cx, y + 19), lab, font=F(8, bold=True), fill=(200, 205, 215), anchor="ma")
        if i:
            d.line([(x + cw * i, y + 4), (x + cw * i, y + h - 4)], fill=(70, 90, 130), width=1)


def region_pills(d, x, y, w):
    cx = x
    for r in REGIONS:
        f = F(9, bold=True)
        pw = int(tw(d, r, f)) + 14
        d.rounded_rectangle([cx, y, cx + pw, y + 16], radius=8, outline=NAVY2, width=1)
        d.text((cx + pw / 2, y + 3), r, font=f, fill=NAVY2, anchor="ma")
        cx += pw + 5
    return cx


def timeline(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 232, 214))
    d.text((x + 8, y + 7), "SUNDAY IN UTC", font=F(9, bold=True), fill=NAVY)
    n = len(TIMELINE)
    cw = (w - 110) / n
    for i, (t, s) in enumerate(TIMELINE):
        tx = x + 110 + cw * i
        d.text((tx, y + 2), t, font=F(9, bold=True), fill=RED)
        lines = wrap(d, s, F(9), cw - 6)[:2]
        for j, ln in enumerate(lines):
            d.text((tx, y + 12 + j * 10), ln, font=F(9), fill=INK)


def world_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(226, 234, 240), outline=LINE, width=1)
    d.text((x + 8, y + 5), "WHERE IT HAPPENED", font=F(10, bold=True), fill=NAVY)
    land = (168, 178, 168)
    # schematic continents, equirectangular-ish
    polys = [
        # N America
        [(0.06, 0.22), (0.10, 0.14), (0.20, 0.12), (0.27, 0.18), (0.24, 0.30),
         (0.20, 0.42), (0.14, 0.44), (0.10, 0.34), (0.05, 0.28)],
        # S America
        [(0.20, 0.50), (0.26, 0.48), (0.30, 0.56), (0.28, 0.68), (0.24, 0.80), (0.20, 0.62)],
        # Europe
        [(0.44, 0.16), (0.50, 0.12), (0.56, 0.16), (0.55, 0.24), (0.48, 0.26), (0.44, 0.22)],
        # Africa
        [(0.46, 0.34), (0.54, 0.32), (0.60, 0.38), (0.58, 0.52), (0.52, 0.62),
         (0.48, 0.52), (0.44, 0.42)],
        # Asia
        [(0.56, 0.14), (0.70, 0.10), (0.86, 0.14), (0.92, 0.22), (0.88, 0.34),
         (0.80, 0.42), (0.72, 0.36), (0.64, 0.30), (0.58, 0.24)],
        # SE Asia islands
        [(0.82, 0.46), (0.86, 0.44), (0.88, 0.50), (0.84, 0.54), (0.81, 0.50)],
        # Oceania
        [(0.86, 0.70), (0.92, 0.68), (0.95, 0.76), (0.90, 0.82), (0.86, 0.76)],
    ]
    for poly in polys:
        pts = [(x + int(px * w), y + int(py * h)) for px, py in poly]
        d.polygon(pts, fill=land, outline=(140, 150, 140))
    for num, label, px, py in PINS:
        cx, cy = x + int(px * w), y + int(py * h)
        d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=RED, outline=(255, 255, 255), width=1)
        d.text((cx, cy), str(num), font=F(8, bold=True), fill=(255, 255, 255), anchor="mm")
    d.text((x + 8, y + h - 14), "01 Madrid \u00b7 02 Kyiv \u00b7 03 Hormuz \u00b7 04 Taipei",
           font=F(8), fill=MUTE)


def also_list(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=LINE, width=1)
    d.text((x + 10, y + 5), "ALSO ON SUNDAY", font=F(12, bold=True), fill=NAVY)
    d.text((x + w - 10, y + 6), "13\u201346", font=F(10, bold=True), fill=RED, anchor="ra")
    rule(d, x + 10, y + 22, x + w - 10, color=LINE)
    colw = (w - 20 - 12) // 2
    bf = F(9, bold=True)
    pf = F(8, bold=True)
    for i, (num, place, s) in enumerate(ALSO):
        col = i // 17
        row = i % 17
        tx = x + 10 + col * (colw + 12)
        ty = y + 27 + row * 9
        d.text((tx, ty), "%02d" % num, font=bf, fill=RED)
        px = tx + 22
        d.text((px, ty), place, font=pf, fill=NAVY2)
        sx = px + int(tw(d, place, pf)) + 4
        f = F(9)
        line = s
        while tw(d, line, f) > (tx + colw - sx) and len(line) > 4:
            line = line[:-2]
        if line != s:
            line = line.rstrip() + "\u2026"
        d.text((sx, ty), line, font=f, fill=INK)
    return y + h


def date_check(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(255, 250, 232), outline=GOLD, width=1)
    d.text((x + 10, y + 4), "DATE CHECK", font=F(10, bold=True), fill=(120, 80, 0))
    f = F(10)
    lines = [
        "REPORTED SUNDAY, HAPPENED SATURDAY: Taiwan vote \u00b7 Kunar blast \u00b7 LA quake \u00b7 Myanmar wedding strike \u00b7 Victoria election",
        "NOT 29 NOV: Thursday's Hormuz blasts (26 Nov) \u00b7 Thanksgiving parade (Thu 26 Nov)",
        "NOT YET: OPEC+ meets Mon 30 Nov \u00b7 Cygnus arrives Tue 1 Dec",
    ]
    cy = y + 4
    for ln in lines:
        d.text((x + 92, cy), ln, font=f, fill=INK)
        cy += 11


def footer(d, x, y, w):
    f = F(8)
    d.text((x, y), "OFFICIAL \u2014 from the body itself    CONFIRMED \u2014 two independent sources    REPORTED \u2014 one source or witness    CLAIM \u2014 asserted, not verified",
           font=f, fill=MUTE)
    d.text((x, y + 11), "Sources: Reuters \u00b7 AP \u00b7 AFP \u00b7 Al Jazeera \u00b7 NASA \u00b7 Focus Taiwan \u00b7 Dawn \u00b7 USGS \u00b7 CGTN \u00b7 Swissinfo \u00b7 Pajhwok \u00b7 ABC \u00b7 MSF \u00b7 FIDE.  All times UTC. Every story is dated 29 November 2026 unless the DATE CHECK says otherwise.",
           font=f, fill=MUTE)


# ---------------------------------------------------------------- assembly
def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 18
    CW = W - 2 * M
    y = 10
    # top strip
    track(d, M, y, "THE WORLD IN ONE DAY", F(10, bold=True), NAVY, spacing=3)
    d.text((W - M, y), "46 DATED STORIES  \u00b7  12 REGIONS  \u00b7  13 DRAWN SCENES  \u00b7  DAY 333 OF 2026",
           font=F(10, bold=True), fill=MUTE, anchor="ra")
    y += 14
    rule(d, M, y, W - M, color=NAVY, width=2)
    y += 6
    # masthead: date only, then red ticker
    d.text((W // 2, y), "Sunday 29 November 2026", font=F(46, bold=True),
           fill=NAVY, anchor="ma")
    y += 50
    tick = "SPAIN'S RIGHT WINS 184   \u00b7   MINES HIT 3 TANKERS IN HORMUZ   \u00b7   ZELENSKY OFFERS CEASEFIRE"
    d.text((W // 2, y), tick, font=F(13, bold=True), fill=RED, anchor="ma")
    y += 18
    rule(d, M, y, W - M, color=RED, width=2)
    y += 8
    # hero row
    hw = (CW - 16) // 3
    for i, st in enumerate(HEROES):
        hero_card(d, M + i * (hw + 8), y, hw, 224, st)
    y += 230
    # small cards 3x3
    for r in range(3):
        for c in range(3):
            st = CARDS[r * 3 + c]
            small_card(d, M + c * (hw + 8), y, hw, 108, st)
        y += 114
    y -= 6
    # numbers bar
    numbers_bar(d, M, y, CW, 30)
    y += 34
    # region pills
    region_pills(d, M, y, CW)
    y += 20
    # timeline
    timeline(d, M, y, CW, 34)
    y += 38
    # map + also
    map_w = 320
    world_map(d, M, y, map_w, 184)
    also_list(d, M + map_w + 8, y, CW - map_w - 8, 184)
    y += 188
    # date check
    date_check(d, M, y, CW, 34)
    y += 38
    # footer
    footer(d, M, y, CW)
    y += 22
    assert y <= H - 6, "overflow: y=%d" % y
    return img


def main():
    img = build()
    out = os.path.join(HERE, "entry.png")
    img.save(out, "PNG")
    print("wrote", out, img.size, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
