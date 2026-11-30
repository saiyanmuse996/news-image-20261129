#!/usr/bin/env python3
"""news-image v17 — hand-written from scratch (no prior version code read).
Removes pills + timeline from the midband; space goes to a bigger map and
card breathing room. Everything else keeps v16's geometry/text (v10 text
verbatim). Deterministic: no randomness, no timestamps, fixed fonts.
"""
from PIL import Image, ImageDraw, ImageFont
import math, hashlib, sys

W, H = 1024, 1024
CREAM = (245, 240, 225)
NAVY = (18, 32, 66)
INK = (30, 42, 72)
RED = (178, 34, 34)
GREEN = (40, 140, 70)
GRAY = (150, 148, 138)
MAPLAND = (232, 230, 214)
OFFICIAL = (40, 120, 60)
REPORTED = (150, 120, 40)
MUTED = (110, 108, 96)

F = "/usr/share/fonts/truetype/liberation/"
def sf(sz, bold=False, italic=False):
    if italic:
        return ImageFont.truetype(F + "LiberationSerif-Italic.ttf", sz)
    return ImageFont.truetype(
        F + ("LiberationSerif-Bold.ttf" if bold else "LiberationSerif-Regular.ttf"), sz)
def ss(sz, bold=False):
    return ImageFont.truetype(
        F + ("LiberationSans-Bold.ttf" if bold else "LiberationSans-Regular.ttf"), sz)

def wrap(draw, text, font, width):
    words = text.split(" ")
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= width or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

def draw_tracked(draw, xy, text, font, fill, tracking=2):
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=font, fill=fill)
        x += draw.textlength(ch, font=font) + tracking
    return x

def chip(draw, right, y, text, color):
    f = ss(9, True)
    tw = draw.textlength(text, font=f)
    w = int(tw) + 12
    x0 = right - w
    draw.rounded_rectangle([x0, y, right, y + 13], radius=3, outline=color, width=1)
    draw.text((x0 + 6, y + 2), text, font=f, fill=color)
    return x0

def eyebrow(draw, x, y, num, rest):
    f = ss(9, True)
    draw.text((x, y), num, font=f, fill=RED)
    nx = x + draw.textlength(num, font=f)
    draw.text((nx, y), rest, font=f, fill=NAVY)

# ---------------------------------------------------------------- text data
MAST_EYE_L = "THE WORLD IN ONE DAY"
MAST_EYE_R = "46 DATED STORIES · 12 REGIONS · 13 DRAWN SCENES · DAY 333 OF 2026"
MAST_TITLE = "Sunday 29 November 2026"
TICKER = "SPAIN'S RIGHT WINS 184 · MINES HIT 3 TANKERS IN HORMUZ · ZELENSKY OFFERS CEASEFIRE"

HEROES = [
    dict(num="01", rest=" W EUROPE · MADRID", title="Spain's right wins a majority", tsz=25,
         body="PP 132, PSOE 116, Vox 52. PP plus Vox take 184 of 350 seats, past the 176 majority. "
              "Sánchez concedes and calls Feijóo; turnout near 80%, the highest in four decades.",
         why="Why it matters: First right-wing majority since 2011. A new parliament sits on 23 December.",
         src="REUTERS · AL JAZEERA", chip="CONFIRMED", chipc=NAVY),
    dict(num="02", rest=" MIDDLE EAST · HORMUZ", title="Mines hit 3 tankers in Hormuz", tsz=24,
         body="The IRGC Navy says mines struck a supertanker north of Khasab and a second vessel east of "
              "the strait; a third exploded off Ghanam Island and was abandoned.",
         why="Why it matters: CENTCOM says it destroyed an IRGC minelayer before any mines were laid; "
              "the main lanes stay mine-free.",
         src="REUTERS · ALJAZEERA · AP", chip="CLAIM", chipc=RED),
    dict(num="03", rest=" E EUROPE · KYIV", title="Zelensky offers a ceasefire", tsz=25,
         body='Ready to stop "where we are" along the current front line — "a very big compromise". '
              "Russia launched 140 drones overnight; Ukraine says 101 were downed.",
         why="Why it matters: The first time Kyiv has publicly offered to freeze the line. "
              "Moscow has not answered.",
         src="ALJAZEERA · UKRAINSKA PRAVDA", chip="REPORTED", chipc=REPORTED),
]

CARDS = [
    # (col, row, num, rest, title, body, src, chip, chipcolor, scene, caption)
    (0, 0, "04", " E ASIA · TAIPEI · VOTE SAT", "Taiwan count ends: KMT 11, DPP 10",
     "Final count: KMT 11, DPP 10, independent 1 of 22. Chiang Wan-an re-elected in Taipei, 53.7%. "
     "Nuclear referendum passes 61.99%.",
     "FOCUS TAIWAN", "CONFIRMED", NAVY, "ballot", "KMT 11 · DPP 10"),
    (1, 0, "05", " W EUROPE · BOLOGNA", "Italy win the Davis Cup again",
     "Italy beat Spain 2-1 in Bologna. Musetti and Vavassori took the deciding doubles 6-2, 7-5 — "
     "a fourth straight title.",
     "AP", "CONFIRMED", NAVY, "tennis", None),
    (2, 0, "06", " MIDDLE EAST · LUSAIL", "Antonelli wins in Qatar",
     "Antonelli takes his 10th win of the season and the world title. Russell second, +31.476s; "
     "Piastri third.",
     "MOTORSPORT", "CONFIRMED", NAVY, "racecar", None),
    (0, 1, "07", " S ASIA · KUNAR · SAT 28 NOV", "Blast kills 10 pupils in Kunar",
     "A mining explosives depot blew up beside a school in Asadabad: 10 pupils dead, 110 hurt, "
     "mostly children. Negligence blamed.",
     "PAJHWOK", "REPORTED", REPORTED, "house", None),
    (1, 1, "08", " N AMERICA · LOS ANGELES · SAT 28 NOV", "M5.0 quake shakes Los Angeles",
     "Saturday 09:30 PT, 3.7 miles off Manhattan Beach: 100+ aftershocks, largest M4.5. "
     "Biggest since 2014.",
     "USGS", "CONFIRMED", NAVY, "seismo", None),
    (2, 1, "09", " SPACE · INNER MONGOLIA", "Shenzhou-23 comes home",
     "Undocked 15:42 UTC, landed 21:21 UTC. Aboard: Zhang Zhiyun, Lai Kai-yang (Hong Kong's first) "
     "and Muhammad Zeeshan Ali (Pakistan's first).",
     "CGTN", "OFFICIAL", OFFICIAL, "capsule", None),
    (0, 2, "10", " S ASIA · KOHLU", "Gunmen kill 11 miners in Kohlu",
     "Eleven coal miners from the Chamlhang mines were abducted from two pickups in Hosri and "
     "shot dead. No group has claimed it.",
     "DAWN", "REPORTED", REPORTED, "kohlu", None),
    (1, 2, "11", " AFRICA · WEST KORDOFAN", "Drones kill 14 in West Kordofan",
     "Two strikes: eight dead in a vehicle heading to Ghubeish market, six at a restaurant. "
     "An observatory blames army drones.",
     "AFP", "REPORTED", REPORTED, "drone", None),
    (2, 2, "12", " W EUROPE · BERN", "Swiss back looser arms exports",
     "Arms-export easing passes 54.3%, letting sales to 36 partner states even in wartime. "
     "The fireworks ban passes 59.8%.",
     "SWISSINFO", "CONFIRMED", NAVY, "swiss", None),
]

ALSO = [
    ("13", "VICTORIA", "Coalition wins; Wilson, 36, to be premier."),
    ("14", "MYANMAR", "Wedding-house strike kills 21; 60 dead in 3 days."),
    ("15", "CYGNUS", "Cygnus XL lifts off on Falcon 9; arrives 1 Dec."),
    ("16", "BONDI", "Bondi hero al-Ahmed gets the Cross of Valour."),
    ("17", "LONDON", "Arsenal held 2-2 by Man City; VAR row."),
    ("18", "TWICKENHAM", "France beat South Africa 40-34."),
    ("19", "CRETE", "More than 1,000 migrants rescued off Crete."),
    ("20", "TIRANA", "Second day of anti-Rama clashes; 30 hurt."),
    ("21", "ROME", "Pope's Advent appeal for peace."),
    ("22", "ZAPORIZHZHIA", "Woman killed, girl of 14 saved in a strike."),
    ("23", "ODESA", "One dies in a tower-block fire."),
    ("24", "MOLDOVA", "Pro-Russian region elects an EU backer."),
    ("25", "ASTANA", "Snap council vote; turnout 36.55%."),
    ("26", "JERUSALEM", "Netanyahu–Eisenkot: no deal."),
    ("27", "GAZA", "Cabinet backs a pilot of stability force."),
    ("28", "GAZA", "MSF funerals for two watchmen killed; toll 17."),
    ("29", "JEDDAH", "Houthis claim strikes on Saudi Arabia."),
    ("30", "RIYADH", "Pakistan confirms troops for Saudi Arabia."),
    ("31", "RIYADH", "Saudi defences stop Houthi missiles."),
    ("32", "OPEC+", "Output talks: 2027 quotas wait until June."),
    ("33", "DHAKA", "Two die in a lockdown."),
    ("34", "CHESS", "Gukesh–Sindarov: Game 4 drawn; Sindarov leads 3-2."),
    ("35", "MANILA", "30 Filipinos found serving in the Russian army."),
    ("36", "ECUADOR", "Votes for 5,749 local posts."),
    ("37", "VENEZUELA", "13,000 play in a record marching band."),
    ("38", "EL SALVADOR", "Bukele offers troops to fight Haiti gangs."),
    ("39", "ARGENTINA", "Milei hails Spain's right."),
    ("40", "WASHINGTON", 'Trump calls Sánchez\'s loss "great news".'),
    ("41", "LOS ANGELES", "Beach Boys Mike Love dies at 85."),
    ("42", "CANADA", "With seven allies, urges a Palestinian vote."),
    ("43", "GOMA", "Rebranded M23 steps up attacks."),
    ("44", "USA", "Storms leave 5,280 flights late."),
    ("45", "TEHRAN", "Khamenei orders a spy agency overhaul."),
    ("46", "JUBA", "South Sudan extends voter sign-up."),
]

PINS = [  # (num, place, lon, lat) — v16's 12 pin locations + legend
    ("01", "Madrid", -3.7, 40.4), ("02", "Kyiv", 30.5, 50.4),
    ("03", "Hormuz", 56.3, 26.5), ("04", "Taipei", 121.6, 25.0),
    ("05", "Bologna", 11.3, 44.5), ("06", "Kunar", 70.9, 35.0),
    ("07", "Los Angeles", -118.2, 34.0), ("08", "Victoria", 145.0, -37.8),
    ("09", "W. Kordofan", 27.5, 12.5), ("10", "Inner Mongolia", 111.7, 40.8),
    ("11", "Ecuador", -78.5, -0.2), ("12", "Manila", 121.0, 14.6),
]
LEGEND = [
    "01 Madrid · 02 Kyiv · 03 Hormuz · 04 Taipei",
    "05 Bologna · 06 Kunar · 07 Los Angeles · 08 Victoria",
    "09 W. Kordofan · 10 Inner Mongolia · 11 Ecuador · 12 Manila",
]

NUMBERS = [
    ("184", "PP+VOX SEATS · 176 NEEDED"), ("3", "TANKERS HIT"),
    ("101", "DRONES DOWNED"), ("61.99%", "NUCLEAR YES"),
    ("2–1", "DAVIS CUP"), ("11", "MINERS KILLED"),
]
DATECHECK = [
    ("REPORTED SUNDAY, HAPPENED SATURDAY: ",
     "Taiwan vote · Kunar blast · LA quake · Myanmar wedding strike · Victoria election"),
    ("NOT 29 NOV: ",
     "Thursday's Hormuz blasts (26 Nov) · Thanksgiving parade (Thu 26 Nov)"),
    ("NOT YET: ", "OPEC+ meets Mon 30 Nov · Cygnus arrives Tue 1 Dec"),
]
FOOTER = [
    "OFFICIAL — from the body itself · CONFIRMED — two independent sources · "
    "REPORTED — one source or witness · CLAIM — asserted, not verified",
    "Sources: Reuters · AP · AFP · Al Jazeera · NASA · Focus Taiwan · Dawn · USGS · CGTN · "
    "Swissinfo · Pajhwok · ABC · MSF · FIDE. All times UTC. Every story is dated 29 November 2026 "
    "unless the DATE CHECK says otherwise.",
]

COL_X0 = [16, 347, 676]
COL_X1 = [329, 659, 992]
TEXT_X0 = [129, 463, 797]
TEXT_X1 = [339, 673, 1008]
ROW_TOP = [330, 442, 554]

# ---------------------------------------------------------------- scenes
def scene_tanker(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(16, 24, 46))
    # orange sun
    d.ellipse([x0 + 218, y0 + 12, x0 + 250, y0 + 44], fill=(235, 140, 60))
    # clouds
    for cx, cy, cw in ((x0 + 30, y0 + 14, 46), (x0 + 120, y0 + 8, 34)):
        d.ellipse([cx, cy, cx + cw, cy + 9], fill=(210, 214, 224))
        d.ellipse([cx + 8, cy - 4, cx + cw - 8, cy + 5], fill=(210, 214, 224))
    # birds
    for bx, by in ((x0 + 90, y0 + 30), (x0 + 108, y0 + 24), (x0 + 126, y0 + 32)):
        d.line([(bx, by), (bx + 4, by - 3), (bx + 8, by)], fill=(220, 224, 232), width=1)
    # tanker hull (dark silhouette) + light superstructure + funnel
    hx, hy = x0 + 30, y0 + 52
    d.polygon([(hx, hy), (hx + 210, hy), (hx + 224, hy - 6), (hx + 224, hy + 10),
               (hx + 6, hy + 10)], fill=(8, 12, 24))
    d.rectangle([hx + 14, hy - 16, hx + 52, hy], fill=(225, 228, 234))
    d.rectangle([hx + 20, hy - 24, hx + 40, hy - 16], fill=(200, 204, 212))
    d.rectangle([hx + 168, hy - 18, hx + 184, hy], fill=(178, 34, 34))
    for sx, sy, sw in ((hx + 172, hy - 30, 26), (hx + 176, hy - 38, 18)):
        d.ellipse([sx, sy, sx + sw, sy + 8], fill=(120, 124, 132))
    # waves
    for wy in (y0 + 68, y0 + 74):
        for wx in range(x0 + 8, x1 - 20, 26):
            d.arc([wx, wy - 3, wx + 22, wy + 3], 200, 340, fill=(90, 110, 150), width=1)

def scene_kyiv(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(16, 22, 48))
    d.ellipse([x1 - 52, y0 + 8, x1 - 22, y0 + 38], fill=(240, 235, 210))
    for sx, sy in ((x0 + 30, y0 + 14), (x0 + 90, y0 + 24), (x0 + 150, y0 + 10),
                   (x0 + 200, y0 + 28), (x0 + 250, y0 + 16), (x0 + 60, y0 + 40)):
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=(230, 230, 210))
    # skyline silhouette with lit windows
    base = y1
    bx = x0
    heights = [34, 52, 28, 44, 62, 38, 50, 30, 56, 40, 48, 32]
    widths = [26, 24, 30, 22, 28, 26, 24, 30, 24, 26, 28, 24]
    for hgt, wdt in zip(heights, widths):
        d.rectangle([bx, base - hgt, bx + wdt, base], fill=(8, 12, 26))
        for wy in range(base - hgt + 6, base - 4, 10):
            for wx in range(bx + 4, bx + wdt - 4, 9):
                if (wx * 7 + wy * 3) % 11 < 6:
                    d.rectangle([wx, wy, wx + 3, wy + 4], fill=(240, 200, 90))
        bx += wdt + 2
        if bx > x1 - 20:
            break

def scene_ballot(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(250, 250, 248))
    d.rectangle([x0 + 22, y0 + 26, x0 + 78, y0 + 66], fill=(255, 255, 255),
                outline=(180, 178, 168), width=2)
    d.rectangle([x0 + 36, y0 + 20, x0 + 64, y0 + 26], fill=(235, 235, 230),
                outline=(180, 178, 168), width=1)
    d.line([(x0 + 34, y0 + 42), (x0 + 46, y0 + 56), (x0 + 68, y0 + 30)],
           fill=GREEN, width=5)

def scene_tennis(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(168, 208, 158))
    d.rectangle([x0 + 8, y0 + 10, x1 - 8, y1 - 10], outline=(255, 255, 255), width=2)
    d.line([(x0 + 8, y0 + 40), (x1 - 8, y0 + 40)], fill=(255, 255, 255), width=2)
    d.rectangle([x0, y0 + 36, x1, y0 + 44], fill=(60, 70, 80))
    d.line([(x0, y0 + 36), (x1, y0 + 36)], fill=(255, 255, 255), width=1)
    d.ellipse([x0 + 62, y0 + 56, x0 + 78, y0 + 72], fill=(235, 225, 40))
    d.ellipse([x0 + 58, y0 + 72, x0 + 82, y0 + 77], fill=(120, 150, 110))

def scene_racecar(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(18, 32, 66))
    for sx in range(x0 + 6, x0 + 40, 12):
        d.line([(sx, y0 + 14), (sx + 8, y0 + 14)], fill=(90, 110, 150), width=2)
    # F1 profile: nose right, wing left
    d.polygon([(x0 + 14, y0 + 52), (x0 + 88, y0 + 46), (x0 + 92, y0 + 54),
               (x0 + 16, y0 + 60)], fill=(200, 40, 40))
    d.polygon([(x0 + 34, y0 + 40), (x0 + 52, y0 + 40), (x0 + 56, y0 + 48),
               (x0 + 36, y0 + 48)], fill=(220, 60, 60))
    d.rectangle([x0 + 10, y0 + 30, x0 + 16, y0 + 52], fill=(160, 30, 30))
    d.rectangle([x0 + 10, y0 + 26, x0 + 18, y0 + 32], fill=(200, 40, 40))
    for wx in (x0 + 26, x0 + 72):
        d.ellipse([wx, y0 + 54, wx + 18, y0 + 72], fill=(10, 10, 12))
        d.ellipse([wx + 5, y0 + 59, wx + 13, y0 + 67], fill=(150, 150, 150))

def scene_house(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(240, 235, 210))
    d.ellipse([x0 + 70, y0 + 8, x0 + 88, y0 + 26], fill=(235, 200, 60))
    d.polygon([(x0, y0 + 52), (x0 + 34, y0 + 22), (x0 + 62, y0 + 52)], fill=(150, 148, 138))
    d.polygon([(x0 + 48, y0 + 52), (x0 + 78, y0 + 28), (x1, y0 + 52)], fill=(120, 118, 110))
    d.polygon([(x0 + 30, y0 + 52), (x0 + 38, y0 + 42), (x0 + 62, y0 + 42),
               (x0 + 70, y0 + 52)], fill=(178, 34, 34))
    d.rectangle([x0 + 34, y0 + 52, x0 + 66, y0 + 72], fill=(255, 255, 255))
    d.rectangle([x0 + 46, y0 + 60, x0 + 54, y0 + 72], fill=(90, 70, 50))

def scene_seismo(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(40, 58, 100))
    for gx in range(x0 + 10, x1 - 8, 20):
        d.line([(gx, y0 + 8), (gx, y0 + 14)], fill=(120, 135, 170), width=1)
        d.line([(gx, y1 - 14), (gx, y1 - 8)], fill=(120, 135, 170), width=1)
    pts = [(x0 + 4, y0 + 40), (x0 + 18, y0 + 40), (x0 + 26, y0 + 22),
           (x0 + 34, y0 + 58), (x0 + 42, y0 + 30), (x0 + 50, y0 + 50),
           (x0 + 58, y0 + 18), (x0 + 66, y0 + 62), (x0 + 74, y0 + 34),
           (x0 + 82, y0 + 44), (x0 + 96, y0 + 40)]
    d.line(pts, fill=(220, 60, 60), width=2)

def scene_capsule(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(16, 24, 46))
    for sx, sy in ((x0 + 12, y0 + 10), (x0 + 84, y0 + 14), (x0 + 24, y0 + 60),
                   (x0 + 78, y0 + 62), (x0 + 50, y0 + 6)):
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=(230, 230, 210))
    d.pieslice([x0 + 22, y0 + 6, x0 + 78, y0 + 44], 180, 360, fill=(220, 90, 40))
    d.line([(x0 + 26, y0 + 26), (x0 + 40, y0 + 52)], fill=(220, 220, 210), width=1)
    d.line([(x0 + 74, y0 + 26), (x0 + 60, y0 + 52)], fill=(220, 220, 210), width=1)
    d.line([(x0 + 50, y0 + 24), (x0 + 50, y0 + 52)], fill=(220, 220, 210), width=1)
    d.polygon([(x0 + 40, y0 + 52), (x0 + 60, y0 + 52), (x0 + 56, y0 + 70),
               (x0 + 44, y0 + 70)], fill=(240, 240, 235))
    d.rectangle([x0 + 40, y0 + 56, x0 + 60, y0 + 61], fill=(178, 34, 34))

def scene_kohlu(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(230, 220, 200))
    d.polygon([(x0, y1), (x0 + 30, y0 + 24), (x0 + 58, y1)], fill=(120, 110, 95))
    d.polygon([(x0 + 40, y1), (x0 + 72, y0 + 18), (x1, y1)], fill=(95, 88, 76))
    d.polygon([(x0 + 62, y0 + 18), (x0 + 72, y0 + 28), (x0 + 82, y0 + 18)],
              fill=(245, 245, 240))
    d.line([(x0 + 84, y0 + 30), (x0 + 84, y0 + 62)], fill=(60, 55, 48), width=2)
    d.polygon([(x0 + 84, y0 + 30), (x0 + 98, y0 + 36), (x0 + 84, y0 + 42)],
              fill=(178, 34, 34))

def scene_drone(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(210, 222, 232))
    d.ellipse([x0 + 16, y0 + 12, x0 + 40, y0 + 20], fill=(235, 238, 242))
    d.ellipse([x0 + 60, y0 + 66, x0 + 84, y0 + 74], fill=(235, 238, 242))
    d.ellipse([x0 + 34, y0 + 34, x0 + 66, y0 + 48], fill=(40, 45, 60))
    for ax, ay in ((x0 + 30, y0 + 30), (x0 + 70, y0 + 30), (x0 + 30, y0 + 50), (x0 + 70, y0 + 50)):
        d.line([(x0 + 50, y0 + 41), (ax, ay)], fill=(40, 45, 60), width=3)
        d.ellipse([ax - 10, ay - 3, ax + 10, ay + 3], outline=(40, 45, 60), width=2)
    d.ellipse([x0 + 36, y0 + 68, x0 + 64, y0 + 74], fill=(170, 180, 190))

def scene_swiss(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(210, 222, 232))
    d.polygon([(x0, y1), (x0 + 32, y0 + 26), (x0 + 60, y1)], fill=(140, 148, 160))
    d.polygon([(x0 + 44, y1), (x0 + 74, y0 + 20), (x1, y1)], fill=(110, 118, 132))
    d.polygon([(x0 + 64, y0 + 20), (x0 + 74, y0 + 30), (x0 + 84, y0 + 20)],
              fill=(245, 245, 240))
    d.line([(x0 + 52, y0 + 24), (x0 + 52, y0 + 70)], fill=(60, 55, 48), width=2)
    d.rectangle([x0 + 52, y0 + 24, x0 + 76, y0 + 46], fill=(178, 34, 34))
    d.rectangle([x0 + 62, y0 + 28, x0 + 66, y0 + 42], fill=(255, 255, 255))
    d.rectangle([x0 + 56, y0 + 32, x0 + 72, y0 + 36], fill=(255, 255, 255))

SCENES = {"ballot": scene_ballot, "tennis": scene_tennis, "racecar": scene_racecar,
          "house": scene_house, "seismo": scene_seismo, "capsule": scene_capsule,
          "kohlu": scene_kohlu, "drone": scene_drone, "swiss": scene_swiss}

# ---------------------------------------------------------------- map
MAP_X0, MAP_X1, MAP_Y0, MAP_Y1 = 16, 330, 690, 920
LON0, LON1, LAT0, LAT1 = -180, 180, 78, -58

def proj(lon, lat):
    x = MAP_X0 + (lon - LON0) / (LON1 - LON0) * (MAP_X1 - MAP_X0)
    y = MAP_Y0 + (LAT0 - lat) / (LAT0 - LAT1) * (MAP_Y1 - MAP_Y0)
    return x, y

def chaikin(pts, iters=1):
    for _ in range(iters):
        out = [pts[0]]
        for i in range(len(pts) - 1):
            a, b = pts[i], pts[i + 1]
            out.append((a[0] * 0.75 + b[0] * 0.25, a[1] * 0.75 + b[1] * 0.25))
            out.append((a[0] * 0.25 + b[0] * 0.75, a[1] * 0.25 + b[1] * 0.75))
        out.append(pts[-1])
        pts = out
    return pts

def poly_ll(coords, smooth=2):
    pts = [proj(lon, lat) for lon, lat in coords]
    return chaikin(pts, smooth)

def point_in_poly(x, y, poly):
    inside, n = False, len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y):
            xi = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
            if x < xi:
                inside = not inside
    return inside

NA = [(-168, 66), (-162, 60), (-155, 58), (-148, 60), (-140, 60), (-135, 58), (-130, 54),
      (-126, 49), (-124, 42), (-120, 34), (-114, 29), (-108, 25), (-105, 20), (-97, 16),
      (-92, 15), (-87, 13), (-83, 9), (-79, 8), (-81, 12), (-85, 15), (-88, 16),
      (-91, 18), (-95, 19), (-97, 22), (-97, 26), (-93, 30), (-89, 30), (-84, 30),
      (-81, 26), (-80, 32), (-76, 35), (-74, 40), (-70, 42), (-68, 45), (-64, 44),
      (-60, 46), (-55, 47), (-60, 51), (-65, 52), (-62, 55), (-58, 52), (-62, 58),
      (-68, 58), (-75, 62), (-80, 63), (-85, 66), (-92, 66), (-100, 68), (-110, 68),
      (-120, 69), (-130, 70), (-140, 70), (-150, 70), (-160, 70), (-168, 66)]
GREENLAND = [(-55, 60), (-50, 60), (-45, 60), (-40, 63), (-32, 68), (-25, 70), (-20, 74),
             (-25, 78), (-35, 80), (-50, 80), (-58, 76), (-62, 70), (-58, 64), (-55, 60)]
SA = [(-79, 8), (-76, 5), (-79, 2), (-81, -3), (-81, -6), (-77, -12), (-72, -18),
      (-70, -23), (-70, -30), (-72, -37), (-73, -44), (-73, -50), (-68, -52), (-66, -55),
      (-65, -50), (-62, -42), (-58, -38), (-57, -30), (-52, -28), (-48, -22), (-41, -18),
      (-35, -9), (-35, -6), (-40, -3), (-44, -2), (-50, 0), (-53, 4), (-58, 6),
      (-62, 8), (-68, 10), (-72, 12), (-76, 10), (-79, 8)]
EURASIA = [(36, 36),
           (33, 34), (30, 36), (28, 37), (26, 36), (23, 36), (23, 38), (21, 40), (19, 41),
           (18, 40), (16, 41), (15, 43), (13, 44.5), (12, 44), (11, 43), (10, 43.5),
           (7, 44), (3, 42), (0, 38), (-2, 36), (-6, 36), (-9, 37),
           (-9, 43), (-5, 43), (-2, 44), (-1, 46), (-2, 48), (-4, 48), (-2, 49), (0, 51),
           (2, 51), (4, 52), (6, 53), (8, 54), (10, 55), (12, 55), (10, 57), (8, 57),
           (6, 58), (5, 59), (6, 61), (8, 63), (10, 65), (12, 67), (14, 68), (16, 69),
           (18, 70), (20, 70), (22, 70), (24, 71), (26, 71), (28, 71), (30, 70),
           (32, 70), (36, 70), (40, 69), (44, 68), (48, 68), (52, 68), (56, 68),
           (60, 68), (64, 68), (68, 69), (72, 71), (76, 72), (80, 72), (84, 72),
           (88, 72), (92, 73), (96, 74), (100, 75), (104, 75), (108, 75), (112, 74),
           (116, 73), (120, 72), (124, 71), (128, 70), (132, 69), (136, 68), (140, 67),
           (144, 66), (148, 66), (152, 66), (156, 66), (160, 66), (164, 66), (168, 66),
           (172, 66), (176, 66), (178, 66),
           (176, 64), (174, 62), (172, 60), (170, 59), (168, 58), (166, 58), (164, 59),
           (162, 60), (160, 60), (158, 58), (156, 56), (154, 54), (152, 52), (150, 50),
           (148, 48), (146, 46), (144, 44), (142, 42), (140, 40), (138, 38), (136, 36),
           (134, 34), (132, 32), (130, 31), (128, 30), (126, 29), (124, 28), (122, 27),
           (120, 26), (118, 25), (116, 24), (114, 23), (112, 22), (110, 21), (108, 20),
           (106, 19), (104, 18), (102, 17), (100, 16), (98, 15), (96, 14),
           (94, 16), (92, 20), (90, 22), (88, 21), (86, 19), (84, 18), (82, 17),
           (80, 15), (78, 12), (76, 9), (74, 12), (72, 18), (70, 21), (68, 23),
           (66, 25), (64, 25), (62, 25), (60, 25), (58, 25), (56, 26), (54, 27),
           (52, 28), (50, 29), (48, 30), (46, 31), (44, 32), (42, 34), (40, 35),
           (38, 36), (36, 36)]
ARABIA = [(36, 36), (38, 34), (40, 30), (42, 26), (43, 22), (43, 17), (44, 13), (47, 13),
          (50, 14), (53, 16), (56, 18), (59, 21), (58.5, 24), (58, 26.5), (56, 28),
          (54, 29), (52, 29), (50, 29), (48, 30), (46, 31), (44, 33), (42, 35),
          (40, 36), (38, 36), (36, 36)]
AFRICA = [(-6, 34), (-2, 35), (2, 36), (6, 36), (10, 36), (12, 34), (16, 32), (20, 32),
          (25, 31), (30, 31), (32, 31), (34, 29), (36, 25), (38, 21), (39, 18), (40, 15),
          (43, 12), (46, 11), (48, 11), (51, 11), (51, 10), (48, 6), (45, 2), (42, -2),
          (40, -5), (40, -10), (40, -15), (38, -18), (36, -22), (33, -26), (31, -29),
          (28, -32), (25, -34), (20, -35), (17, -32), (15, -27), (13, -22), (12, -18),
          (13, -12), (12, -6), (10, -2), (9, 4), (8, 6), (4, 6), (0, 5), (-4, 5),
          (-8, 4), (-12, 8), (-14, 11), (-17, 14), (-17, 17), (-16, 20), (-15, 25),
          (-13, 28), (-10, 31), (-8, 33), (-6, 34)]
AUSTRALIA = [(113, -22), (114, -28), (115, -33), (118, -35), (124, -33), (129, -32),
             (132, -32), (135, -35), (138, -35), (140, -38), (143, -39), (147, -39),
             (150, -37), (153, -32), (153, -27), (150, -22), (146, -19), (142, -15),
             (142, -11), (140, -10), (137, -12), (135, -12), (132, -11), (130, -13),
             (126, -14), (122, -17), (118, -20), (113, -22)]
ITALY = [(12, 44), (13, 42), (14, 41), (15, 40), (16, 39), (16, 38), (17, 37.6),
         (18, 38), (18, 40), (16, 41), (15, 42), (13, 44), (12, 44)]
GREECE = [(20, 40), (22, 40), (23, 38), (22, 36), (21, 37), (20, 39), (20, 40)]
SICILY = [(12, 38), (14, 37.5), (15, 37), (13, 38), (12, 38)]
SARDINIA = [(8, 41), (9, 40), (9, 39), (8, 40), (8, 41)]
CORSICA = [(9, 43), (9, 42), (8, 42), (9, 43)]
UK = [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51), (-5, 50)]
SUMATRA = [(95, 5), (98, 3), (100, 0), (103, -3), (105, -5), (104, -3), (101, 1), (98, 4), (95, 5)]
BORNEO = [(109, 1), (112, 4), (116, 6), (118, 2), (117, -2), (114, -3), (110, -2), (109, 1)]
JAVA = [(105, -6), (108, -7), (112, -7), (114, -8), (110, -8), (106, -7), (105, -6)]
NEWGUINEA = [(131, -1), (136, -2), (141, -3), (146, -6), (150, -8), (147, -9), (143, -8),
             (138, -7), (134, -4), (131, -1)]
LUZON = [(119.8, 25.5), (122, 25.5), (122.2, 23), (120.8, 22.2), (119.8, 23.5), (119.8, 25.5)]
PHIL = [(119.8, 18.5), (121.5, 18), (122, 16), (121.5, 14), (120.5, 13.5), (119.8, 16), (119.8, 18.5)]
TAIWAN = [(119.8, 25.5), (122, 25.5), (122.2, 23), (120.8, 22.2), (119.8, 23.5), (119.8, 25.5)]
JAPAN = [(130, 31), (132, 33), (135, 34), (137, 35), (139, 37), (141, 39), (142, 42),
         (144, 44), (142, 44), (140, 40), (138, 36), (136, 34), (133, 33), (130, 31)]
NZ = [(167, -45), (170, -42), (173, -40), (176, -38), (174, -36), (172, -40), (168, -44), (167, -45)]

LAND = [(NA, 2), (GREENLAND, 1), (SA, 2), (EURASIA, 1), (ARABIA, 1), (AFRICA, 2), (AUSTRALIA, 2),
        (ITALY, 1), (GREECE, 1), (SICILY, 1), (SARDINIA, 1), (CORSICA, 1), (UK, 1),
        (SUMATRA, 1), (BORNEO, 1), (JAVA, 1), (NEWGUINEA, 1), (LUZON, 1), (PHIL, 1),
        (TAIWAN, 1), (JAPAN, 1), (NZ, 1)]

def draw_map(d):
    polys = []
    for coords, sm in LAND:
        p = poly_ll(coords, sm)
        polys.append(p)
        d.polygon(p, fill=MAPLAND)
    # Black Sea + Caspian as sea (cream) blobs on Eurasia
    for clon, clat, rx, ry in ((35, 44, 5, 2), (50.5, 42, 2.5, 4)):
        cx, cy = proj(clon, clat)
        sx = rx / 360 * (MAP_X1 - MAP_X0)
        sy = ry / 136 * (MAP_Y1 - MAP_Y0)
        d.ellipse([cx - sx, cy - sy, cx + sx, cy + sy], fill=CREAM)
    return polys

# ---------------------------------------------------------------- page
def draw_masthead(d):
    f8 = ss(8, True)
    draw_tracked(d, (16, 14), MAST_EYE_L, f8, NAVY, tracking=2)
    rw = sum(d.textlength(c, font=f8) + 2 for c in MAST_EYE_R) - 2
    draw_tracked(d, (1008 - rw, 14), MAST_EYE_R, f8, NAVY, tracking=2)
    d.text((16, 44), MAST_TITLE, font=sf(46, True), fill=NAVY)
    d.rectangle([16, 104, 1008, 105], fill=RED)
    d.text((16, 110), TICKER, font=ss(9, True), fill=RED)

def draw_seatbar(d):
    f8 = ss(8, True)
    d.text((24, 126), "350 SEATS", font=f8, fill=NAVY)
    lab = "184 · MAJORITY"
    d.text((207 - d.textlength(lab, font=f8) / 2, 126), lab, font=f8, fill=NAVY)
    # bar x24-322 y136-151; PP 132, Vox 52, PSOE 116, Others 50 (0.854 px/seat)
    segs = [(24, 136, NAVY), (136, 180, GREEN), (180, 279, RED), (279, 323, GRAY)]
    for x0, x1, c in segs:
        d.rectangle([x0, 136, x1 - 1, 151], fill=c)
    d.line([(174, 133), (174, 154)], fill=(255, 255, 255), width=1)
    f7 = ss(7)
    t = "176"
    d.text((174 - d.textlength(t, font=f7) / 2, 153), t, font=f7, fill=NAVY)
    d.rectangle([118, 163, 208, 191], fill=NAVY)
    f20 = ss(20, True)
    d.text((163 - d.textlength("184", font=f20) / 2, 167), "184", font=f20, fill=(255, 255, 255))

def draw_hero(d, i, h):
    x0, x1 = COL_X0[i], COL_X1[i]
    if i == 1:
        scene_tanker(d, x0, 124, x1, 205)
    elif i == 2:
        scene_kyiv(d, x0, 124, x1, 205)
    eyebrow(d, x0, 212, h["num"], h["rest"])
    d.text((x0, 222), h["title"], font=sf(h["tsz"], True), fill=NAVY)
    f10 = sf(10)
    for j, line in enumerate(wrap(d, h["body"], f10, 313)):
        d.text((x0, 256 + j * 11), line, font=f10, fill=INK)
    f10i = sf(10, italic=True)
    for j, line in enumerate(wrap(d, h["why"], f10i, 313)):
        d.text((x0, 289 + j * 11), line, font=f10i, fill=INK)
    d.text((x0, 312), h["src"], font=ss(9), fill=MUTED)
    chip(d, x1, 311, h["chip"], h["chipc"])

def draw_card(d, c):
    col, row, num, rest, title, body, src, chp, chpc, scene, cap = c
    x0, y0 = COL_X0[col], ROW_TOP[row]
    SCENES[scene](d, x0, y0, x0 + 100, y0 + 80)
    if cap:
        d.text((x0 + 50 - d.textlength(cap, font=ss(8)) / 2, y0 + 82), cap,
               font=ss(8), fill=MUTED)
    tx = TEXT_X0[col]
    eyebrow(d, tx, y0 + 10, num, rest)
    d.text((tx, y0 + 24), title, font=sf(13.5, True), fill=NAVY)
    # card 09's body is the longest; v16 fits it in 3 lines, which needs 10px
    fsz = 10 if num == "09" else 11
    f11 = sf(fsz)
    for j, line in enumerate(wrap(d, body, f11, 210)):
        d.text((tx, y0 + 44 + j * 13), line, font=f11, fill=INK)
    d.text((tx, y0 + 88), src, font=ss(9), fill=MUTED)
    chip(d, COL_X1[col], y0 + 87, chp, chpc)

def draw_midband(d):
    d.text((16, 668), "WHERE IT HAPPENED", font=ss(9, True), fill=NAVY)
    d.text((347, 668), "ALSO ON SUNDAY", font=ss(9, True), fill=NAVY)
    f9 = ss(9)
    d.text((1008 - d.textlength("13–46", font=f9), 668), "13–46", font=f9, fill=MUTED)
    polys = draw_map(d)
    # pins
    f7b = ss(7, True)
    pts = []
    for num, place, lon, lat in PINS:
        px, py = proj(lon, lat)
        pts.append((num, px, py))
        d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=RED, outline=(255, 255, 255), width=1)
        tw = d.textlength(num, font=f7b)
        d.text((px - tw / 2, py - 13), num, font=f7b, fill=NAVY)
    # legend over the map bottom
    for j, line in enumerate(LEGEND):
        d.text((16, 890 + j * 9), line, font=ss(8), fill=NAVY)
    # ALSO list
    fb, fr = ss(8, True), sf(8)
    for i, (num, place, text) in enumerate(ALSO):
        col = 0 if i < 17 else 1
        row = i if i < 17 else i - 17
        x = 347 if col == 0 else 676
        y = 690 + row * 12.5
        head = f"{num} {place} "
        d.text((x, y), head, font=fb, fill=NAVY)
        d.text((x + d.textlength(head, font=fb), y), text, font=fr, fill=INK)
    return polys, pts

def draw_bottom(d):
    d.line([(16, 926), (1008, 926)], fill=(180, 178, 168), width=1)
    d.line([(16, 958), (1008, 958)], fill=(180, 178, 168), width=1)
    cw = 992 / 6
    for i, (num, lab) in enumerate(NUMBERS):
        cx = 16 + cw * i + cw / 2
        f16 = sf(16, True)
        d.text((cx - d.textlength(num, font=f16) / 2, 933), num, font=f16, fill=NAVY)
        f7 = ss(7)
        d.text((cx - d.textlength(lab, font=f7) / 2, 951), lab, font=f7, fill=MUTED)
        if i:
            d.line([(16 + cw * i, 930), (16 + cw * i, 954)], fill=(200, 198, 188), width=1)
    d.line([(16, 964), (1008, 964)], fill=(180, 178, 168), width=1)
    f9b, f9 = ss(9, True), sf(9)
    for j, (lab, txt) in enumerate(DATECHECK):
        y = 970 + j * 10
        d.text((16, y), lab, font=f9b, fill=NAVY)
        d.text((16 + d.textlength(lab, font=f9b), y), txt, font=f9, fill=INK)
    d.line([(16, 1000), (1008, 1000)], fill=(180, 178, 168), width=1)
    d.text((16, 1006), FOOTER[0], font=ss(8), fill=MUTED)
    d.text((16, 1016), FOOTER[1], font=ss(8), fill=MUTED)

def build():
    im = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(im)
    draw_masthead(d)
    draw_seatbar(d)
    for i, h in enumerate(HEROES):
        draw_hero(d, i, h)
    for c in CARDS:
        draw_card(d, c)
    polys, pts = draw_midband(d)
    draw_bottom(d)
    return im, polys, pts

def selfcheck(im, polys, pts):
    warns = []
    # pins on land + min spacing
    onland = 0
    for num, px, py in pts:
        if any(point_in_poly(px, py, p) for p in polys):
            onland += 1
        else:
            warns.append(f"pin {num} OFF LAND at ({px:.0f},{py:.0f})")
    mind = 999
    for i in range(len(pts)):
        for j in range(i + 1, len(pts)):
            dd = math.dist((pts[i][1], pts[i][2]), (pts[j][1], pts[j][2]))
            mind = min(mind, dd)
    if mind < 12:
        warns.append(f"min pin spacing {mind:.1f} < 12")
    # text overflow: every ALSO line must fit its column
    d = ImageDraw.Draw(im)
    fb, fr = ss(8, True), sf(8)
    for i, (num, place, text) in enumerate(ALSO):
        w = d.textlength(f"{num} {place} ", font=fb) + d.textlength(text, font=fr)
        lim = 312 if i < 17 else 332
        if w > lim:
            warns.append(f"ALSO {num} overflows by {w - lim:.0f}px")
    # hero titles fit
    for h in HEROES:
        w = d.textlength(h["title"], font=sf(h["tsz"], True))
        if w > 317:
            warns.append(f"hero {h['num']} title {w:.0f}px > 317")
    # card bodies: count lines (must be <= 3) and check no line exceeds 210
    for c in CARDS:
        f11 = sf(10 if c[2] == "09" else 11)
        lines = wrap(d, c[5], f11, 210)
        if len(lines) > 3:
            warns.append(f"card {c[2]} body {len(lines)} lines")
        for ln in lines:
            if d.textlength(ln, font=f11) > 212:
                warns.append(f"card {c[2]} line too wide: {ln[:30]}")
    # footer / datecheck fit
    if d.textlength(FOOTER[1], font=ss(8)) > 992:
        warns.append("footer L2 overflows")
    print(f"PINS_ON_LAND {onland}/12  MIN_SPACING {mind:.1f}")
    print("WARN " + str(len(warns)))
    for w in warns:
        print("WARN: " + w)
    return warns

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    im, polys, pts = build()
    im.save(out)
    print("MD5 " + hashlib.md5(open(out, "rb").read()).hexdigest())
    selfcheck(im, polys, pts)
