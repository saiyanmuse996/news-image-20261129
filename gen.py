#!/usr/bin/env python3
"""THE WORLD IN ONE DAY - Sunday 29 November 2026. v2.
Hand-built broadsheet: 47 dated stories, 12 regions, 13 drawn scenes.
v2 vs v1: number strip moved under the ticker; hero scenes taller and
denser; every small scene rebuilt as a mini-landscape; navy map with
numbered pins; DATE CHECK as a real box; Ebola + Myanmar wedding
promoted to pictured cards (Kohlu + Kordofan move to ALSO).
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
MAPBG = (18, 40, 78)
MAPLAND = (232, 222, 190)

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
     "PP 132, PSOE 116, Vox 52. PP plus Vox take 184 of 350 seats, past the 176 majority \u2014 186 with allies. S\u00e1nchez concedes and calls Feij\u00f3o; turnout near 80%.",
     "First right-wing majority since 2011. A new parliament sits on 23 December.",
     "REUTERS \u00b7 AL JAZEERA", "CONFIRMED", "parliament", ""),
    (2, "MIDDLE EAST", "HORMUZ", "Mines hit 3 tankers in Hormuz",
     "The IRGC Navy says mines struck a supertanker north of Khasab and a second vessel east of the strait; a third exploded off Ghanam Island and was abandoned. No ship named.",
     "CENTCOM says it destroyed an IRGC minelayer before any mines were laid; the main lanes stay mine-free.",
     "REUTERS \u00b7 AL JAZEERA \u00b7 AP", "CLAIM", "tanker", ""),
    (3, "E EUROPE", "KYIV", "Zelensky offers a ceasefire",
     "Ready to stop \u201cwhere we are\u201d along the current front line \u2014 \u201ca very big compromise\u201d. Russia launched 140 drones overnight; Ukraine says 101 were downed. Trump calls it \u201cprogress\u201d.",
     "The first time Kyiv has publicly offered to freeze the line. Moscow has not answered.",
     "AL JAZEERA \u00b7 UKRAINSKA PRAVDA", "REPORTED", "kyiv", ""),
]

CARDS = [
    (4, "E ASIA", "TAIPEI", "Taiwan final: KMT 11, DPP 10",
     "Final count: KMT 11, DPP 10, independent 1 of 22. Chiang re-elected in Taipei; the DPP doubles to 10. Nuclear vote passes 61.99%.",
     "FOCUS TAIWAN", "CONFIRMED", "ballot", "VOTE SAT"),
    (5, "W EUROPE", "BOLOGNA", "Italy win the Davis Cup again",
     "Italy beat Spain 2\u20131 in Bologna. Musetti and Vavassori took the deciding doubles 6\u20132, 7\u20135 \u2014 a fourth straight title.",
     "AP", "CONFIRMED", "tennis", ""),
    (6, "MIDDLE EAST", "LUSAIL", "Antonelli wins in Qatar",
     "Antonelli takes his 10th win of the season. Russell second, +31.4s, after debris cost him 10 seconds at his second stop; Piastri third.",
     "MOTORSPORT", "CONFIRMED", "race", ""),
    (7, "S ASIA", "KUNAR", "Blast kills 10 pupils in Kunar",
     "A mining explosives depot blew up beside Shagai school in Asadabad: 10 pupils dead, 110 hurt, mostly children. Negligence blamed.",
     "PAJHWOK", "REPORTED", "school", "SAT 28 NOV"),
    (8, "N AMERICA", "LOS ANGELES", "M5.0 quake shakes Los Angeles",
     "Saturday 09:30 PT, 3.7 miles off Manhattan Beach; 100+ aftershocks, largest M4.5. Biggest since 2014; 15.8M people felt it.",
     "USGS", "CONFIRMED", "quake", "SAT 28 NOV"),
    (9, "SPACE", "INNER MONGOLIA", "Shenzhou-23 comes home",
     "Undocked 15:42 UTC, landed 21:21 UTC. Aboard: Zhang Zhiyuan, Lai Ka-ying, Hong Kong's first astronaut, and Ali, Pakistan's first.",
     "CGTN", "OFFICIAL", "capsule", ""),
    (10, "AFRICA", "KINSHASA", "Ebola deaths pass 6,000",
     "Deaths pass 6,000 in DR Congo's worst outbreak: 6,025 dead, 12,254 cases, fatality 49.2%. No approved vaccine for this strain.",
     "AL JAZEERA \u00b7 AFP", "CONFIRMED", "ebola", ""),
    (11, "SE ASIA", "MOE BYE", "Strike kills 21 at a wedding",
     "A strike on a wedding venue in Moe Bye killed 21, five of them children, and wounded 60+. The three-day bombing toll passes 70.",
     "AFP \u00b7 REUTERS", "REPORTED", "wedding", "SAT 28 NOV"),
    (12, "W EUROPE", "BERN", "Swiss back looser arms exports",
     "Arms-export easing passes 54.3%, letting sales to 36 partner states even in wartime. Fireworks ban passes 59.8%; VAT hike fails.",
     "SWISSINFO", "CONFIRMED", "swiss", ""),
]

ALSO = [
    (13, "VICTORIA", "Coalition wins; Wilson, 36, to be premier."),
    (14, "KOHLU", "Gunmen kill 11 miners; drivers freed."),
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
    (29, "KORDOFAN", "Drones kill 14; 8 in a market vehicle, 6 at a restaurant."),
    (30, "JEDDAH", "Houthis claim strikes on Saudi Arabia."),
    (31, "RIYADH", "Pakistan confirms troops for Saudi Arabia."),
    (32, "RIYADH", "Saudi defences stop Houthi missiles."),
    (33, "OPEC+", "Output talks: 2027 quotas wait until June."),
    (34, "DHAKA", "Two die in a lockdown."),
    (35, "CHESS", "Gukesh\u2013Sindarov: Game 4 drawn; Sindarov leads 3\u20132."),
    (36, "MANILA", "30 Filipinos found serving in the Russian army."),
    (37, "ECUADOR", "Votes for 5,749 local posts."),
    (38, "VENEZUELA", "13,000 play in a record marching band."),
    (39, "EL SALVADOR", "Bukele offers troops to fight Haiti gangs."),
    (40, "ARGENTINA", "Milei hails Spain's right."),
    (41, "WASHINGTON", "Trump calls S\u00e1nchez's loss \u201cgreat news\u201d."),
    (42, "LOS ANGELES", "Beach Boys' Mike Love dies at 85."),
    (43, "CANADA", "With seven allies, urges a Palestinian vote."),
    (44, "GOMA", "Rebranded M23 steps up attacks."),
    (45, "USA", "50,000+ flights a day, Sun\u2013Tue; busiest return."),
    (46, "TEHRAN", "Khamenei orders a spy agency overhaul."),
    (47, "JUBA", "South Sudan extends voter sign-up."),
]

REGIONS = ["W EUROPE", "E EUROPE", "MIDDLE EAST", "S ASIA", "E ASIA",
           "SE ASIA", "CENTRAL ASIA", "AFRICA", "N AMERICA", "S AMERICA",
           "OCEANIA", "SPACE"]

NUMBERS = [("184", "PP+VOX SEATS"), ("3", "TANKERS HIT"),
           ("101", "DRONES DOWNED"), ("6,025", "EBOLA DEATHS"),
           ("61.99%", "NUCLEAR YES"), ("2\u20131", "DAVIS CUP")]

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
    (1, "Madrid", 0.44, 0.26), (2, "Kyiv", 0.56, 0.20),
    (3, "Hormuz", 0.66, 0.40), (4, "Taipei", 0.86, 0.40),
    (5, "Kunar", 0.72, 0.36), (6, "Kinshasa", 0.52, 0.56),
    (7, "Moe Bye", 0.80, 0.46), (8, "Bern", 0.48, 0.24),
    (9, "Melbourne", 0.90, 0.80), (10, "Los Angeles", 0.12, 0.38),
    (11, "Cape Canaveral", 0.22, 0.40), (12, "Dongfeng", 0.83, 0.26),
]

# ---------------------------------------------------------------- scenes
def _sky(draw, x, y, w, h, top, bot):
    """Vertical gradient, 24 steps."""
    for i in range(24):
        t = i / 23
        col = tuple(int(top[k] + (bot[k] - top[k]) * t) for k in range(3))
        y0 = y + int(h * i / 24)
        y1 = y + int(h * (i + 1) / 24)
        draw.rectangle([x, y0, x + w, y1], fill=col)


def _chip(draw, x, y, s, fg, bg):
    f = F(8, bold=True)
    w = int(tw(draw, s, f)) + 10
    draw.rounded_rectangle([x, y, x + w, y + 14], radius=3, fill=bg)
    draw.text((x + 5, y + 2), s, font=f, fill=fg)
    return w


def scene_parliament(draw, x, y, w, h):
    """Congress chamber: seat arcs in party colours, 184 in the centre."""
    _sky(draw, x, y, w, h, (238, 234, 220), (244, 240, 228))
    cx, cy = x + int(w * 0.42), y + h + 12
    # seat counts map to dot colours in order around the arc
    seats = [("PP", 132, (31, 74, 143)), ("PSOE", 116, (179, 35, 27)),
             ("VOX", 52, (46, 125, 61)), ("OTHER", 50, (150, 140, 115))]
    # count the dots first, then colour by cumulative share so every
    # party shows in proportion (sequential fill would paint all blue)
    radii = (104, 86, 68, 50)
    per_arc = [int(math.pi * r / 7.5) for r in radii]
    total = sum(per_arc)
    bounds = []
    acc = 0
    for _name, n, col in seats:
        acc += n
        bounds.append((acc / 350.0, col))
    def _seat_col(i):
        frac = (i + 0.5) / total
        for b, col in bounds:
            if frac <= b:
                return col
        return bounds[-1][1]
    # draw arcs from the outer ring inward
    idx = 0
    for r, per in zip(radii, per_arc):
        for i in range(per):
            ang = math.pi * (i + 0.5) / per
            px = cx + int(r * math.cos(ang))
            py = cy - int(r * math.sin(ang))
            if 0 <= px - x < w and 0 <= py - y < h and idx < total:
                draw.ellipse([px - 2, py - 2, px + 3, py + 3], fill=_seat_col(idx))
            idx += 1
    # centre plaque
    bx, by = x + int(w * 0.42) - 34, y + h - 34
    draw.rounded_rectangle([bx, by, bx + 68, by + 28], radius=4, fill=NAVY)
    draw.text((bx + 34, by + 3), "184", font=F(16, bold=True), fill=(255, 255, 255), anchor="ma")
    draw.text((bx + 34, by + 19), "PP + VOX", font=F(7, bold=True), fill=(200, 205, 215), anchor="ma")
    # legend, right column
    lx, ly = x + w - 82, y + 10
    for name, n, col in seats:
        draw.rectangle([lx, ly + 2, lx + 9, ly + 11], fill=col)
        draw.text((lx + 13, ly), "%s %d" % (name, n), font=F(9, bold=True), fill=INK)
        ly += 15
    draw.text((lx, ly + 2), "176 TO WIN", font=F(8, bold=True), fill=MUTE)


def scene_tanker(draw, x, y, w, h):
    """Dusk strait: supertanker burning, second tanker on the horizon."""
    _sky(draw, x, y, w, h, (60, 44, 70), (210, 110, 60))
    # sun low on the horizon
    draw.ellipse([x + int(w * 0.78) - 11, y + int(h * 0.30) - 11,
                  x + int(w * 0.78) + 11, y + int(h * 0.30) + 11], fill=(250, 180, 90))
    # sea
    draw.rectangle([x, y + int(h * 0.55), x + w, y + h], fill=(18, 44, 78))
    for i, wy in enumerate((0.60, 0.68, 0.78, 0.88)):
        draw.line([(x + 4, y + int(h * wy)), (x + w - 4, y + int(h * wy))],
                  fill=(70, 110, 160), width=1)
    # second tanker, far, on the horizon
    hx, hy = x + int(w * 0.66), y + int(h * 0.47)
    draw.rectangle([hx, hy, hx + 44, hy + 7], fill=(24, 30, 44))
    draw.rectangle([hx + 8, hy - 6, hx + 18, hy], fill=(24, 30, 44))
    # supertanker, centre-left
    tx, ty = x + int(w * 0.08), y + int(h * 0.52)
    tw_ = int(w * 0.52)
    draw.rectangle([tx, ty, tx + tw_, ty + 22], fill=(120, 30, 26))
    draw.rectangle([tx + int(tw_ * 0.62), ty - 16, tx + int(tw_ * 0.82), ty],
                   fill=(200, 200, 205))
    draw.rectangle([tx + int(tw_ * 0.86), ty - 12, tx + int(tw_ * 0.94), ty],
                   fill=(60, 60, 64))
    # flame + smoke from the deck
    fx = tx + int(tw_ * 0.30)
    draw.polygon([(fx - 10, ty), (fx, ty - 30), (fx + 10, ty)], fill=(250, 140, 40))
    draw.polygon([(fx - 5, ty), (fx, ty - 16), (fx + 5, ty)], fill=(255, 220, 80))
    for i, (sx, sy, sr) in enumerate(((0.30, 0.24, 7), (0.34, 0.14, 9), (0.28, 0.06, 6))):
        draw.ellipse([x + int(w * sx) - sr, y + int(h * sy) - sr,
                      x + int(w * sx) + sr, y + int(h * sy) + sr], fill=(90, 88, 86))
    # white waterline along the hull
    draw.line([(tx, ty + 16), (tx + tw_, ty + 16)], fill=(220, 220, 220), width=1)
    # mines: two dots with crosses
    for mx, my in ((0.55, 0.72), (0.62, 0.84)):
        mxp, myp = x + int(w * mx), y + int(h * my)
        draw.ellipse([mxp - 4, myp - 4, mxp + 4, myp + 4], fill=(20, 20, 22))
        draw.text((mxp + 6, myp - 5), "MINE?", font=F(8, bold=True), fill=(255, 255, 255))
    _chip(draw, x + 8, y + 8, "SUPERTANKER  2M+ BARRELS", NAVY, (255, 253, 246))


def scene_kyiv(draw, x, y, w, h):
    """Night Kyiv: skyline, drones, interception flashes, launch/down bars."""
    _sky(draw, x, y, w, h, (10, 18, 44), (40, 58, 96))
    for sx, sy in ((0.08, 0.12), (0.22, 0.08), (0.45, 0.14), (0.68, 0.07),
                   (0.85, 0.16), (0.94, 0.09), (0.35, 0.22), (0.58, 0.20)):
        draw.ellipse([x + int(w * sx) - 1, y + int(h * sy) - 1,
                      x + int(w * sx) + 1, y + int(h * sy) + 1], fill=(255, 255, 255))
    # moon
    draw.ellipse([x + int(w * 0.90) - 9, y + 8, x + int(w * 0.90) + 9, y + 26],
                 fill=(240, 236, 210))
    # skyline silhouettes with lit windows
    base = y + int(h * 0.66)
    bx = x + 4
    for bw, bh in ((26, 52), (34, 74), (22, 44), (30, 64), (26, 50), (36, 82), (24, 46), (30, 58)):
        draw.rectangle([bx, base - bh, bx + bw, base], fill=(14, 20, 38))
        for wy in range(base - bh + 8, base - 6, 12):
            for wx in range(bx + 5, bx + bw - 4, 10):
                if (wx + wy) % 3 == 0:
                    draw.rectangle([wx, wy, wx + 3, wy + 4], fill=(250, 200, 90))
        bx += bw + 4
    # church dome
    dx = x + int(w * 0.52)
    draw.rectangle([dx - 10, base - 30, dx + 10, base], fill=(14, 20, 38))
    draw.pieslice([dx - 12, base - 46, dx + 12, base - 22], 180, 360, fill=(60, 90, 140))
    # drones + interception flashes
    for dxp, dyp in ((0.18, 0.28), (0.40, 0.20), (0.62, 0.30), (0.78, 0.22)):
        px, py = x + int(w * dxp), y + int(h * dyp)
        draw.ellipse([px - 3, py - 2, px + 3, py + 2], fill=(20, 20, 22))
        draw.line([(px - 8, py), (px - 3, py)], fill=(20, 20, 22), width=1)
        draw.line([(px + 3, py), (px + 8, py)], fill=(20, 20, 22), width=1)
    for fx_, fy_ in ((0.30, 0.38), (0.70, 0.40)):
        px, py = x + int(w * fx_), y + int(h * fy_)
        for a in range(8):
            ang = a * math.pi / 4
            draw.line([(px, py), (px + int(7 * math.cos(ang)), py + int(7 * math.sin(ang)))],
                      fill=(250, 180, 60), width=1)
    # bottom bars: launched vs downed, labels inside the bars
    by = y + h - 26
    draw.rectangle([x + 8, by, x + w - 8, by + 8], fill=(120, 120, 124))
    draw.text((x + 12, by + 1), "140 LAUNCHED", font=F(7, bold=True), fill=(255, 255, 255))
    bw_ = int((w - 16) * 101 / 140)
    draw.rectangle([x + 8, by + 11, x + 8 + bw_, by + 19], fill=(46, 98, 140))
    draw.text((x + 12, by + 12), "101 DOWNED", font=F(7, bold=True), fill=(255, 255, 255))


def scene_ballot(draw, x, y, w, h):
    _sky(draw, x, y, w, h, (200, 220, 238), (240, 240, 236))
    # Taipei 101 silhouette
    bx = x + int(w * 0.10)
    for i, bw in enumerate((34, 28, 22, 16, 10)):
        draw.rectangle([bx + (34 - bw) // 2, y + int(h * 0.28) + i * 9,
                        bx + (34 - bw) // 2 + bw, y + int(h * 0.28) + (i + 1) * 9],
                       fill=(70, 80, 100))
    draw.line([(bx + 17, y + int(h * 0.28) - 10), (bx + 17, y + int(h * 0.28))],
              fill=(70, 80, 100), width=2)
    # ground + ballot box with green check
    draw.rectangle([x, y + int(h * 0.74), x + w, y + h], fill=(196, 188, 168))
    vx, vy = x + int(w * 0.58), y + int(h * 0.52)
    draw.rectangle([vx, vy, vx + 30, vy + 24], fill=(240, 240, 236))
    draw.rectangle([vx - 4, vy - 6, vx + 34, vy], fill=(200, 200, 196))
    draw.line([(vx + 5, vy + 12), (vx + 12, vy + 19), (vx + 25, vy + 5)],
              fill=(30, 107, 52), width=3)
    _chip(draw, x + 6, y + 6, "KMT 11 \u00b7 DPP 10", NAVY, (255, 253, 246))


def scene_tennis(draw, x, y, w, h):
    _sky(draw, x, y, w, h, (180, 210, 230), (226, 232, 238))
    # court
    draw.rectangle([x, y + int(h * 0.55), x + w, y + h], fill=(58, 110, 74))
    draw.rectangle([x, y + int(h * 0.55), x + w, y + int(h * 0.62)], fill=(30, 90, 55))
    draw.line([(x + int(w * 0.5), y + int(h * 0.62)), (x + int(w * 0.5), y + h)],
              fill=(255, 255, 255), width=1)
    # net
    draw.rectangle([x + 6, y + int(h * 0.44), x + w - 6, y + int(h * 0.52)], fill=(220, 220, 220))
    for nx in range(10, w - 6, 8):
        draw.line([(x + nx, y + int(h * 0.44)), (x + nx, y + int(h * 0.52))],
                  fill=(150, 150, 150), width=1)
    # ball + trophy
    draw.ellipse([x + int(w * 0.72), y + int(h * 0.30), x + int(w * 0.72) + 9,
                  y + int(h * 0.30) + 9], fill=(200, 220, 60))
    tx, ty = x + int(w * 0.16), y + int(h * 0.24)
    draw.ellipse([tx, ty, tx + 16, ty + 12], fill=(210, 170, 60))
    draw.rectangle([tx + 4, ty + 12, tx + 12, ty + 22], fill=(210, 170, 60))
    draw.rectangle([tx + 2, ty + 22, tx + 14, ty + 25], fill=(180, 140, 40))
    _chip(draw, x + 6, y + 6, "ITALY 2\u20131 SPAIN", NAVY, (255, 253, 246))


def scene_race(draw, x, y, w, h):
    _sky(draw, x, y, w, h, (30, 30, 44), (90, 70, 90))
    # floodlight, left only
    draw.line([(x + int(w * 0.12), y + 8), (x + int(w * 0.12), y + int(h * 0.22))],
              fill=(180, 180, 190), width=2)
    draw.ellipse([x + int(w * 0.12) - 5, y + 4, x + int(w * 0.12) + 5, y + 12],
                 fill=(255, 240, 180))
    # track
    draw.rectangle([x, y + int(h * 0.60), x + w, y + h], fill=(40, 40, 46))
    draw.line([(x, y + int(h * 0.72)), (x + w, y + int(h * 0.72))],
              fill=(255, 255, 255), width=1)
    for cx in range(8, w, 18):
        draw.line([(x + cx, y + int(h * 0.84)), (x + cx + 8, y + int(h * 0.84))],
                  fill=(255, 255, 255), width=2)
    # F1 car, bigger so it reads at 110px wide
    cx, cy = x + int(w * 0.34), y + int(h * 0.48)
    draw.polygon([(cx - 34, cy + 4), (cx + 32, cy + 4), (cx + 36, cy + 12),
                  (cx - 30, cy + 12)], fill=(179, 35, 27))
    draw.ellipse([cx - 14, cy + 10, cx - 4, cy + 20], fill=(20, 20, 22))
    draw.ellipse([cx + 16, cy + 10, cx + 26, cy + 20], fill=(20, 20, 22))
    draw.rectangle([cx + 34, cy - 2, cx + 38, cy + 4], fill=(20, 20, 22))
    # checkered flag, top right
    fx, fy = x + w - 32, y + 6
    for i in range(5):
        for j in range(3):
            if (i + j) % 2 == 0:
                draw.rectangle([fx + i * 6, fy + j * 6, fx + i * 6 + 6, fy + j * 6 + 6],
                               fill=(20, 20, 22))
    _chip(draw, x + 6, y + 6, "10TH WIN", NAVY, (255, 253, 246))


def scene_school(draw, x, y, w, h):
    _sky(draw, x, y, w, h, (226, 232, 238), (244, 240, 228))
    # mountains
    draw.polygon([(x, y + h), (x + int(w * 0.30), y + int(h * 0.30)),
                  (x + int(w * 0.62), y + int(h * 0.30)), (x + w, y + h)], fill=(120, 110, 96))
    draw.polygon([(x + int(w * 0.55), y + h), (x + int(w * 0.78), y + int(h * 0.42)),
                  (x + w, y + h)], fill=(100, 92, 80))
    # sun
    draw.ellipse([x + int(w * 0.78), y + int(h * 0.10), x + int(w * 0.78) + 11,
                  y + int(h * 0.10) + 11], fill=(250, 200, 90))
    # school building, red roof, windows
    draw.rectangle([x + int(w * 0.24), y + int(h * 0.52), x + int(w * 0.66), y + h],
                   fill=(196, 178, 140))
    draw.polygon([(x + int(w * 0.20), y + int(h * 0.52)), (x + int(w * 0.46), y + int(h * 0.34)),
                  (x + int(w * 0.70), y + int(h * 0.52))], fill=(140, 50, 40))
    for wx in (0.30, 0.40, 0.50, 0.58):
        draw.rectangle([x + int(w * wx), y + int(h * 0.60), x + int(w * wx) + 7,
                        y + int(h * 0.72)], fill=(60, 80, 110))
    # dust / rubble at the base
    for rx, ry, rr in ((0.14, 0.88, 3), (0.20, 0.92, 2), (0.80, 0.90, 3), (0.86, 0.86, 2)):
        draw.ellipse([x + int(w * rx) - rr, y + int(h * ry) - rr,
                      x + int(w * rx) + rr, y + int(h * ry) + rr], fill=(120, 110, 96))
    _chip(draw, x + 6, y + 6, "10 DEAD \u00b7 110 HURT", RED, (255, 253, 246))


def scene_quake(draw, x, y, w, h):
    _sky(draw, x, y, w, h, (240, 226, 200), (250, 240, 220))
    # skyline
    bx = x + 4
    for bw, bh in ((14, 40), (18, 58), (12, 34), (20, 48), (14, 30)):
        draw.rectangle([bx, y + h - bh, bx + bw, y + h], fill=(70, 70, 78))
        bx += bw + 3
    # ground crack
    cx = x + int(w * 0.30)
    draw.line([(cx, y + int(h * 0.55)), (cx + 6, y + int(h * 0.70)),
               (cx + 12, y + int(h * 0.45)), (cx + 18, y + int(h * 0.72)),
               (cx + 26, y + int(h * 0.52)), (cx + 34, y + int(h * 0.68))],
              fill=RED, width=2)
    draw.line([(x, y + int(h * 0.62)), (x + w, y + int(h * 0.62))], fill=(120, 110, 96), width=1)
    # pier
    draw.line([(x + int(w * 0.62), y + int(h * 0.55)), (x + w - 4, y + int(h * 0.55))],
              fill=(90, 80, 70), width=2)
    for px in range(int(w * 0.66), w - 4, 12):
        draw.line([(x + px, y + int(h * 0.55)), (x + px, y + int(h * 0.66))],
                  fill=(90, 80, 70), width=1)
    _chip(draw, x + 6, y + 6, "M5.0 \u00b7 100+ SHOCKS", RED, (255, 253, 246))


def scene_capsule(draw, x, y, w, h):
    _sky(draw, x, y, w, h, (16, 26, 52), (48, 72, 120))
    for sx, sy in ((0.15, 0.18), (0.35, 0.10), (0.60, 0.22), (0.82, 0.12), (0.92, 0.30),
                   (0.25, 0.30), (0.48, 0.08)):
        draw.ellipse([x + int(w * sx) - 1, y + int(h * sy) - 1,
                      x + int(w * sx) + 1, y + int(h * sy) + 1], fill=(255, 255, 255))
    # parachute + capsule
    cx, cy = x + w // 2, y + int(h * 0.30)
    draw.pieslice([cx - 26, cy - 20, cx + 26, cy + 20], 180, 360, fill=(230, 90, 40))
    draw.line([(cx - 26, cy), (cx - 8, cy + 22)], fill=(255, 255, 255), width=1)
    draw.line([(cx + 26, cy), (cx + 8, cy + 22)], fill=(255, 255, 255), width=1)
    draw.line([(cx, cy - 4), (cx, cy + 22)], fill=(255, 255, 255), width=1)
    draw.rounded_rectangle([cx - 12, cy + 20, cx + 12, cy + 40], radius=5, fill=(200, 200, 205))
    draw.rectangle([cx - 12, cy + 28, cx + 12, cy + 31], fill=(179, 35, 27))
    # desert ground + search lights
    draw.rectangle([x, y + int(h * 0.82), x + w, y + h], fill=(190, 160, 110))
    draw.line([(x + 8, y + int(h * 0.82)), (cx - 6, y + int(h * 0.66))],
              fill=(255, 240, 180), width=1)
    draw.line([(x + w - 8, y + int(h * 0.82)), (cx + 6, y + int(h * 0.66))],
              fill=(255, 240, 180), width=1)
    _chip(draw, x + 6, y + 6, "3 ASTRONAUTS HOME", NAVY, (255, 253, 246))


def scene_ebola(draw, x, y, w, h):
    """Treatment centre: tent, PPE worker, red-cross flag, dawn sky."""
    _sky(draw, x, y, w, h, (226, 214, 196), (244, 238, 224))
    # ground
    draw.rectangle([x, y + int(h * 0.72), x + w, y + h], fill=(190, 172, 138))
    # tent
    tx = x + int(w * 0.10)
    draw.polygon([(tx, y + int(h * 0.72)), (tx + 26, y + int(h * 0.38)),
                  (tx + 52, y + int(h * 0.72))], fill=(240, 238, 230))
    draw.rectangle([tx + 22, y + int(h * 0.58), tx + 30, y + int(h * 0.72)], fill=(60, 60, 64))
    draw.line([(tx + 26, y + int(h * 0.38)), (tx + 26, y + int(h * 0.28))],
              fill=(120, 110, 96), width=2)
    # red-cross flag on the tent
    draw.rectangle([tx + 26, y + int(h * 0.28), tx + 40, y + int(h * 0.38)], fill=(255, 255, 255))
    draw.rectangle([tx + 31, y + int(h * 0.29), tx + 35, y + int(h * 0.37)], fill=(179, 35, 27))
    draw.rectangle([tx + 27, y + int(h * 0.32), tx + 39, y + int(h * 0.34)], fill=(179, 35, 27))
    # PPE worker: white suit, hood, blue visor
    wx, wy = x + int(w * 0.68), y + int(h * 0.48)
    draw.rounded_rectangle([wx - 7, wy, wx + 7, wy + 26], radius=4, fill=(245, 245, 240))
    draw.ellipse([wx - 6, wy - 12, wx + 6, wy], fill=(245, 245, 240))
    draw.rectangle([wx - 4, wy - 8, wx + 4, wy - 2], fill=(46, 98, 140))
    draw.rectangle([wx - 9, wy + 6, wx - 5, wy + 16], fill=(245, 245, 240))
    draw.rectangle([wx + 5, wy + 6, wx + 9, wy + 16], fill=(245, 245, 240))
    # sun
    draw.ellipse([x + int(w * 0.82), y + int(h * 0.08), x + int(w * 0.82) + 10,
                  y + int(h * 0.08) + 10], fill=(250, 200, 90))
    _chip(draw, x + 6, y + 6, "6,025 DEAD \u00b7 49.2%", RED, (255, 253, 246))


def scene_wedding(draw, x, y, w, h):
    """Village wedding venue: houses, smoke column, jet high above."""
    _sky(draw, x, y, w, h, (232, 226, 210), (246, 242, 230))
    # hills + houses
    draw.polygon([(x, y + h), (x + int(w * 0.25), y + int(h * 0.55)),
                  (x + int(w * 0.55), y + int(h * 0.55)), (x + w, y + h)], fill=(150, 140, 118))
    draw.rectangle([x, y + int(h * 0.74), x + w, y + h], fill=(196, 188, 168))
    for hx, hw_ in ((0.12, 22), (0.36, 18), (0.62, 24)):
        px = x + int(w * hx)
        draw.rectangle([px, y + int(h * 0.62), px + hw_, y + int(h * 0.74)], fill=(210, 196, 164))
        draw.polygon([(px - 3, y + int(h * 0.62)), (px + hw_ // 2, y + int(h * 0.52)),
                      (px + hw_ + 3, y + int(h * 0.62))], fill=(140, 50, 40))
    # smoke column from the venue
    sx = x + int(w * 0.46)
    for i, (sy, sr) in enumerate(((0.42, 6), (0.32, 8), (0.22, 10), (0.12, 8))):
        draw.ellipse([sx - sr, y + int(h * sy) - sr, sx + sr, y + int(h * sy) + sr],
                     fill=(110, 108, 104))
    # jet silhouette high up
    jx, jy = x + int(w * 0.72), y + int(h * 0.14)
    draw.polygon([(jx, jy), (jx + 14, jy + 3), (jx, jy + 6), (jx + 3, jy + 3)],
                 fill=(40, 40, 46))
    _chip(draw, x + 6, y + 6, "21 DEAD \u00b7 60+ HURT", RED, (255, 253, 246))


def scene_swiss(draw, x, y, w, h):
    _sky(draw, x, y, w, h, (216, 228, 240), (240, 242, 246))
    # alps
    draw.polygon([(x, y + h), (x + int(w * 0.30), y + int(h * 0.45)),
                  (x + int(w * 0.60), y + int(h * 0.45)), (x + w, y + h)], fill=(150, 160, 175))
    draw.polygon([(x + int(w * 0.55), y + h), (x + int(w * 0.78), y + int(h * 0.55)),
                  (x + w, y + h)], fill=(130, 142, 158))
    draw.polygon([(x + int(w * 0.26), y + int(h * 0.50)), (x + int(w * 0.30), y + int(h * 0.45)),
                  (x + int(w * 0.34), y + int(h * 0.50))], fill=(255, 255, 255))
    draw.ellipse([x + int(w * 0.80), y + int(h * 0.10), x + int(w * 0.80) + 11,
                  y + int(h * 0.10) + 11], fill=(250, 200, 90))
    # swiss flag on a pole
    fx, fy = x + int(w * 0.14), y + int(h * 0.30)
    draw.line([(fx, fy), (fx, y + int(h * 0.72))], fill=(90, 80, 70), width=2)
    draw.rectangle([fx, fy, fx + 26, fy + 18], fill=(200, 30, 30))
    draw.rectangle([fx + 11, fy + 3, fx + 15, fy + 15], fill=(255, 255, 255))
    draw.rectangle([fx + 5, fy + 7, fx + 21, fy + 11], fill=(255, 255, 255))
    # ballot box
    bx, by = x + int(w * 0.62), y + int(h * 0.60)
    draw.rectangle([bx, by, bx + 24, by + 16], fill=(240, 240, 236))
    draw.rectangle([bx - 3, by - 4, bx + 27, by], fill=(200, 200, 196))
    draw.line([(bx + 4, by + 8), (bx + 10, by + 13), (bx + 20, by + 3)],
              fill=(30, 107, 52), width=2)
    _chip(draw, x + 6, y + 6, "ARMS 54% \u00b7 BAN 60%", NAVY, (255, 253, 246))


SCENES = {"parliament": scene_parliament, "tanker": scene_tanker, "kyiv": scene_kyiv,
          "ballot": scene_ballot, "tennis": scene_tennis, "race": scene_race,
          "school": scene_school, "quake": scene_quake, "capsule": scene_capsule,
          "ebola": scene_ebola, "wedding": scene_wedding, "swiss": scene_swiss}

# ---------------------------------------------------------------- cards
def hero_card(draw, x, y, w, h, st):
    num, region, place, head, deck, why, src, status, scene, _tag = st
    draw.rectangle([x, y, x + w, y + h], fill=CARD, outline=LINE, width=1)
    SCENES[scene](draw, x + 1, y + 1, w - 2, 128)
    rule(draw, x + 1, y + 129, x + w - 1, color=RED, width=2)
    cy = y + 135
    draw.text((x + 10, cy), "%02d" % num, font=F(11, bold=True), fill=RED)
    track(draw, x + 34, cy + 1, region + "  \u00b7  " + place, F(9, bold=True), NAVY2, spacing=1)
    cy += 15
    f, lines = fit(draw, head, [19, 18, 17], w - 20, 2)
    for ln in lines:
        draw.text((x + 10, cy), ln, font=f, fill=NAVY)
        cy += int(f.size * 1.05)
    cy += 2
    df = F(10)
    for ln in wrap(draw, deck, df, w - 20)[:3]:
        draw.text((x + 10, cy), ln, font=df, fill=INK)
        cy += 12
    cy += 2
    wf = F(10, italic=True)
    for ln in wrap(draw, "Why it matters: " + why, wf, w - 20)[:2]:
        draw.text((x + 10, cy), ln, font=wf, fill=(90, 40, 30))
        cy += 12
    draw.text((x + 10, y + h - 14), src, font=F(8), fill=MUTE)
    badge(draw, x + w - 66, y + h - 15, status, STATUS_COLOR[status])
    return y + h


def small_card(draw, x, y, w, h, st):
    num, region, place, head, deck, src, status, scene, tag = st
    draw.rectangle([x, y, x + w, y + h], fill=CARD, outline=LINE, width=1)
    SCENES[scene](draw, x + 1, y + 1, 110, h - 2)
    tx = x + 118
    twd = w - 126
    cy = y + 7
    draw.text((tx, cy), "%02d" % num, font=F(10, bold=True), fill=RED)
    kx = tx + 24
    kick = region + " \u00b7 " + place
    if tag:
        kick += " \u00b7 " + tag
    track(draw, kx, cy + 1, kick, F(8, bold=True), NAVY2, spacing=0)
    cy += 14
    f, lines = fit(draw, head, [13, 12], twd, 2)
    for ln in lines:
        draw.text((tx, cy), ln, font=f, fill=NAVY)
        cy += int(f.size * 1.05)
    cy += 1
    df = F(9)
    for ln in wrap(draw, deck, df, twd)[:3]:
        draw.text((tx, cy), ln, font=df, fill=INK)
        cy += 11
    draw.text((tx, y + h - 13), src, font=F(8), fill=MUTE)
    badge(draw, x + w - 62, y + h - 14, status, STATUS_COLOR[status])
    return y + h


def numbers_bar(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=NAVY)
    n = len(NUMBERS)
    cw = w / n
    for i, (big, lab) in enumerate(NUMBERS):
        cx = x + cw * i + cw / 2
        draw.text((cx, y + 2), big, font=F(16, bold=True), fill=(255, 255, 255), anchor="ma")
        draw.text((cx, y + 19), lab, font=F(8, bold=True), fill=(200, 205, 215), anchor="ma")
        if i:
            draw.line([(x + cw * i, y + 4), (x + cw * i, y + h - 4)], fill=(70, 90, 130), width=1)


def region_pills(draw, x, y, w):
    cx = x
    for r in REGIONS:
        f = F(9, bold=True)
        pw = int(tw(draw, r, f)) + 14
        draw.rounded_rectangle([cx, y, cx + pw, y + 16], radius=8, outline=NAVY2, width=1)
        draw.text((cx + pw / 2, y + 3), r, font=f, fill=NAVY2, anchor="ma")
        cx += pw + 5
    return cx


def timeline(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(238, 232, 214))
    draw.text((x + 8, y + 7), "SUNDAY IN UTC", font=F(9, bold=True), fill=NAVY)
    n = len(TIMELINE)
    cw = (w - 110) / n
    for i, (t, s) in enumerate(TIMELINE):
        tx = x + 110 + cw * i
        draw.text((tx, y + 2), t, font=F(9, bold=True), fill=RED)
        lines = wrap(draw, s, F(9), cw - 6)[:2]
        for j, ln in enumerate(lines):
            draw.text((tx, y + 12 + j * 9), ln, font=F(9), fill=INK)


def world_map(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=MAPBG, outline=LINE, width=1)
    draw.text((x + 8, y + 5), "WHERE IT HAPPENED", font=F(10, bold=True), fill=(255, 255, 255))
    polys = [
        [(0.06, 0.22), (0.10, 0.14), (0.20, 0.12), (0.27, 0.18), (0.24, 0.30),
         (0.20, 0.42), (0.14, 0.44), (0.10, 0.34), (0.05, 0.28)],
        [(0.20, 0.50), (0.26, 0.48), (0.30, 0.56), (0.28, 0.68), (0.24, 0.80), (0.20, 0.62)],
        [(0.44, 0.16), (0.50, 0.12), (0.56, 0.16), (0.55, 0.24), (0.48, 0.26), (0.44, 0.22)],
        [(0.46, 0.34), (0.54, 0.32), (0.60, 0.38), (0.58, 0.52), (0.52, 0.62),
         (0.48, 0.52), (0.44, 0.42)],
        [(0.56, 0.14), (0.70, 0.10), (0.86, 0.14), (0.92, 0.22), (0.88, 0.34),
         (0.80, 0.42), (0.72, 0.36), (0.64, 0.30), (0.58, 0.24)],
        [(0.82, 0.46), (0.86, 0.44), (0.88, 0.50), (0.84, 0.54), (0.81, 0.50)],
        [(0.86, 0.70), (0.92, 0.68), (0.95, 0.76), (0.90, 0.82), (0.86, 0.76)],
    ]
    for poly in polys:
        pts = [(x + int(px * w), y + int(py * h)) for px, py in poly]
        draw.polygon(pts, fill=MAPLAND, outline=(200, 192, 160))
    for num, label, px, py in PINS:
        cx, cy = x + int(px * w), y + int(py * h)
        draw.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=RED, outline=(255, 255, 255), width=1)
        draw.text((cx, cy), str(num), font=F(8, bold=True), fill=(255, 255, 255), anchor="mm")
    draw.text((x + 8, y + h - 26),
              "01 Madrid \u00b7 02 Kyiv \u00b7 03 Hormuz \u00b7 04 Taipei \u00b7 05 Kunar \u00b7 06 Kinshasa",
              font=F(8), fill=(210, 215, 225))
    draw.text((x + 8, y + h - 15),
              "07 Moe Bye \u00b7 08 Bern \u00b7 09 Melbourne \u00b7 10 Los Angeles \u00b7 11 Cape Canaveral \u00b7 12 Dongfeng",
              font=F(8), fill=(210, 215, 225))


def also_list(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=CARD, outline=LINE, width=1)
    draw.text((x + 10, y + 5), "ALSO ON SUNDAY", font=F(12, bold=True), fill=NAVY)
    draw.text((x + w - 10, y + 6), "13\u201347", font=F(10, bold=True), fill=RED, anchor="ra")
    rule(draw, x + 10, y + 22, x + w - 10, color=LINE)
    ncols = 3
    rows = (len(ALSO) + ncols - 1) // ncols
    colw = (w - 20 - 2 * 12) // ncols
    bf = F(9, bold=True)
    pf = F(8, bold=True)
    f = F(9)
    for i, (num, place, s) in enumerate(ALSO):
        col = i // rows
        row = i % rows
        tx = x + 10 + col * (colw + 12)
        ty = y + 27 + row * 9
        draw.text((tx, ty), "%02d" % num, font=bf, fill=RED)
        px = tx + 22
        draw.text((px, ty), place, font=pf, fill=NAVY2)
        sx = px + int(tw(draw, place, pf)) + 4
        line = s
        while tw(draw, line, f) > (tx + colw - sx) and len(line) > 4:
            line = line[:-2]
        if line != s:
            line = line.rstrip() + "\u2026"
        draw.text((sx, ty), line, font=f, fill=INK)
    return y + h


def date_check(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(255, 250, 232), outline=GOLD, width=1)
    draw.text((x + 10, y + 5), "DATE CHECK", font=F(10, bold=True), fill=(120, 80, 0))
    draw.text((x + 10, y + 19), "IN \u00b7 OUT \u00b7 NEXT", font=F(8, bold=True), fill=(120, 80, 0))
    f = F(10)
    tf = F(10, bold=True)
    rows = [
        ("IN", "Reported Sunday, happened Saturday: Taiwan vote \u00b7 Kunar blast \u00b7 LA quake \u00b7 Myanmar wedding strike \u00b7 Victoria election \u00b7 Ebola data"),
        ("LEFT OUT", "Not 29 Nov: Thursday's Hormuz blasts (26 Nov) \u00b7 Thanksgiving parade (Thu 26 Nov) \u00b7 Magway school strike (Thu 26 Nov)"),
        ("NOT YET", "OPEC+ 2027 quotas wait until June \u00b7 Cygnus arrives Tue 1 Dec \u00b7 Spain's new parliament sits 23 Dec"),
    ]
    cy = y + 5
    for tag, ln in rows:
        draw.text((x + 108, cy), tag, font=tf, fill=RED)
        draw.text((x + 170, cy), ln, font=f, fill=INK)
        cy += 12
    return y + h


def footer(draw, x, y, w):
    f = F(8)
    draw.text((x, y), "OFFICIAL \u2014 from the body itself    CONFIRMED \u2014 two independent sources    REPORTED \u2014 one source or witness    CLAIM \u2014 asserted, not verified",
              font=f, fill=MUTE)
    draw.text((x, y + 11), "Sources: Reuters \u00b7 AP \u00b7 AFP \u00b7 Al Jazeera \u00b7 NASA \u00b7 Focus Taiwan \u00b7 Dawn \u00b7 USGS \u00b7 CGTN \u00b7 Swissinfo \u00b7 Pajhwok \u00b7 ABC \u00b7 MSF \u00b7 FIDE.  All times UTC. Every story is dated 29 November 2026 unless the DATE CHECK says otherwise.",
              font=f, fill=MUTE)


# ---------------------------------------------------------------- assembly
def build():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    M = 18
    CW = W - 2 * M
    y = 10
    # top strip
    track(draw, M, y, "THE WORLD IN ONE DAY", F(10, bold=True), NAVY, spacing=3)
    draw.text((W - M, y), "47 DATED STORIES  \u00b7  12 REGIONS  \u00b7  13 DRAWN SCENES  \u00b7  DAY 333 OF 2026",
              font=F(10, bold=True), fill=MUTE, anchor="ra")
    y += 14
    rule(draw, M, y, W - M, color=NAVY, width=2)
    y += 6
    # masthead: date, then red ticker, then the number strip
    draw.text((W // 2, y), "Sunday 29 November 2026", font=F(42, bold=True),
              fill=NAVY, anchor="ma")
    y += 46
    tick = "SPAIN'S RIGHT WINS 184   \u00b7   MINES HIT 3 TANKERS IN HORMUZ   \u00b7   ZELENSKY OFFERS CEASEFIRE"
    draw.text((W // 2, y), tick, font=F(13, bold=True), fill=RED, anchor="ma")
    y += 16
    rule(draw, M, y, W - M, color=RED, width=2)
    y += 6
    numbers_bar(draw, M, y, CW, 30)
    y += 34
    # hero row
    hw = (CW - 16) // 3
    for i, st in enumerate(HEROES):
        hero_card(draw, M + i * (hw + 8), y, hw, 272, st)
    y += 278
    # small cards 3x3
    for r in range(3):
        for c in range(3):
            st = CARDS[r * 3 + c]
            small_card(draw, M + c * (hw + 8), y, hw, 100, st)
        y += 106
    y -= 6
    # region pills
    region_pills(draw, M, y, CW)
    y += 20
    # timeline
    timeline(draw, M, y, CW, 30)
    y += 34
    # map + also
    map_w = 320
    world_map(draw, M, y, map_w, 150)
    also_list(draw, M + map_w + 8, y, CW - map_w - 8, 150)
    y += 154
    # date check
    date_check(draw, M, y, CW, 46)
    y += 50
    # footer
    footer(draw, M, y, CW)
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
