#!/usr/bin/env python3
# news-image-20261129 v6 — fresh hand-written generator (this session only).
# Layout follows the v1 winning front page (rank #42, 12-0): newspaper masthead
# with the DATE as the big element, text-rich heroes (headline + 3-line body +
# "Why it matters" + source row + status chip), tall small cards with 3-line
# bodies + sources + status chips, dark navy numbers bar, 12 region pills,
# full timeline, light map, ALSO in 3 columns, DATE CHECK box, full legend.
# 52 verified stories kept (v4 corrections included). No old code read.
import hashlib, os, sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
M = 14  # outer margin
FD = "/usr/share/fonts/truetype/liberation"
def F(name, size):
    return ImageFont.truetype(os.path.join(FD, name), size)
SERIF, SERIF_B, SERIF_I, SERIF_BI = ("LiberationSerif-Regular.ttf",
    "LiberationSerif-Bold.ttf", "LiberationSerif-Italic.ttf",
    "LiberationSerif-BoldItalic.ttf")

PAPER   = (247, 243, 232)
CARD_BG = (252, 250, 243)
INK     = (26, 26, 26)
NAVY    = (31, 47, 77)
NAVY_DK = (22, 34, 58)
RED     = (176, 42, 32)
RED_DK  = (150, 30, 25)
GOLD    = (138, 109, 27)
GREEN   = (46, 107, 52)
GREYBL  = (90, 107, 125)
GREY    = (110, 110, 108)
RULE_LT = (190, 184, 170)
MAP_SEA = (222, 231, 237)
MAP_LAND= (168, 181, 160)
MAP_LAND2=(150, 165, 145)
SKY_PALE= (245, 232, 200)
SEA_BL  = (52, 96, 138)

STATUS_COLOR = {"CONFIRMED": NAVY, "REPORTED": GOLD, "CLAIM": RED, "OFFICIAL": GREEN}

def wrap(draw, text, font, width):
    words, lines, cur = text.split(), [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if draw.textlength(t, font=font) <= width:
            cur = t
        else:
            if cur: lines.append(cur)
            cur = wd
    if cur: lines.append(cur)
    return lines

def tracked(draw, x, y, text, font, fill, tracking=3):
    cx = x
    for ch in text:
        draw.text((cx, y), ch, font=font, fill=fill)
        cx += draw.textlength(ch, font=font) + tracking
    return cx

def chip(draw, x, y, label, color, font_size=9):
    f = F(SERIF_B, font_size)
    w = int(draw.textlength(label, font=f)) + 10
    h = font_size + 5
    draw.rectangle([x, y, x + w, y + h], outline=color, width=1)
    draw.text((x + 5, y + 2), label, font=f, fill=color)
    return w

# ---------------------------------------------------------------- data
HEROES = [
 dict(num="01", region="W EUROPE", city="MADRID",
      headline="Spain's right wins a majority",
      body="PP 132, PSOE 116, Vox 52. PP plus Vox take 184 of 350 seats, past the 176 majority. Sánchez concedes after eight years; turnout 79.5%, the highest in four decades.",
      why="First right-wing majority since 2011. A new parliament sits on 23 December.",
      sources="REUTERS · ALJAZEERA", status="CONFIRMED", scene="parliament"),
 dict(num="02", region="MIDDLE EAST", city="HORMUZ",
      headline="Mines hit 3 tankers in Hormuz",
      body="The IRGC Navy says mines struck a supertanker north of Khasab and a second vessel east of the strait; a third exploded off Ghanam Island and was abandoned. No ship named.",
      why="CENTCOM says it destroyed an IRGC minelayer before any mines were laid; the main lanes stay mine-free.",
      sources="REUTERS · ALJAZEERA · AP", status="CLAIM", scene="tanker"),
 dict(num="03", region="E EUROPE", city="KYIV",
      headline="Zelensky offers a ceasefire",
      body="Ready to stop \u201cwhere we are\u201d along the current front line \u2014 \u201ca very big compromise\u201d. Russia launched 140 drones overnight; Ukraine says 101 were downed.",
      why="The first time Kyiv has publicly offered to freeze the line. Moscow has not answered.",
      sources="ALJAZEERA · UKRAINSKA PRAVDA", status="REPORTED", scene="kyiv"),
]

CARDS = [
 dict(num="04", region="E ASIA", city="TAIPEI", tag="VOTE SAT",
      headline="Taiwan count ends: KMT 11, DPP 10",
      body="Final count: KMT 11, DPP 10, independent 1 of 22. Chiang Wan-an re-elected in Taipei, 53.7%; Taichung flips to DPP. Referendum passes 61.99%.",
      sources="FOCUS TAIWAN", status="CONFIRMED", scene="taipei"),
 dict(num="05", region="W EUROPE", city="BOLOGNA", tag="",
      headline="Italy win the Davis Cup again",
      body="Italy beat Spain 2\u20131 in Bologna. Musetti and Vavassori took the deciding doubles 6\u20132, 7\u20135 \u2014 a fourth straight title, the first since the USA in 1968\u201372.",
      sources="AP", status="CONFIRMED", scene="bologna"),
 dict(num="06", region="MIDDLE EAST", city="LUSAIL", tag="",
      headline="Antonelli wins in Qatar",
      body="Antonelli takes his 10th win of the season and the world title. Russell second, +31.476s, after debris cost him 10 seconds at his stop; Piastri third.",
      sources="MOTORSPORT", status="CONFIRMED", scene="lusail"),
 dict(num="07", region="S ASIA", city="KUNAR", tag="SAT 28 NOV",
      headline="Blast kills 10 pupils in Kunar",
      body="A mining explosives depot blew up beside a school in Asadabad: 10 pupils dead, 110 hurt, mostly children. Negligence blamed.",
      sources="PAJHWOK", status="REPORTED", scene="kunar"),
 dict(num="08", region="N AMERICA", city="LOS ANGELES", tag="SAT 28 NOV",
      headline="M5.0 quake shakes Los Angeles",
      body="Saturday 09:30 PT, 3.7 miles off Manhattan Beach; 100+ aftershocks, largest M4.5. Biggest since 2014; flames at the Chevron refinery, glass at LAX.",
      sources="USGS", status="CONFIRMED", scene="la"),
 dict(num="09", region="SPACE", city="INNER MONGOLIA", tag="",
      headline="Shenzhou-23 comes home",
      body="Undocked 15:42 UTC, landed 21:21 UTC. Crew of 3: Zhang Zhiyuan, Lai Ka-ying, Hong Kong's first astronaut, and Muhammad Zeeshan Ali.",
      sources="CGTN", status="OFFICIAL", scene="shenzhou"),
 dict(num="10", region="AFRICA", city="EASTERN DRC", tag="",
      headline="Ebola toll passes 6,000",
      body="6,025 dead of 12,254 cases \u2014 a 49.2% fatality rate. The outbreak in the east keeps growing; clinics are overwhelmed.",
      sources="MSF", status="REPORTED", scene="ebola"),
 dict(num="11", region="SE ASIA", city="MOE BYE", tag="",
      headline="Wedding venue bombed",
      body="A strike on a wedding house in Moe Bye kills 21, five of them children; more than 40 are hurt. It caps three days of strikes that have killed 60.",
      sources="AFP", status="REPORTED", scene="moebye"),
 dict(num="12", region="W EUROPE", city="BERN", tag="",
      headline="Swiss back looser arms exports",
      body="Arms-export easing passes 54.3%, letting sales to 36 partner states even in wartime. Fireworks ban passes 59.8%; VAT hike for a 13th pension fails 55.2%.",
      sources="SWISSINFO", status="CONFIRMED", scene="bern"),
]

NUMBERS = [("184", "PP+VOX SEATS · 176 NEEDED"), ("140", "DRONES LAUNCHED"),
           ("101", "DOWNED"), ("6,025", "EBOLA DEATHS"),
           ("79.5%", "SPAIN TURNOUT"), ("7,434,677", "TAIWAN YES VOTES")]

REGIONS = [("W EUROPE", 6), ("E EUROPE", 6), ("MIDDLE EAST", 10), ("S ASIA", 3),
           ("E ASIA", 2), ("SE ASIA", 6), ("CENTRAL ASIA", 2), ("AFRICA", 4),
           ("N. AMERICA", 7), ("S. AMERICA", 3), ("OCEANIA", 2), ("MARKETS", 1)]

TIMELINE = [("OVERNIGHT", "Russia launches 140 drones; 101 downed"),
            ("MORNING", "IRGC: mines hit tankers in Hormuz"),
            ("15:42", "Shenzhou-23 undocks from Tiangong"),
            ("15:47", "Falcon 9 lifts Cygnus XL to the ISS"),
            ("EVENING", "Sánchez concedes in Madrid"),
            ("21:21", "Shenzhou-23 lands in Inner Mongolia")]

# ALSO items: terse, v1-style, one line each where possible (9px, ~220px cols).
ALSO = [
 (13, "VICTORIA", "Coalition wins; Wilson to be premier."),
 (14, "KOHLU", "Gunmen kill 11 miners; drivers freed."),
 (15, "CYGNUS", "Lifts off Falcon 9; arrives Tue 1 Dec."),
 (16, "BONDI", "Hero al-Ahmed gets the Cross of Valour."),
 (17, "LONDON", "Arsenal held 2–2 by Man City; VAR row."),
 (18, "TWICKENHAM", "France beat South Africa 40–34."),
 (19, "CRETE", "1,000+ migrants rescued off Crete."),
 (20, "TIRANA", "Anti-Rama clashes; 30 hurt."),
 (21, "ROME", "Pope: \u201cconcrete steps toward peace\u201d."),
 (22, "ZAPORIZHZHIA", "Woman killed, girl of 14 saved."),
 (23, "ODESA", "Elderly woman dies; floors 4–5 burn."),
 (24, "MOLDOVA", "EU backer wins, 58.7%."),
 (25, "ASTANA", "Snap council vote; turnout 58.55%."),
 (26, "JERUSALEM", "Netanyahu\u2013Eisenkot: no deal."),
 (27, "GAZA", "Cabinet backs a stability-force pilot."),
 (28, "GAZA", "MSF clinic strike kills two watchmen."),
 (29, "KORDOFAN", "Drones kill 14; 8 in a market vehicle."),
 (30, "JEDDAH", "Houthis claim port, 2 gas plants hit."),
 (31, "RIYADH", "Pakistan confirms troops for Saudi."),
 (32, "RIYADH", "Coalition downs 3 missiles, a drone."),
 (33, "OPEC+", "Output talks; 2027 quotas wait till June."),
 (34, "DHAKA", "Two die as Awami lockdown begins."),
 (35, "CHESS", "Game 4 drawn; 2–2."),
 (36, "MANILA", "30 Filipinos lured into Russian army."),
 (37, "ECUADOR", "5,749 local offices on the ballot."),
 (38, "VENEZUELA", "Record band: 13,919, beats Japan."),
 (39, "EL SALVADOR", "2 troops killed in Haiti; no gains."),
 (40, "ARGENTINA", "Milei hails Spain's right."),
 (41, "WASHINGTON", "Trump calls S\u00e1nchez's loss \u201cgreat\u201d."),
 (42, "LOS ANGELES", "Beach Boys' Mike Love dies at 85."),
 (43, "CANADA", "8 nations demand a Palestine vote."),
 (44, "GOMA", "FRN, ex-M23, led by Kabila, pushes on."),
 (45, "USA", "50,000+ flights a day, busiest in 16 yrs."),
 (46, "TEHRAN", "Non-clerics may run the spy ministry."),
 (47, "JUBA", "1.3M signed up; extended to Dec 5."),
 (48, "VIETNAM", "Floods submerge 5,536 homes."),
 (49, "MANILA", "PAL jet tires burst; runway shut."),
 (50, "TOBELO", "M5.4 quake 170 km off Tobelo."),
 (51, "NARATHIWAT", "Ranger base shot up; 4 hurt."),
 (52, "BITCOIN", "Near $60,000, +1.1%; 8th week down."),
]

DATECHECK = [
 ("REPORTED SUNDAY, HAPPENED SATURDAY:",
  "Taiwan vote · Kunar blast · LA quake · Myanmar wedding strike · Victoria election"),
 ("LEFT OUT SUN 30 NOV AND LATER:",
  "Spain coalition talks · ISF enters Gaza · Cygnus XL arrives Tue 1 Dec"),
 ("NOT YET:",
  "Taiwan CEC formal result 4 Dec · Spain parliament convenes 23 Dec · S. Sudan polls 11 Feb 2027"),
]

LEGEND = "OFFICIAL — from the body itself  ·  CONFIRMED — two independent sources  ·  REPORTED — one source or witness  ·  CLAIM — asserted, not verified"
SOURCES = "Sources: Reuters · AP · AFP · Al Jazeera · NASA · Focus Taiwan · Dawn · USGS · CGTN · Swissinfo · Pajhwok · ABC · MSF · FIDE.  All times UTC.  Every story is dated 29 November 2026 unless the DATE CHECK says otherwise."

# ---------------------------------------------------------------- scenes
# All scenes are flat, quiet vector drawings in the v1 manner: few elements,
# no data chips inside scenes (numbers live in the text / numbers bar).

def _star(d, cx, cy, r, fill):
    d.polygon([(cx, cy - r), (cx + r * 0.28, cy - r * 0.28), (cx + r, cy),
               (cx + r * 0.28, cy + r * 0.28), (cx, cy + r),
               (cx - r * 0.28, cy + r * 0.28), (cx - r, cy),
               (cx - r * 0.28, cy - r * 0.28)], fill=fill)

def scene_parliament(d, x, y, w, h):
    # loose arc of party-colour dots, navy "184" chip below (v1 hero 1)
    cx, cy, rx, ry = x + w // 2, y + h - 26, w // 2 - 14, h - 44
    cols = [(38, 84, 160), (176, 42, 32), (46, 107, 52)]
    import math
    pts = []
    for i in range(23):
        a = math.pi * (0.08 + 0.84 * i / 22)
        px = cx + rx * math.cos(a)
        py = cy - ry * math.sin(a) * 0.62
        pts.append((px, py))
    for i, (px, py) in enumerate(pts):
        d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=cols[i % 3])
    d.rectangle([cx - 26, y + h - 20, cx + 26, y + h - 2], fill=NAVY)
    d.text((cx - 12, y + h - 19), "184", font=F(SERIF_B, 11), fill=(255, 255, 255))

def scene_tanker(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + int(h * 0.42)], fill=(244, 214, 160))
    d.rectangle([x, y + int(h * 0.42), x + w, y + h], fill=SEA_BL)
    for i in range(6):
        xx = x + 12 + i * (w // 6)
        d.line([xx, y + int(h * 0.62), xx + 18, y + int(h * 0.62)], fill=(255, 255, 255), width=2)
    # hull + funnels
    d.polygon([(x + 14, y + h - 22), (x + w - 14, y + h - 22),
               (x + w - 26, y + int(h * 0.52)), (x + 26, y + int(h * 0.52))], fill=(20, 20, 20))
    d.rectangle([x + int(w * 0.30), y + int(h * 0.34), x + int(w * 0.40), y + int(h * 0.54)], fill=(20, 20, 20))
    d.rectangle([x + int(w * 0.58), y + int(h * 0.34), x + int(w * 0.68), y + int(h * 0.54)], fill=(20, 20, 20))
    # small fire burst above mid funnel
    fx, fy = x + int(w * 0.47), y + int(h * 0.30)
    d.ellipse([fx - 9, fy - 9, fx + 9, fy + 9], fill=(230, 120, 30))
    d.ellipse([fx - 5, fy - 13, fx + 5, fy - 3], fill=(245, 190, 60))
    _star(d, x + int(w * 0.82), y + 14, 6, (20, 20, 20))
    _star(d, x + int(w * 0.90), y + 26, 5, (20, 20, 20))

def scene_kyiv(d, x, y, w, h):
    for i in range(h):
        t = i / max(h - 1, 1)
        d.line([x, y + i, x + w, y + i],
               fill=(int(245 - 40 * t), int(214 - 60 * t), int(140 - 40 * t)))
    base = y + h
    for bx, bw, bh in [(0.02, 0.13, 0.52), (0.17, 0.10, 0.66), (0.30, 0.14, 0.44),
                        (0.47, 0.11, 0.72), (0.61, 0.13, 0.50), (0.77, 0.12, 0.62)]:
        d.rectangle([x + int(w * bx), base - int(h * bh), x + int(w * (bx + bw)), base],
                    fill=NAVY_DK)
    d.polygon([(x + int(w * 0.88), base), (x + int(w * 0.93), base - int(h * 0.55)),
               (x + int(w * 0.98), base)], fill=NAVY_DK)
    d.rectangle([x, base - 3, x + w, base], fill=(20, 20, 20))

def scene_taipei(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 226, 234))
    bx, by, bw, bh = x + 18, y + 18, 46, 52
    d.rectangle([bx, by, bx + bw, by + bh], fill=(255, 255, 255), outline=NAVY, width=2)
    d.line([bx + 8, by + 20, bx + 20, by + 34], fill=(46, 140, 60), width=4)
    d.line([bx + 20, by + 34, bx + 40, by + 8], fill=(46, 140, 60), width=4)
    f = F(SERIF_B, 9)
    t = "KMT 11 · DPP 10"
    d.text((x + (w - d.textlength(t, font=f)) // 2, y + h - 14), t, font=f, fill=NAVY)

def scene_bologna(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(52, 130, 80))
    d.rectangle([x + 6, y + 6, x + w - 6, y + h - 6], outline=(255, 255, 255), width=2)
    d.line([x + w // 2, y + 6, x + w // 2, y + h - 6], fill=(255, 255, 255), width=2)
    d.line([x + 6, y + h // 2, x + w - 6, y + h // 2], fill=(255, 255, 255), width=2)
    d.ellipse([x + w - 26, y + 12, x + w - 14, y + 24], fill=(240, 220, 60))
    # small trophy
    tx, ty = x + 12, y + h - 30
    d.polygon([(tx, ty), (tx + 16, ty), (tx + 13, ty + 12), (tx + 3, ty + 12)], fill=(220, 180, 60))
    d.rectangle([tx + 5, ty + 12, tx + 11, ty + 18], fill=(220, 180, 60))

def scene_lusail(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(24, 30, 44))
    d.polygon([(x, y + h - 18), (x + w, y + 18), (x + w, y + 34), (x, y + h - 2)],
              fill=(90, 90, 96))
    d.line([x + 8, y + h - 26, x + w - 8, y + 26], fill=(255, 255, 255), width=1)
    cx, cy = x + w // 2, y + h // 2 + 6
    d.rectangle([cx - 16, cy - 6, cx + 16, cy + 2], fill=(200, 40, 30))
    d.ellipse([cx - 12, cy + 2, cx - 6, cy + 8], fill=(15, 15, 15))
    d.ellipse([cx + 6, cy + 2, cx + 12, cy + 8], fill=(15, 15, 15))
    fx, fy = x + w - 24, y + 10
    for i in range(3):
        for j in range(3):
            if (i + j) % 2 == 0:
                d.rectangle([fx + i * 6, fy + j * 6, fx + i * 6 + 6, fy + j * 6 + 6], fill=(255, 255, 255))
            else:
                d.rectangle([fx + i * 6, fy + j * 6, fx + i * 6 + 6, fy + j * 6 + 6], fill=(15, 15, 15))

def scene_kunar(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(240, 228, 200))
    d.ellipse([x + w - 22, y + 8, x + w - 8, y + 22], fill=(240, 200, 80))
    d.polygon([(x + 4, y + h), (x + w * 0.45, y + 18), (x + w - 4, y + h)], fill=(122, 96, 66))
    hx, hy = x + 14, y + h - 38
    d.rectangle([hx, hy, hx + 34, hy + 24], fill=(214, 196, 160))
    d.polygon([(hx - 4, hy), (hx + 17, hy - 12), (hx + 38, hy)], fill=(176, 60, 40))
    d.rectangle([hx + 6, hy + 8, hx + 14, hy + 16], fill=NAVY)
    d.rectangle([hx + 20, hy + 8, hx + 28, hy + 16], fill=NAVY)

def scene_la(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 226, 234))
    import random
    rnd = random.Random(29)
    n = 7
    bw = w // n
    for i in range(n):
        bh = rnd.randint(18, h - 26)
        d.rectangle([x + i * bw + 2, y + h - bh, x + (i + 1) * bw - 2, y + h], fill=(70, 72, 78))
    pts = []
    for i in range(13):
        px = x + 4 + i * (w - 8) // 12
        py = y + h // 2 + (rnd.choice([-1, 1]) * rnd.randint(4, 22))
        pts.append((px, py))
    d.line(pts, fill=(200, 40, 30), width=2, joint="curve")
    d.line([x, y + h - 14, x + w, y + h - 14], fill=(120, 110, 90), width=2)

def scene_shenzhou(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(18, 28, 52))
    import random
    rnd = random.Random(23)
    for _ in range(14):
        sx, sy = x + rnd.randint(3, w - 3), y + rnd.randint(3, h // 2)
        d.ellipse([sx - 1, sy - 1, sx + 1, sy + 1], fill=(255, 255, 255))
    cx = x + w // 2
    d.pieslice([cx - 26, y + 10, cx + 26, y + 52], 180, 360, fill=(230, 110, 40))
    for dx in (-18, -9, 0, 9, 18):
        d.line([cx + dx, y + 30, cx + dx // 3, y + 56], fill=(255, 255, 255), width=1)
    d.rounded_rectangle([cx - 12, y + 56, cx + 12, y + 78], radius=4, fill=(200, 200, 200))
    d.rectangle([cx - 12, y + 64, cx + 12, y + 70], fill=(200, 40, 30))
    d.rectangle([x, y + h - 10, x + w, y + h], fill=(120, 100, 70))

def scene_ebola(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 230, 210))
    d.polygon([(x + 8, y + h - 14), (x + w // 2 - 6, y + 22), (x + w - 16, y + h - 14)],
              fill=(255, 255, 255), outline=(150, 140, 120))
    d.polygon([(x + w // 2 - 6, y + 22), (x + w // 2 + 22, y + 22),
               (x + w // 2 + 22, y + 40), (x + w // 2 - 6, y + 40)], fill=(200, 40, 30))
    d.rectangle([x + w // 2 + 2, y + 27, x + w // 2 + 14, y + 35], fill=(255, 255, 255))
    d.rectangle([x + w // 2 + 6, y + 23, x + w // 2 + 10, y + 39], fill=(255, 255, 255))
    # PPE figure
    fx = x + w - 22
    d.ellipse([fx - 5, y + h - 42, fx + 5, y + h - 32], fill=(255, 255, 255))
    d.rectangle([fx - 6, y + h - 32, fx + 6, y + h - 12], fill=(255, 255, 255))

def scene_moebye(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(240, 228, 200))
    d.polygon([(x + 8, y + 8), (x + 20, y + 2), (x + 32, y + 8)], fill=(30, 30, 34))
    d.rectangle([x + 8, y + h - 34, x + 34, y + h - 14], fill=(150, 110, 70))
    d.polygon([(x + 4, y + h - 34), (x + 21, y + h - 48), (x + 38, y + h - 34)], fill=(120, 84, 52))
    d.rectangle([x + 44, y + h - 30, x + 68, y + h - 14], fill=(168, 128, 84))
    d.polygon([(x + 40, y + h - 30), (x + 56, y + h - 42), (x + 72, y + h - 30)], fill=(130, 94, 58))
    for i, r in enumerate((9, 7, 5)):
        d.ellipse([x + 52 - r, y + 18 + i * 12, x + 52 + r, y + 18 + i * 12 + 12],
                  fill=(150, 150, 150))

def scene_bern(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 226, 234))
    d.ellipse([x + w - 22, y + 8, x + w - 8, y + 22], fill=(240, 200, 80))
    d.polygon([(x, y + h), (x + w * 0.32, y + 34), (x + w * 0.62, y + h)], fill=(150, 158, 168))
    d.polygon([(x + w * 0.42, y + h), (x + w * 0.70, y + 44), (x + w, y + h)], fill=(130, 140, 150))
    d.rectangle([x + 8, y + 10, x + 34, y + 36], fill=(200, 40, 30))
    d.rectangle([x + 18, y + 14, x + 24, y + 32], fill=(255, 255, 255))
    d.rectangle([x + 12, y + 20, x + 30, y + 26], fill=(255, 255, 255))

SCENES = {"parliament": scene_parliament, "tanker": scene_tanker, "kyiv": scene_kyiv,
          "taipei": scene_taipei, "bologna": scene_bologna, "lusail": scene_lusail,
          "kunar": scene_kunar, "la": scene_la, "shenzhou": scene_shenzhou,
          "ebola": scene_ebola, "moebye": scene_moebye, "bern": scene_bern}

# map pins: (num, x, y) in map-box coords (schematic, spread for readability)
PINS = [("01", 116, 36), ("02", 206, 48), ("03", 172, 16), ("04", 265, 50),
        ("05", 148, 38), ("06", 196, 60), ("07", 228, 34), ("08", 28, 42),
        ("09", 250, 28), ("10", 148, 92), ("11", 240, 55), ("12", 126, 16)]
CONTINENTS = [
 [(8, 18), (52, 8), (96, 16), (88, 44), (60, 62), (30, 58), (12, 40)],
 [(52, 84), (86, 78), (96, 104), (80, 138), (62, 128), (50, 100)],
 [(118, 58), (150, 48), (172, 66), (164, 104), (140, 118), (122, 92)],
 [(118, 10), (170, 4), (206, 14), (196, 40), (160, 46), (128, 34)],
 [(206, 8), (262, 6), (288, 22), (276, 52), (240, 58), (212, 40)],
 [(238, 108), (266, 104), (272, 122), (250, 130), (236, 120)],
]

# ---------------------------------------------------------------- layout
def wrap_also(d, num, city, text, col_w):
    prefix = f"{num} {city} — "
    pf, tf = F(SERIF_B, 9), F(SERIF, 9)
    pw = d.textlength(prefix, font=pf)
    words, lines, cur, first = text.split(), [], "", True
    for wd in words:
        avail = col_w - (pw if first else 0)
        t = (cur + " " + wd).strip()
        if d.textlength(t, font=tf) <= avail:
            cur = t
        else:
            lines.append((prefix if first else None, cur))
            cur, first = wd, False
    lines.append((prefix if first else None, cur))
    return lines

def draw_also_item(d, x, y, lines):
    pf, tf = F(SERIF_B, 9), F(SERIF, 9)
    yy = y
    for prefix, txt in lines:
        if prefix:
            num, rest = prefix.split(" ", 1)
            d.text((x, yy), num, font=pf, fill=RED)
            nx = x + d.textlength(num + " ", font=pf)
            d.text((nx, yy), rest, font=pf, fill=NAVY)
            tx = x + d.textlength(prefix, font=pf)
        else:
            tx = x
        d.text((tx, yy), txt, font=tf, fill=INK)
        yy += 11
    return yy

def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    diag = {}

    # ---- masthead (v1 hierarchy: small paper name, HUGE date, red text ticker)
    y = 12
    tracked(d, M, y, "THE WORLD IN ONE DAY", F(SERIF_B, 14), NAVY, 3)
    counts = "52 DATED STORIES · 12 REGIONS · 13 DRAWN SCENES · DAY 333 OF 2026"
    f_cnt = F(SERIF, 10)
    d.text((W - M - d.textlength(counts, font=f_cnt), y + 2), counts, font=f_cnt, fill=GREYBL)
    d.line([M, 30, W - M, 30], fill=NAVY, width=2)
    f_date = F(SERIF_B, 50)
    dt = "Sunday 29 November 2026"
    d.text(((W - d.textlength(dt, font=f_date)) / 2, 34), dt, font=f_date, fill=NAVY)
    f_tick = F(SERIF_B, 13)
    tk = "SPAIN'S RIGHT WINS 184  ·  MINES HIT 3 TANKERS IN HORMUZ  ·  ZELENSKY OFFERS CEASEFIRE"
    d.text(((W - d.textlength(tk, font=f_tick)) / 2, 90), tk, font=f_tick, fill=RED)
    d.line([M, 108, W - M, 108], fill=RED, width=2)

    # ---- heroes
    hy, hh, hw, hgap = 114, 214, 326, 8
    for i, h in enumerate(HEROES):
        x = M + i * (hw + hgap)
        d.rectangle([x, hy, x + hw, hy + hh], fill=CARD_BG, outline=RULE_LT, width=1)
        SCENES[h["scene"]](d, x + 1, hy + 1, hw - 2, 76)
        ly = hy + 80
        f_lab = F(SERIF_B, 11)
        d.text((x + 12, ly), h["num"], font=f_lab, fill=RED)
        lab = f"{h['region']} · {h['city']}"
        d.text((x + 12 + d.textlength(h["num"] + "  ", font=f_lab), ly),
               lab, font=f_lab, fill=GREYBL)
        f_hl = F(SERIF_B, 22)
        hl = h["headline"]
        assert d.textlength(hl, font=f_hl) <= hw - 24, f"hero headline too wide: {hl}"
        d.text((x + 12, ly + 23), hl, font=f_hl, fill=NAVY)
        f_bd = F(SERIF, 11)
        blines = wrap(d, h["body"], f_bd, hw - 24)
        assert len(blines) <= 3, f"hero body {len(blines)} lines: {h['num']}"
        yy = ly + 49
        for ln in blines:
            d.text((x + 12, yy), ln, font=f_bd, fill=INK)
            yy += 12
        f_why = F(SERIF_I, 11)
        wlines = wrap(d, "Why it matters: " + h["why"], f_why, hw - 24)
        assert len(wlines) <= 2, f"hero why {len(wlines)} lines: {h['num']}"
        yy = ly + 49 + 3 * 12 + 3
        for ln in wlines:
            d.text((x + 12, yy), ln, font=f_why, fill=(90, 40, 30))
            yy += 12
        f_src = F(SERIF, 9)
        d.text((x + 12, hy + hh - 16), h["sources"], font=f_src, fill=GREY)
        cw = chip(d, x + hw - 12 - 62, hy + hh - 17, h["status"],
                  STATUS_COLOR[h["status"]], 9)
        diag[f"hero{h['num']}"] = (len(blines), len(wlines))

    # ---- small cards
    cy0, ch, cgap = 336, 94, 8
    for r in range(3):
        for c in range(3):
            h = CARDS[r * 3 + c]
            x = M + c * (hw + hgap)
            y = cy0 + r * (ch + cgap)
            d.rectangle([x, y, x + hw, y + ch], fill=CARD_BG, outline=RULE_LT, width=1)
            SCENES[h["scene"]](d, x + 1, y + 1, 84, ch - 2)
            tx = x + 92
            f_lab = F(SERIF_B, 10)
            lab = f"{h['num']}  {h['region']} · {h['city']}"
            if h["tag"]:
                lab += f" · {h['tag']}"
            d.text((tx, y + 5), h["num"], font=f_lab, fill=RED)
            rest = lab[len(h["num"]) + 2:]
            d.text((tx + d.textlength(h["num"] + "  ", font=f_lab), y + 5),
                   rest, font=f_lab, fill=GREYBL)
            f_hl = F(SERIF_B, 13)
            hl = h["headline"]
            assert d.textlength(hl, font=f_hl) <= hw - 92 - 8, f"card headline too wide: {hl}"
            d.text((tx, y + 19), hl, font=f_hl, fill=NAVY)
            f_bd = F(SERIF, 10)
            blines = wrap(d, h["body"], f_bd, hw - 92 - 8)
            assert len(blines) <= 3, f"card body {len(blines)} lines: {h['num']}"
            yy = y + 36
            for ln in blines:
                d.text((tx, yy), ln, font=f_bd, fill=INK)
                yy += 12
            f_src = F(SERIF, 9)
            d.text((tx, y + ch - 14), h["sources"], font=f_src, fill=GREY)
            chip(d, x + hw - 12 - 62, y + ch - 15, h["status"],
                 STATUS_COLOR[h["status"]], 9)
            diag[f"card{h['num']}"] = len(blines)

    # ---- numbers bar (v1: dark navy, white numbers)
    ny = 642
    d.rectangle([M, ny, W - M, ny + 36], fill=NAVY)
    cw6 = (W - 2 * M) // 6
    for i, (num, lab) in enumerate(NUMBERS):
        x0 = M + i * cw6
        if i:
            d.line([x0, ny + 5, x0, ny + 31], fill=(90, 110, 150), width=1)
        f_n = F(SERIF_B, 24)
        d.text((x0 + (cw6 - d.textlength(num, font=f_n)) / 2, ny + 2),
               num, font=f_n, fill=(255, 255, 255))
        f_l = F(SERIF_B, 8)
        d.text((x0 + (cw6 - d.textlength(lab, font=f_l)) / 2, ny + 27),
               lab, font=f_l, fill=(210, 215, 225))

    # ---- region pills (12, v1 split, sums to 52)
    assert sum(n for _, n in REGIONS) == 52
    py = 684
    f_p = F(SERIF_B, 10)
    pills = [(f"{name} {n}") for name, n in REGIONS]
    widths = [int(d.textlength(p, font=f_p)) + 16 for p in pills]
    total = sum(widths) + (len(pills) - 1) * 6
    assert total <= W - 2 * M, f"pill row too wide: {total}"
    px = M + (W - 2 * M - total) // 2
    for p, wdt in zip(pills, widths):
        d.rounded_rectangle([px, py, px + wdt, py + 20], radius=10,
                            outline=NAVY, width=1)
        d.text((px + 8, py + 4), p, font=f_p, fill=NAVY)
        px += wdt + 6

    # ---- timeline (v1: light band, full descriptions)
    ty = 710
    f_tl = F(SERIF_B, 11)
    d.text((M, ty + 10), "SUNDAY IN UTC", font=f_tl, fill=NAVY)
    colw = (W - 2 * M - 120) // 6
    for i, (t, desc) in enumerate(TIMELINE):
        x0 = M + 120 + i * colw
        d.text((x0, ty), t, font=F(SERIF_B, 11), fill=RED)
        f_td = F(SERIF, 10)
        dlines = wrap(d, desc, f_td, colw - 8)
        assert len(dlines) <= 2, f"timeline desc {len(dlines)} lines: {t}"
        yy = ty + 14
        for ln in dlines:
            d.text((x0, yy), ln, font=f_td, fill=INK)
            yy += 12

    # ---- map + ALSO
    by = 754
    # map box
    d.rectangle([M, by, M + 300, by + 200], outline=RULE_LT, width=1)
    d.text((M + 8, by + 4), "WHERE IT HAPPENED", font=F(SERIF_B, 12), fill=NAVY)
    mx, my = M + 5, by + 26
    d.rectangle([mx, my, mx + 290, my + 150], fill=MAP_SEA)
    for poly in CONTINENTS:
        d.polygon([(mx + px, my + py) for px, py in poly], fill=MAP_LAND)
    for num, px_, py_ in PINS:
        d.ellipse([mx + px_ - 7, my + py_ - 7, mx + px_ + 7, my + py_ + 7],
                  fill=RED, outline=(255, 255, 255), width=1)
        f_pin = F(SERIF_B, 8)
        d.text((mx + px_ - d.textlength(num, font=f_pin) / 2, my + py_ - 4),
               num, font=f_pin, fill=(255, 255, 255))
    f_cap = F(SERIF, 9)
    d.text((M + 8, by + 178), "01 Madrid · 02 Hormuz · 03 Kyiv · 04 Taipei · 05 Bologna · 06 Lusail",
           font=f_cap, fill=GREY)
    d.text((M + 8, by + 190), "07 Kunar · 08 Los Angeles · 09 Inner Mongolia · 10 E. DRC · 11 Moe Bye · 12 Bern",
           font=f_cap, fill=GREY)
    # ALSO box
    ax = M + 310
    aw = W - M - ax
    d.text((ax, by + 4), "ALSO ON SUNDAY", font=F(SERIF_B, 12), fill=NAVY)
    f_a13 = F(SERIF_B, 12)
    d.text((W - M - d.textlength("13–52", font=f_a13), by + 4), "13–52",
           font=f_a13, fill=RED)
    d.line([ax, by + 22, W - M, by + 22], fill=RULE_LT, width=1)
    col_w = (aw - 24) // 3
    cols = [ALSO[0:14], ALSO[14:27], ALSO[27:40]]
    max_lines = 0
    for ci, col in enumerate(cols):
        cx = ax + ci * (col_w + 12)
        yy = by + 28
        for num, city, text in col:
            lines = wrap_also(d, str(num), city, text, col_w)
            assert len(lines) <= 2, f"ALSO item {num} wraps to {len(lines)}"
            yy = draw_also_item(d, cx, yy, lines)
        max_lines = max(max_lines, (yy - (by + 28)) // 11)
    diag["also_max_lines_per_col"] = max_lines
    assert max_lines <= 15, f"ALSO too tall: {max_lines} lines/col"
    assert by + 28 + max_lines * 11 <= by + 200, "ALSO overflows section"

    # ---- DATE CHECK (v1: gold box, 3 lines, 12px leading)
    dy = 960
    d.rectangle([M, dy, W - M, dy + 38], outline=GOLD, width=1)
    d.text((M + 8, dy + 12), "DATE CHECK", font=F(SERIF_B, 12), fill=GOLD)
    f_dc = F(SERIF, 10)
    f_dcb = F(SERIF_B, 10)
    for i, (lab, txt) in enumerate(DATECHECK):
        yy = dy + 3 + i * 12
        lx = M + 108
        d.text((lx, yy), lab, font=f_dcb, fill=INK)
        d.text((lx + d.textlength(lab + " ", font=f_dcb), yy), txt, font=f_dc, fill=INK)

    # ---- legend + sources
    f_lg = F(SERIF, 9)
    d.text((M, 1002), LEGEND, font=f_lg, fill=INK)
    f_sr = F(SERIF, 8)
    d.text((M, 1012), SOURCES, font=f_sr, fill=GREY)

    assert len(HEROES) + len(CARDS) + len(ALSO) == 52, "story count != 52"
    return img, diag

def main():
    img, diag = build()
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, "PNG")
    h = hashlib.md5(open(out, "rb").read()).hexdigest()
    print("entry.png md5", h, os.path.getsize(out), "bytes")
    print("diag", diag)

if __name__ == "__main__":
    main()
