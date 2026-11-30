# news-image v15 — hand-written from scratch (no prior version's code read).
# Only v1/v10/v11/v12/v13/v14 entry.png images + status prose were consulted.
# Lever: Mediterranean channel + Italy boot on the map; seat-bar "184" annotation.
from PIL import Image, ImageDraw, ImageFont
import math, textwrap

W, H = 1024, 1024
CREAM = (247, 242, 231)
NAVY = (27, 42, 74)
RED = (178, 52, 52)
PINRED = (178, 34, 34)
PPBLUE = (52, 84, 138)
VOXGREEN = (74, 138, 78)
PSOE_RED = (178, 52, 52)
GREYSEG = (192, 187, 174)
SEA = (233, 231, 218)
LAND = (206, 208, 190)
COAST = (182, 188, 166)
GRAT = (196, 192, 175)
GOLD = (165, 135, 50)
OFFGREEN = (40, 120, 60)
BALLOTGREEN = (40, 140, 70)
GREY = (110, 110, 105)
DARKGREY = (90, 90, 88)

SERIF = "/home/hatch/workspace/makefun/news-image-20261129/LiberationSerif-Regular.ttf"
SERIFB = "/home/hatch/workspace/makefun/news-image-20261129/LiberationSerif-Bold.ttf"
SERIFI = "/home/hatch/workspace/makefun/news-image-20261129/LiberationSerif-Italic.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANSB = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"

def F(path, size):
    return ImageFont.truetype(path, size)

def wrap(draw, text, font, width):
    """Greedy word wrap to a pixel width; returns list of lines."""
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

def text_w(draw, text, font):
    return draw.textlength(text, font=font)

CHIP_STYLE = {
    "CONFIRMED": NAVY,
    "REPORTED": GOLD,
    "CLAIM": RED,
    "OFFICIAL": OFFGREEN,
}

def draw_chip(d, x_right, y_top, label, height=13):
    """Status chip, right-aligned at x_right, top y_top. Returns (x0,x1)."""
    col = CHIP_STYLE[label]
    f = F(SANSB, 9)
    tw = d.textlength(label, font=f)
    w = int(tw) + 10
    x0 = x_right - w
    d.rounded_rectangle([x0, y_top, x_right, y_top + height], radius=3,
                        outline=col, width=1)
    d.text(((x0 + x_right) / 2, y_top + height / 2), label, font=f,
           fill=col, anchor="mm")
    return (x0, x_right)

def draw_eyebrow(d, x, y, num, rest):
    f = F(SANSB, 9)
    d.text((x, y), num, font=f, fill=RED)
    nx = x + d.textlength(num, font=f) + 3
    d.text((nx, y), rest, font=f, fill=NAVY)

def chaikin(pts, rounds=2):
    for _ in range(rounds):
        out = [pts[0]]
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            out.append((x0 * 0.75 + x1 * 0.25, y0 * 0.75 + y1 * 0.25))
            out.append((x0 * 0.25 + x1 * 0.75, y0 * 0.25 + y1 * 0.75))
        out.append(pts[-1])
        pts = out
    return pts

def project(lon, lat):
    return (177.4 + 0.9 * lon, 861.4 - 1.1 * lat)

def poly_ll(pts):
    return [project(lon, lat) for lon, lat in pts]

# ---------------------------------------------------------------- masthead
def draw_masthead(d):
    f = F(SANSB, 9)
    d.text((16, 16), "THE WORLD IN ONE DAY", font=f, fill=NAVY)
    right = "46 DATED STORIES \u00b7 12 REGIONS \u00b7 13 DRAWN SCENES \u00b7 DAY 333 OF 2026"
    d.text((1008, 16), right, font=f, fill=NAVY, anchor="ra")
    d.text((16, 58), "Sunday 29 November 2026", font=F(SERIFB, 46), fill=NAVY)
    tick = "SPAIN\u2019S RIGHT WINS 184 \u00b7 MINES HIT 3 TANKERS IN HORMUZ \u00b7 ZELENSKY OFFERS CEASEFIRE"
    tf = F(SANSB, 11)
    d.text((512, 99), tick, font=tf, fill=RED, anchor="ma")
    d.rectangle([16, 117, 1008, 118], fill=RED)

# ---------------------------------------------------------------- seat bar (hero 1)
def draw_seat_bar(d):
    # v15 annotation: centre label becomes "184 \u00b7 MAJORITY" on the fill
    # edge; the 176 tick keeps a tiny "176" under the bar.
    lf = F(SANSB, 9)
    d.text((24, 122), "350 SEATS", font=lf, fill=NAVY)
    lab = "184 \u00b7 MAJORITY"
    d.text((207, 122), lab, font=lf, fill=NAVY, anchor="ma")
    y0, y1 = 137, 151
    d.rectangle([24, y0, 155, y1], fill=PPBLUE)
    d.rectangle([156, y0, 207, y1], fill=VOXGREEN)
    d.rectangle([208, y0, 323, y1], fill=PSOE_RED)
    d.rectangle([324, y0, 342, y1], fill=GREYSEG)
    nf = F(SANSB, 9)
    d.text((90, y0 + 3), "132", font=nf, fill=(255, 255, 255), anchor="ma")
    d.text((181, y0 + 3), "52", font=nf, fill=(255, 255, 255), anchor="ma")
    d.text((265, y0 + 3), "116", font=nf, fill=(255, 255, 255), anchor="ma")
    # majority tick at 176 seats -> x 200
    d.rectangle([200, 133, 201, 155], fill=NAVY)
    sf = F(SANSB, 8)
    d.text((200, 153), "176", font=sf, fill=DARKGREY, anchor="ma")
    # 184 chip
    d.rounded_rectangle([155, 163, 215, 191], radius=6, fill=NAVY)
    d.text((185, 177), "184", font=F(SANSB, 20), fill=(255, 255, 255), anchor="mm")

# ---------------------------------------------------------------- hero text
HEROES = [
    dict(x=16, eyebrow=("01", "W EUROPE \u00b7 MADRID"), title="Spain\u2019s right wins a majority",
         title_size=25,
         body="PP 132, PSOE 116, Vox 52. PP plus Vox take 184 of 350 seats, past the 176 majority. S\u00e1nchez concedes and calls Feij\u00f3o; turnout near 80%, the highest in four decades.",
         why="Why it matters: First right-wing majority since 2011. A new parliament sits on 23 December.",
         source="REUTERS \u00b7 AL JAZEERA", chip="CONFIRMED"),
    dict(x=350, eyebrow=("02", "MIDDLE EAST \u00b7 HORMUZ"), title="Mines hit 3 tankers in Hormuz",
         title_size=24,
         body="The IRGC Navy says mines struck a supertanker north of Khasab and a second vessel east of the strait; a third exploded off Ghanam Island and was abandoned.",
         why="Why it matters: CENTCOM says it destroyed an IRGC minelayer before any mines were laid; the main lanes stay mine-free.",
         source="REUTERS \u00b7 ALJAZEERA \u00b7 AP", chip="CLAIM"),
    dict(x=688, eyebrow=("03", "E EUROPE \u00b7 KYIV"), title="Zelensky offers a ceasefire",
         title_size=25,
         body="Ready to stop \u201cwhere we are\u201d along the current front line \u2014 \u201ca very big compromise\u201d. Russia launched 140 drones overnight; Ukraine says 101 were downed.",
         why="Why it matters: The first time Kyiv has publicly offered to freeze the line. Moscow has not answered.",
         source="ALJAZEERA \u00b7 UKRAINSKA PRAVDA", chip="REPORTED"),
]

def draw_hero_text(d, h):
    x = h["x"]
    draw_eyebrow(d, x, 208, h["eyebrow"][0], h["eyebrow"][1])
    d.text((x, 234), h["title"], font=F(SERIFB, h["title_size"]), fill=NAVY)
    bf = F(SERIF, 10)
    lines = wrap(d, h["body"], bf, 317)
    for i, ln in enumerate(lines):
        d.text((x, 254 + 11 * i), ln, font=bf, fill=NAVY)
    wf = F(SERIFI, 10)
    wlines = wrap(d, h["why"], wf, 317)
    for i, ln in enumerate(wlines):
        d.text((x, 285 + 11 * i), ln, font=wf, fill=NAVY)
    sf = F(SANS, 9)
    d.text((x, 307), h["source"], font=sf, fill=GREY)
    col_right = {16: 329, 350: 659, 688: 992}[x]
    draw_chip(d, col_right, 304, h["chip"])


# ---------------------------------------------------------------- scenes
def scene_tanker(d, x0, y0, x1, y1):
    """Hero 2: mines hit tankers in Hormuz. Light sky, two vessels, cranes."""
    w, h = x1 - x0, y1 - y0
    d.rectangle([x0, y0, x1, y1], fill=(226, 232, 236))
    # sun
    d.ellipse([x0 + w - 52, y0 + 8, x0 + w - 22, y0 + 38], fill=(240, 200, 120))
    # clouds
    for cx, cy in ((x0 + 40, y0 + 14), (x0 + 190, y0 + 10)):
        d.ellipse([cx, cy, cx + 42, cy + 12], fill=(255, 255, 255))
        d.ellipse([cx + 12, cy - 5, cx + 34, cy + 8], fill=(255, 255, 255))
    # birds
    for bx, by in ((x0 + 150, y0 + 30), (x0 + 170, y0 + 24), (x0 + 190, y0 + 32)):
        d.arc([bx, by, bx + 8, by + 6], 200, 340, fill=NAVY, width=1)
        d.arc([bx + 8, by, bx + 16, by + 6], 200, 340, fill=NAVY, width=1)
    # sea band
    sea_y = y0 + int(h * 0.62)
    d.rectangle([x0, sea_y, x1, y1], fill=(38, 62, 96))
    for wy in (sea_y + 8, sea_y + 20):
        for wx in range(x0 + 8, x1 - 8, 26):
            d.arc([wx, wy, wx + 16, wy + 6], 180, 360, fill=(160, 190, 220), width=1)
    # far vessel, left horizon
    fx0 = x0 + 14
    d.rectangle([fx0, sea_y - 12, fx0 + 70, sea_y - 2], fill=(70, 90, 120))
    d.rectangle([fx0 + 8, sea_y - 20, fx0 + 30, sea_y - 12], fill=(70, 90, 120))
    d.rectangle([fx0 + 52, sea_y - 16, fx0 + 58, sea_y - 12], fill=(70, 90, 120))
    # main tanker, right
    hx0, hx1 = x0 + int(w * 0.38), x1 - 10
    hy = sea_y - 4
    d.rectangle([hx0, hy - 14, hx1, hy], fill=(24, 36, 64))
    # superstructure
    d.rectangle([hx1 - 64, hy - 34, hx1 - 14, hy - 14], fill=(240, 240, 238))
    for i in range(3):
        d.rectangle([hx1 - 58 + i * 14, hy - 30, hx1 - 50 + i * 14, hy - 22],
                    fill=(240, 190, 90))
    # funnel + smoke
    d.rectangle([hx1 - 76, hy - 30, hx1 - 66, hy - 14], fill=(200, 60, 50))
    d.ellipse([hx1 - 84, hy - 44, hx1 - 70, hy - 32], fill=(220, 220, 220))
    d.ellipse([hx1 - 96, hy - 52, hx1 - 82, hy - 40], fill=(225, 225, 225))
    # cranes
    for cx in (x0 + int(w * 0.28), x0 + int(w * 0.52)):
        d.line([cx, sea_y - 4, cx, sea_y - 34], fill=(60, 70, 90), width=2)
        d.line([cx, sea_y - 34, cx + 18, sea_y - 22], fill=(60, 70, 90), width=2)
        d.line([cx + 18, sea_y - 22, cx + 18, sea_y - 14], fill=(60, 70, 90), width=1)

def scene_kyiv(d, x0, y0, x1, y1):
    """Hero 3: Kyiv at night. Navy sky, gold dome, city silhouette, stars."""
    d.rectangle([x0, y0, x1, y1], fill=(18, 30, 58))
    for sx, sy in ((x0 + 30, y0 + 12), (x0 + 90, y0 + 8), (x0 + 150, y0 + 16),
                   (x0 + 210, y0 + 10), (x0 + 260, y0 + 18), (x0 + 300, y0 + 8),
                   (x0 + 60, y0 + 26), (x0 + 240, y0 + 26)):
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=(240, 220, 160))
    # moon
    d.ellipse([x1 - 40, y0 + 8, x1 - 18, y0 + 30], fill=(240, 235, 210))
    # skyline
    base = y1
    skyline = [(x0, base - 34), (x0 + 40, base - 34), (x0 + 40, base - 48),
               (x0 + 70, base - 48), (x0 + 70, base - 30), (x0 + 110, base - 30),
               (x0 + 110, base - 44), (x0 + 140, base - 44), (x0 + 140, base - 26),
               (x0 + 190, base - 26), (x0 + 190, base - 40), (x0 + 220, base - 40),
               (x0 + 220, base - 30), (x0 + 260, base - 30), (x0 + 260, base - 46),
               (x0 + 290, base - 46), (x0 + 290, base - 28), (x1, base - 28),
               (x1, base), (x0, base)]
    d.polygon(skyline, fill=(12, 20, 42))
    # gold dome church, centre-left
    cx = x0 + 150
    d.rectangle([cx - 22, base - 56, cx + 22, base - 26], fill=(30, 45, 80))
    d.pieslice([cx - 16, base - 78, cx + 16, base - 52], 180, 360,
               fill=(212, 175, 90))
    d.rectangle([cx - 1, base - 88, cx + 1, base - 76], fill=(212, 175, 90))
    # lit windows
    for wx, wy in ((x0 + 48, base - 42), (x0 + 118, base - 38),
                   (x0 + 198, base - 34), (x0 + 268, base - 40),
                   (cx - 8, base - 46), (cx + 8, base - 46)):
        d.rectangle([wx, wy, wx + 4, wy + 5], fill=(240, 200, 100))

def scene_ballot(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(228, 232, 236))
    # table
    d.rectangle([x0, y1 - 22, x1, y1], fill=(190, 180, 160))
    # ballot box
    bx0, bx1, by0, by1 = x0 + 16, x1 - 16, y0 + 22, y1 - 22
    d.rectangle([bx0, by0, bx1, by1], fill=(255, 255, 255))
    d.rectangle([bx0 - 3, by0 - 8, bx1 + 3, by0], fill=NAVY)
    d.rectangle([x0 + 34, by0 - 6, x0 + 49, by0 - 2], fill=(20, 20, 20))
    # green check
    d.line([bx0 + 12, by0 + 26, bx0 + 24, by0 + 38], fill=BALLOTGREEN, width=4)
    d.line([bx0 + 24, by0 + 38, bx0 + 44, by0 + 12], fill=BALLOTGREEN, width=4)
    # ballot paper
    d.rectangle([x1 - 26, y0 + 10, x1 - 6, y0 + 26], fill=(255, 255, 255),
                outline=(180, 180, 180))

def scene_tennis(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(96, 140, 90))
    d.rectangle([x0, y0, x1, y1 - 16], fill=(128, 170, 115))
    # court lines
    d.rectangle([x0 + 8, y0 + 10, x1 - 8, y1 - 20], outline=(255, 255, 255), width=1)
    d.line([x0 + 8, y0 + 38, x1 - 8, y0 + 38], fill=(255, 255, 255), width=1)
    # net
    d.rectangle([x0, y1 - 34, x1, y1 - 30], fill=(30, 40, 60))
    d.rectangle([x0 + 4, y1 - 38, x0 + 7, y1 - 26], fill=(30, 40, 60))
    d.rectangle([x1 - 7, y1 - 38, x1 - 4, y1 - 26], fill=(30, 40, 60))
    # ball on baseline + shadow
    bx, by = x0 + 52, y1 - 24
    d.ellipse([bx - 9, by + 4, bx + 9, by + 8], fill=(60, 80, 50))
    d.ellipse([bx - 6, by - 6, bx + 6, by + 6], fill=(220, 230, 60))

def scene_racecar(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(22, 34, 60))
    # track
    d.rectangle([x0, y1 - 18, x1, y1], fill=(60, 66, 76))
    d.line([x0, y1 - 18, x1, y1 - 18], fill=(220, 220, 220), width=1)
    # car body (fills the scene)
    cx0, cx1, cy = x0 + 6, x1 - 6, y1 - 30
    d.polygon([(cx0, cy), (cx0 + 14, cy - 14), (cx0 + 48, cy - 14),
               (cx0 + 62, cy - 5), (cx1, cy - 5), (cx1, cy)],
              fill=(200, 40, 40))
    d.polygon([(cx0 + 28, cy - 14), (cx0 + 39, cy - 21), (cx0 + 50, cy - 14)],
              fill=(180, 30, 30))
    d.rectangle([cx0 + 16, cy - 12, cx0 + 33, cy - 5], fill=(240, 240, 240))
    for wx in (cx0 + 14, cx0 + 52):
        d.ellipse([wx, cy - 2, wx + 13, cy + 11], fill=(15, 15, 15))
        d.ellipse([wx + 3, cy + 1, wx + 10, cy + 8], fill=(120, 120, 120))
    d.line([cx0 + 56, cy - 5, cx0 + 63, cy - 5], fill=(255, 255, 255), width=2)

def scene_school(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(232, 234, 228))
    # mountains
    d.polygon([(x0, y1), (x0 + 18, y0 + 26), (x0 + 38, y1)], fill=(150, 160, 150))
    d.polygon([(x0 + 46, y1), (x0 + 66, y0 + 20), (x1, y1)], fill=(130, 145, 135))
    # sun
    d.ellipse([x1 - 24, y0 + 8, x1 - 8, y0 + 24], fill=(240, 190, 90))
    # schoolhouse
    hx0, hx1, hy0, hy1 = x0 + 18, x1 - 18, y0 + 34, y1 - 10
    d.rectangle([hx0, hy0 + 12, hx1, hy1], fill=(255, 255, 255))
    d.polygon([(hx0 - 4, hy0 + 14), ((hx0 + hx1) // 2, hy0 - 2), (hx1 + 4, hy0 + 14)],
              fill=(178, 52, 52))
    d.rectangle([hx0 + 22, hy0 + 30, hx0 + 32, hy1], fill=(90, 60, 40))
    d.rectangle([hx0 + 8, hy0 + 20, hx0 + 16, hy0 + 28], fill=(150, 190, 220))
    d.rectangle([hx1 - 16, hy0 + 20, hx1 - 8, hy0 + 28], fill=(150, 190, 220))

def scene_quake(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(22, 34, 60))
    # grid
    for gx in range(x0 + 10, x1, 12):
        d.line([gx, y0 + 6, gx, y1 - 6], fill=(40, 55, 85), width=1)
    for gy in range(y0 + 10, y1, 12):
        d.line([x0 + 6, gy, x1 - 6, gy], fill=(40, 55, 85), width=1)
    # trace
    pts = [(x0 + 4, y0 + 40), (x0 + 16, y0 + 40), (x0 + 20, y0 + 28),
           (x0 + 26, y0 + 52), (x0 + 32, y0 + 20), (x0 + 38, y0 + 56),
           (x0 + 44, y0 + 30), (x0 + 50, y0 + 46), (x0 + 58, y0 + 40),
           (x0 + 66, y0 + 44), (x0 + 74, y0 + 40), (x1 - 4, y0 + 40)]
    d.line(pts, fill=(220, 60, 50), width=2)
    for dx, dy in ((x0 + 24, y0 + 22), (x0 + 40, y0 + 52), (x0 + 58, y0 + 30)):
        d.polygon([(dx, dy - 5), (dx + 5, dy), (dx, dy + 5), (dx - 5, dy)],
                  fill=(240, 200, 90))

def scene_capsule(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(20, 32, 58))
    for sx, sy in ((x0 + 10, y0 + 10), (x0 + 30, y0 + 6), (x0 + 62, y0 + 12),
                   (x0 + 74, y0 + 8), (x0 + 48, y0 + 18)):
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=(240, 240, 240))
    cx = (x0 + x1) // 2
    # canopy
    d.pieslice([cx - 26, y0 + 6, cx + 26, y0 + 46], 180, 360, fill=(220, 90, 40))
    d.line([cx - 26, y0 + 26, cx - 8, y1 - 22], fill=(255, 255, 255), width=1)
    d.line([cx + 26, y0 + 26, cx + 8, y1 - 22], fill=(255, 255, 255), width=1)
    d.line([cx, y0 + 6, cx, y1 - 22], fill=(255, 255, 255), width=1)
    # capsule
    d.rounded_rectangle([cx - 10, y1 - 24, cx + 10, y1 - 8], radius=4,
                        fill=(200, 200, 195))
    d.rectangle([cx - 10, y1 - 24, cx + 10, y1 - 18], fill=(178, 52, 52))

def scene_tent(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(214, 200, 170))
    d.polygon([(x0, y1), (x0 + 20, y0 + 22), (x0 + 44, y1)], fill=(140, 145, 135))
    # tent
    d.polygon([(x0 + 18, y1 - 8), (x0 + 42, y0 + 26), (x0 + 66, y1 - 8)],
              fill=(190, 160, 110))
    d.polygon([(x0 + 36, y1 - 8), (x0 + 42, y0 + 38), (x0 + 48, y1 - 8)],
              fill=(60, 45, 30))
    # flag
    d.line([x0 + 42, y0 + 26, x0 + 42, y0 + 8], fill=(80, 60, 40), width=2)
    d.polygon([(x0 + 42, y0 + 8), (x0 + 56, y0 + 12), (x0 + 42, y0 + 16)],
              fill=(178, 52, 52))

def scene_drone(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(228, 232, 236))
    cx, cy = (x0 + x1) // 2, y0 + 34
    # ground shadow
    d.ellipse([cx - 18, y1 - 12, cx + 18, y1 - 4], fill=(180, 185, 180))
    # arms
    for dx, dy in ((-20, -10), (20, -10), (-20, 10), (20, 10)):
        d.line([cx, cy, cx + dx, cy + dy], fill=(40, 40, 40), width=2)
        # rotor rings
        d.ellipse([cx + dx - 8, cy + dy - 8, cx + dx + 8, cy + dy + 8],
                  outline=(120, 125, 130), width=1)
        d.ellipse([cx + dx - 4, cy + dy - 4, cx + dx + 4, cy + dy + 4],
                  outline=(150, 155, 160), width=1)
        d.ellipse([cx + dx - 2, cy + dy - 2, cx + dx + 2, cy + dy + 2],
                  fill=(40, 40, 40))
    d.ellipse([cx - 9, cy - 6, cx + 9, cy + 6], fill=(60, 60, 60))
    d.ellipse([cx - 3, cy - 2, cx + 3, cy + 2], fill=(178, 52, 52))

def scene_mountains(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(206, 216, 222))
    # back mountain
    d.polygon([(x0, y1), (x0 + 24, y0 + 24), (x0 + 52, y1)], fill=(140, 150, 160))
    # front mountain
    d.polygon([(x0 + 30, y1), (x0 + 58, y0 + 14), (x1, y1)], fill=(110, 125, 140))
    # snow caps
    d.polygon([(x0 + 20, y0 + 30), (x0 + 24, y0 + 24), (x0 + 28, y0 + 30)],
              fill=(255, 255, 255))
    d.polygon([(x0 + 53, y0 + 20), (x0 + 58, y0 + 14), (x0 + 63, y0 + 20)],
              fill=(255, 255, 255))
    # Swiss flag on the front peak
    fx = x0 + 58
    d.line([fx, y0 + 14, fx, y0 + 2], fill=(80, 60, 40), width=1)
    d.rectangle([fx, y0 + 2, fx + 14, y0 + 10], fill=(178, 34, 34))
    d.rectangle([fx + 6, y0 + 3, fx + 8, y0 + 9], fill=(255, 255, 255))
    d.rectangle([fx + 3, y0 + 5, fx + 11, y0 + 7], fill=(255, 255, 255))


# ---------------------------------------------------------------- cards
CARDS = [
    dict(row=0, col=0, eyebrow=("04", "E ASIA \u00b7 TAIPEI \u00b7 VOTE SAT"),
         title="Taiwan count ends: KMT 11, DPP 10",
         body="Final count: KMT 11, DPP 10, independent 1 of 22. Chiang Wan-an re-elected in Taipei, 53.7%. Nuclear referendum passes 61.99%.",
         source="FOCUS TAIWAN", chip="CONFIRMED", scene=scene_ballot,
         caption="KMT 11 \u00b7 DPP 10"),
    dict(row=0, col=1, eyebrow=("05", "W EUROPE \u00b7 BOLOGNA"),
         title="Italy win the Davis Cup again",
         body="Italy beat Spain 2-1 in Bologna. Musetti and Vavassori took the deciding doubles 6-2, 7-5 \u2014 a fourth straight title.",
         source="AP", chip="CONFIRMED", scene=scene_tennis),
    dict(row=0, col=2, eyebrow=("06", "MIDDLE EAST \u00b7 LUSAIL"),
         title="Antonelli wins in Qatar",
         body="Antonelli takes his 10th win of the season and the world title. Russell second, +31.476s; Piastri third.",
         source="MOTORSPORT", chip="CONFIRMED", scene=scene_racecar),
    dict(row=1, col=0, eyebrow=("07", "S ASIA \u00b7 KUNAR \u00b7 SAT 28 NOV"),
         title="Blast kills 10 pupils in Kunar",
         body="A mining explosives depot blew up beside a school in Asadabad: 10 pupils dead, 110 hurt, mostly children. Negligence blamed.",
         source="PAJHWOK", chip="REPORTED", scene=scene_school),
    dict(row=1, col=1, eyebrow=("08", "N AMERICA \u00b7 LOS ANGELES \u00b7 SAT 28 NOV"),
         title="M5.0 quake shakes Los Angeles",
         body="Saturday 09:30 PT, 3.7 miles off Manhattan Beach: 100+ aftershocks, largest M4.5. Biggest since 2014.",
         source="USGS", chip="CONFIRMED", scene=scene_quake),
    dict(row=1, col=2, eyebrow=("09", "SPACE \u00b7 INNER MONGOLIA"),
         title="Shenzhou-23 comes home",
         body="Undocked 15:42 UTC, landed 21:21 UTC. Aboard: Zhang Zhiyun, Lai Kai-yang (Hong Kong\u2019s first) and Muhammad Zeeshan Ali (Pakistan\u2019s first).",
         source="CGTN", chip="OFFICIAL", scene=scene_capsule, wrap=230),
    dict(row=2, col=0, eyebrow=("10", "S ASIA \u00b7 KOHLU"),
         title="Gunmen kill 11 miners in Kohlu",
         body="Eleven coal miners from the Chamlang mines were abducted from two pickups in Hosri and shot dead. No group has claimed it.",
         source="DAWN", chip="REPORTED", scene=scene_tent),
    dict(row=2, col=1, eyebrow=("11", "AFRICA \u00b7 WEST KORDOFAN"),
         title="Drones kill 14 in West Kordofan",
         body="Two strikes: eight dead in a vehicle heading to Ghubeish market, six at a restaurant. An observatory blames army drones.",
         source="AFP", chip="REPORTED", scene=scene_drone),
    dict(row=2, col=2, eyebrow=("12", "W EUROPE \u00b7 BERN"),
         title="Swiss back looser arms exports",
         body="Arms-export easing passes 54.3%, letting sales to 36 partner states even in wartime. The fireworks ban passes 59.8%.",
         source="SWISSINFO", chip="CONFIRMED", scene=scene_mountains),
]

ROW_SY = [335, 443, 551]
SCENE_X = [24, 356, 688]
TEXT_X = [122, 454, 786]
CHIP_RIGHT = [329, 659, 992]

def draw_card(d, c):
    sy = ROW_SY[c["row"]]
    sx = SCENE_X[c["col"]]
    tx = TEXT_X[c["col"]]
    c["scene"](d, sx, sy, sx + 83, sy + 77)
    draw_eyebrow(d, tx, sy + 5, c["eyebrow"][0], c["eyebrow"][1])
    d.text((tx, sy + 21), c["title"], font=F(SERIFB, 14), fill=NAVY)
    bf = F(SERIF, 11)
    lines = wrap(d, c["body"], bf, c.get("wrap", 225))
    for i, ln in enumerate(lines[:3]):
        d.text((tx, sy + 51 + 13 * i), ln, font=bf, fill=NAVY)
    d.text((tx, sy + 90), c["source"], font=F(SANS, 9), fill=GREY)
    chip_y = sy + 84 if c["row"] == 2 else sy + 90
    draw_chip(d, CHIP_RIGHT[c["col"]], chip_y, c["chip"])
    if c.get("caption"):
        d.text((sx + 41, sy + 79), c["caption"], font=F(SANS, 9),
               fill=GREY, anchor="ma")

# ---------------------------------------------------------------- number bar
NUMBAR = [("184", "PP+VOX SEATS \u00b7 176 NEEDED"), ("3", "TANKERS HIT"),
          ("101", "DRONES DOWNED"), ("61.99%", "NUCLEAR YES"),
          ("2\u20131", "DAVIS CUP"), ("11", "MINERS KILLED")]
NUMBAR_X = [16, 181, 346, 512, 677, 842, 1008]

def draw_numbar(d):
    d.rectangle([16, 650, 1008, 692], fill=NAVY)
    for bx in NUMBAR_X[1:-1]:
        d.line([bx, 650, bx, 692], fill=(70, 85, 120), width=1)
    nf = F(SERIFB, 28)
    lf = F(SANS, 9)
    for i, (num, lab) in enumerate(NUMBAR):
        cx = (NUMBAR_X[i] + NUMBAR_X[i + 1]) / 2
        d.text((cx, 656), num, font=nf, fill=(255, 255, 255), anchor="ma")
        d.text((cx, 684), lab, font=lf, fill=(205, 210, 220), anchor="ma")

# ---------------------------------------------------------------- pills
PILLS = [
    (22, 77, "W EUROPE"), (111, 164, "E EUROPE"), (199, 266, "MIDDLE EAST"),
    (301, 336, "S ASIA"), (371, 407, "E ASIA"), (442, 483, "SE ASIA"),
    (518, 591, "CENTRAL ASIA"), (625, 665, "AFRICA"), (700, 757, "N AMERICA"),
    (792, 848, "S AMERICA"), (883, 930, "OCEANIA"), (965, 1002, "SPACE"),
]

def draw_pills(d):
    pf = F(SANSB, 9)
    for x0, x1, lab in PILLS:
        d.rounded_rectangle([x0, 704, x1, 726], radius=11, outline=NAVY, width=1)
        d.text(((x0 + x1) / 2, 715), lab, font=pf, fill=NAVY, anchor="mm")

# ---------------------------------------------------------------- timeline
TL_NODES = [150, 310, 430, 545, 700, 890]
TL_LABELS = [("OVERNIGHT", RED, 150), ("MORNING", RED, 310),
             ("15:42", NAVY, 430), ("15:47", NAVY, 545),
             ("EVENING", RED, 700), ("21:21", NAVY, 890)]
TL_CAPS = ["Russia launches 140 drones; 101 downed",
           "IRGC: mines hit tankers in Hormuz",
           "Shenzhou-23 undocks from Tiangong",
           "Falcon 9 lifts Cygnus XL to the ISS",
           "S\u00e1nchez concedes in Madrid",
           "Shenzhou-23 lands in Inner Mongolia"]

def draw_timeline(d):
    d.rectangle([16, 743, 1008, 744], fill=NAVY)
    for nx in TL_NODES:
        d.ellipse([nx - 3, 740, nx + 3, 746], fill=NAVY)
    lf = F(SANSB, 9)
    d.text((16, 729), "SUNDAY IN UTC", font=lf, fill=NAVY)
    for lab, col, nx in TL_LABELS:
        d.text((nx, 729), lab, font=lf, fill=col, anchor="ma")
    cf = F(SANS, 8)
    # captions are 8px; c1/c2/c5/c6 centred on their nodes, c3/c4 nudged
    # right so each starts 6px after the previous caption ends.
    widths = [d.textlength(c, font=cf) for c in TL_CAPS]
    xs = []
    xs.append(TL_NODES[0] - widths[0] / 2)
    xs.append(TL_NODES[1] - widths[1] / 2)
    xs.append(xs[1] + widths[1] + 6)
    xs.append(xs[2] + widths[2] + 6)
    xs.append(TL_NODES[4] - widths[4] / 2)
    xs.append(TL_NODES[5] - widths[5] / 2)
    for x, cap in zip(xs, TL_CAPS):
        d.text((x, 752), cap, font=cf, fill=GREY)

# ---------------------------------------------------------------- map
NA = [(-168, 66), (-165, 60), (-158, 58), (-152, 60), (-145, 60), (-140, 60),
      (-135, 58), (-130, 54), (-125, 49), (-124, 42), (-120, 34), (-114, 29),
      (-110, 24), (-105, 20), (-97, 16), (-94, 17), (-90, 14), (-86, 12),
      (-83, 9), (-80, 8), (-79, 9), (-82, 9), (-85, 11), (-87, 13), (-88, 15),
      (-90, 14), (-92, 15), (-94, 17), (-97, 19), (-97, 22), (-93, 19),
      (-90, 21), (-87, 21), (-86, 20), (-84, 24), (-81, 25), (-80, 27),
      (-80, 30), (-81, 32), (-79, 34), (-76, 35), (-74, 39), (-70, 42),
      (-68, 44), (-65, 44), (-60, 46), (-55, 47), (-53, 48), (-56, 50),
      (-60, 52), (-64, 55), (-66, 58), (-68, 58), (-72, 58), (-78, 55),
      (-80, 52), (-82, 55), (-85, 58), (-87, 58), (-90, 56), (-92, 57),
      (-95, 58), (-92, 60), (-88, 59), (-85, 62), (-82, 63), (-80, 66),
      (-83, 68), (-88, 68), (-92, 66), (-95, 68), (-100, 68), (-110, 68),
      (-120, 69), (-130, 70), (-140, 70), (-150, 70), (-160, 70), (-165, 68)]
GREENLAND = [(-58, 64), (-52, 60), (-45, 60), (-40, 64), (-32, 68), (-25, 70),
             (-20, 70), (-22, 74), (-30, 76), (-40, 76), (-50, 74), (-58, 70),
             (-60, 66)]
SA = [(-79, 9), (-77, 7), (-76, 4), (-78, 0), (-80, -3), (-81, -6), (-79, -9),
      (-76, -13), (-74, -16), (-71, -18), (-70, -21), (-70, -26), (-70, -30),
      (-71, -33), (-73, -37), (-73, -41), (-73, -45), (-72, -48), (-70, -52),
      (-67, -55), (-65, -52), (-66, -48), (-64, -43), (-61, -38), (-58, -34),
      (-54, -34), (-50, -30), (-47, -26), (-43, -23), (-40, -21), (-38, -16),
      (-36, -12), (-35, -8), (-35, -6), (-37, -5), (-41, -3), (-44, -2),
      (-48, 0), (-51, 2), (-54, 6), (-57, 7), (-61, 9), (-65, 10), (-68, 11),
      (-71, 12), (-74, 11), (-77, 10)]
AFRICA = [(-6, 35), (-2, 35), (3, 37), (7, 37), (10, 37), (11, 34), (13, 32),
          (15, 32), (19, 30), (21, 31), (25, 32), (30, 31), (32, 31), (33, 29),
          (34, 28), (36, 26), (37, 24), (38, 21), (39, 19), (40, 16), (41, 13),
          (43, 11), (46, 11), (50, 11), (51, 10), (48, 7), (45, 4), (43, 1),
          (41, -2), (40, -5), (40, -9), (39, -13), (37, -17), (35, -20),
          (34, -24), (33, -27), (30, -31), (27, -33), (23, -34), (19, -35),
          (17, -33), (15, -29), (14, -24), (13, -19), (12, -15), (12, -10),
          (11, -5), (9, -1), (9, 4), (6, 5), (2, 6), (-3, 5), (-7, 4),
          (-11, 6), (-14, 8), (-16, 11), (-17, 14), (-17, 18), (-16, 22),
          (-15, 26), (-13, 29), (-10, 31), (-8, 33)]
MADAGASCAR = [(44, -16), (47, -15), (50, -16), (50, -19), (48, -22), (46, -25),
              (44, -24), (43, -21), (43, -18)]
# Eurasia: north coast eastward, Pacific coast southward, south coast
# westward. Med coast deliberately held ~2 deg north of Africa's so the
# channel reads; Italy boot + Greece are loops in the outline.
EURASIA = [(-9, 43), (-5, 44), (-2, 44), (-1, 46), (-3, 48), (-1, 49), (2, 51),
           (5, 53), (8, 54), (8, 57), (10, 58), (12, 56), (12, 54), (18, 54),
           (21, 55), (24, 58), (24, 60), (21, 61), (18, 63), (15, 65), (13, 66),
           (12, 68), (16, 69), (20, 70), (25, 71), (30, 70), (35, 68), (40, 67),
           (45, 68), (50, 69), (55, 69), (60, 69), (65, 69), (70, 71), (75, 72),
           (80, 73), (90, 74), (100, 75), (110, 74), (120, 73), (130, 72),
           (140, 72), (150, 71), (160, 70), (170, 67), (178, 65), (178, 63),
           (170, 62), (162, 60), (158, 56), (156, 52), (150, 50), (145, 45),
           (142, 42), (140, 40), (138, 38), (136, 35), (132, 33), (130, 32),
           (128, 31), (126, 33), (124, 35), (122, 38), (120, 40), (122, 38),
           (124, 36), (127, 35), (129, 33), (131, 32), (134, 30), (137, 28),
           (140, 26), (136, 24), (132, 22), (128, 20), (126, 18), (124, 16),
           (122, 14), (120, 12), (118, 10), (116, 8), (114, 6), (112, 4),
           (110, 2), (108, 1), (106, 2), (104, 4), (102, 6), (100, 8),
           (98, 10), (96, 13), (94, 16), (92, 18), (91, 21), (89, 22),
           (87, 21), (85, 19), (83, 17), (81, 14), (80, 11), (79, 8),
           (77, 8), (76, 10), (75, 14), (74, 18), (73, 20), (71, 21),
           (69, 22), (67, 24), (65, 25), (63, 25), (61, 25), (59, 25),
           (57, 26), (56, 26.5), (54, 26.5), (52, 26), (50, 27), (49, 29),
           (48, 30), (50, 30), (52, 29), (54, 28), (56, 27), (58, 25),
           (59, 24), (58, 22), (57, 19), (56, 17), (54, 16), (52, 15),
           (50, 14), (48, 14), (46, 13), (44, 12.5), (43, 12.5), (42, 14),
           (41, 16), (40, 18), (39, 21), (38, 24), (37, 26), (36, 28),
           (35, 29), (34, 31), (33, 31), (34, 33), (35, 35), (36, 36.5),
           (35, 37), (33, 37.5), (30, 38.5), (28, 40), (26, 40), (24, 40),
           (23, 39), (23, 38), (22, 39.5), (20, 41), (19, 42.5), (16, 44),
           (14, 45), (13, 45), (15, 44), (17, 42.5), (18.5, 41.5), (18, 40),
           (16.5, 39), (15.5, 37.8), (16, 39), (16, 40.5), (15, 42), (14, 44),
           (12.5, 45), (11, 44), (9, 43.5), (7, 42), (5, 41), (2, 39.5),
           (-2, 38), (-6, 37), (-9, 37.5)]
# Italy boot drawn separately on top so its shape survives smoothing.
ITALY = [(12, 45), (13.5, 44.5), (15.5, 43.5), (17.5, 42.5), (19, 41.5),
         (18.5, 40), (17.2, 39), (15.8, 37.6), (15.2, 38.6), (16, 40),
         (15.6, 41.5), (14.4, 43), (13, 44.2), (12, 44.8)]
GREECE = [(22.5, 40.5), (23.5, 40), (24.5, 39.5), (24, 38.5), (23, 37.6),
          (22, 37.8), (21.5, 39), (22, 40)]
SICILY = [(12.5, 37.8), (14, 37.5), (15.2, 37.2), (14.5, 36.7), (13, 36.8),
          (12.2, 37.2)]
SARDINIA = [(8.8, 41), (9.4, 40.5), (9.6, 39.5), (9, 38.9), (8.4, 39.5),
            (8.2, 40.3)]
CORSICA = [(8.6, 43), (9.2, 42.8), (9.4, 42), (9, 41.4), (8.5, 41.9),
           (8.4, 42.5)]
UK = [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51),
      (-2, 50)]
IRELAND = [(-10, 52), (-8, 55), (-6, 55), (-6, 52), (-8, 51)]
ICELAND = [(-22, 64), (-18, 63), (-14, 64), (-15, 66), (-20, 66), (-24, 65)]
JAPAN = [(130, 31), (132, 33), (134, 34), (136, 35), (138, 36), (140, 38),
         (141, 41), (143, 43), (145, 44), (142, 45), (140, 42), (139, 38),
         (137, 36), (135, 34), (133, 34), (131, 33)]
TAIWAN = [(120, 22), (121, 23), (122, 25), (121, 25), (120, 23)]
PHILIPPINES = [(120, 14), (121, 16), (122, 18), (122, 16), (121, 14),
               (120, 11), (121, 9), (122, 7), (123, 9), (124, 11), (122, 13),
               (121, 15)]
BORNEO = [(109, 1), (111, 3), (113, 5), (115, 6), (117, 7), (119, 5),
          (118, 2), (116, 0), (114, -2), (111, -3), (109, -1)]
SUMATRA = [(95, 5), (98, 3), (101, 0), (103, -2), (105, -4), (106, -5),
           (104, -3), (102, 0), (99, 2), (96, 4)]
JAVA = [(105, -6), (108, -7), (111, -7), (114, -8), (113, -7), (110, -6),
        (107, -6)]
NEWGUINEA = [(131, -1), (134, -2), (137, -3), (140, -4), (143, -5), (146, -6),
             (148, -8), (147, -9), (144, -8), (141, -7), (138, -6), (135, -4),
             (132, -2)]
AUSTRALIA = [(113, -22), (114, -28), (115, -32), (118, -35), (122, -34),
             (126, -32), (129, -32), (132, -32), (135, -35), (138, -35),
             (140, -38), (145, -38), (150, -37), (153, -32), (153, -27),
             (151, -24), (149, -20), (146, -19), (143, -15), (142, -11),
             (141, -13), (139, -15), (137, -17), (135, -15), (133, -12),
             (131, -12), (130, -13), (129, -15), (127, -14), (125, -14),
             (123, -17), (121, -20), (118, -20), (115, -21), (113, -22)]
TASMANIA = [(145, -41), (148, -42), (148, -43), (146, -43), (145, -42)]
NZ = [(167, -45), (170, -42), (173, -40), (175, -38), (177, -38), (176, -40),
      (174, -41), (172, -43), (169, -44)]
SRILANKA = [(80, 6), (81, 7), (82, 9), (81, 9), (80, 7)]

PINS = [(168, 818), (209, 804), (225, 833), (289, 830), (188, 812),
        (243, 821), (71, 824), (307, 902), (204, 847), (276, 810),
        (106, 863), (285, 852)]
MAP_LEGEND = ["01 Madrid \u00b7 02 Kyiv \u00b7 03 Hormuz \u00b7 04 Taipei",
              "05 Bologna \u00b7 06 Kunar \u00b7 07 Los Angeles \u00b7 08 Victoria",
              "09 W. Kordofan \u00b7 10 Inner Mongolia \u00b7 11 Ecuador \u00b7 12 Manila"]

def draw_map(d):
    d.text((16, 764), "WHERE IT HAPPENED", font=F(SANSB, 9), fill=NAVY)
    d.text((1008, 764), "13\u201346", font=F(SANSB, 9), fill=RED, anchor="ra")
    d.rectangle([16, 777, 342, 940], fill=SEA)
    # graticule (behind land), dashed 5/3
    for lon in (-180, -120, -60, 0, 60, 120, 180):
        x = project(lon, 0)[0]
        for y in range(777, 940, 8):
            d.line([x, y, x, min(y + 5, 940)], fill=GRAT, width=1)
    for lat in (60, 0, -60):
        y = project(0, lat)[1]
        for x in range(16, 342, 8):
            d.line([x, y, min(x + 5, 342), y], fill=GRAT, width=1)
    # continents (Chaikin x2; Eurasia x1 so the boot survives)
    for pts, rounds in ((NA, 2), (GREENLAND, 2), (SA, 2), (AFRICA, 2),
                        (MADAGASCAR, 2), (EURASIA, 1), (UK, 2), (IRELAND, 2),
                        (ICELAND, 2), (JAPAN, 2), (TAIWAN, 2),
                        (PHILIPPINES, 2), (BORNEO, 2), (SUMATRA, 2),
                        (JAVA, 2), (NEWGUINEA, 2), (AUSTRALIA, 2),
                        (TASMANIA, 2), (NZ, 2), (SRILANKA, 2)):
        p = chaikin(poly_ll(pts), rounds)
        d.polygon(p, fill=LAND, outline=COAST)
    # Italy boot + Greece + Med islands, drawn on top (land)
    for pts in (ITALY, GREECE, SICILY, SARDINIA, CORSICA):
        p = chaikin(poly_ll(pts), 1)
        d.polygon(p, fill=LAND, outline=COAST)
    # enclosed seas on top of land (kept small, flatter than v14's blobs)
    d.ellipse([project(30, 46)[0], project(30, 46)[1],
               project(40, 42)[0], project(40, 42)[1]], fill=SEA)  # Black Sea
    d.ellipse([project(48, 46)[0], project(48, 46)[1],
               project(53, 38)[0], project(53, 38)[1]], fill=SEA)  # Caspian
    d.polygon(poly_ll([(32, 28), (34, 24), (36, 20), (38, 16), (40, 13),
                       (43, 12), (42, 15), (40, 18), (37, 22), (35, 25),
                       (33, 28)]), fill=SEA)  # Red Sea
    d.polygon(poly_ll([(48, 30), (52, 29), (56, 26.5), (56, 25.5), (53, 26),
                       (50, 27.5), (48, 29)]), fill=SEA)  # Persian Gulf
    # pins: hollow rings, number inside
    nf = F(SANSB, 7)
    for i, (px, py) in enumerate(PINS, 1):
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=CREAM, outline=PINRED,
                  width=2)
        d.text((px, py), str(i), font=nf, fill=PINRED, anchor="mm")
    # legend rows
    lf = F(SANS, 9)
    for i, row in enumerate(MAP_LEGEND):
        d.text((16, 928 + 10 * i), row, font=lf, fill=NAVY)

# ---------------------------------------------------------------- ALSO
ALSO_L = [
    (13, "VICTORIA", "Coalition wins; Wilson, 36, to be premier."),
    (14, "MYANMAR", "Wedding-house strike kills 21; 60 dead in 3 days."),
    (15, "CYGNUS", "Cygnus XL lifts off on Falcon 9; arrives 1 Dec."),
    (16, "BONDI", "Bondi hero al-Ahmed gets the Cross of Valour."),
    (17, "LONDON", "Arsenal held 2-2 by Man City; VAR row."),
    (18, "TWICKENHAM", "France beat South Africa 40-34."),
    (19, "CRETE", "More than 1000 migrants rescued off Crete."),
    (20, "TIRANA", "Second day of anti-Rama clashes; 30 hurt."),
    (21, "ROME", "Pope\u2019s Advent appeal for peace."),
    (22, "ZAPORIZHZHIA", "Woman killed, girl of 14 saved in a strike."),
    (23, "ODESA", "One dies in a tower-block fire."),
    (24, "MOLDOVA", "Pro-Russian region elects an EU backer."),
    (25, "ASTANA", "Snap council vote; turnout 36.55%."),
    (26, "JERUSALEM", "Netanyahu\u2013Eisenkot: no deal."),
    (27, "GAZA", "Cabinet backs a pilot of stability force."),
    (28, "GAZA", "MSF funerals for two watchmen killed; toll 17."),
    (29, "JEDDAH", "Houthis claim strikes on Saudi Arabia."),
]
ALSO_R = [
    (30, "RIYADH", "Pakistan confirms troops for Saudi Arabia."),
    (31, "RIYADH", "Saudi defences stop Houthi missiles."),
    (32, "OPEC+", "Output talks: 2027 quotas wait until June."),
    (33, "DHAKA", "Two die in a lockdown."),
    (34, "CHESS", "Gukesh\u2013Sindarov: Game 4 drawn; Sindarov leads 3-2."),
    (35, "MANILA", "30 Filipinos found serving in the Russian army."),
    (36, "ECUADOR", "Votes for 5,749 local posts."),
    (37, "VENEZUELA", "13,000 play in a record marching band."),
    (38, "EL SALVADOR", "Bukele offers troops to fight Haiti gangs."),
    (39, "ARGENTINA", "Milei hails Spain\u2019s right."),
    (40, "WASHINGTON", "Trump calls S\u00e1nchez\u2019s loss \u201cgreat news\u201d."),
    (41, "LOS ANGELES", "Beach Boys Mike Love dies at 85."),
    (42, "CANADA", "With seven allies, urges a Palestinian vote."),
    (43, "GOMA", "Rebranded M23 steps up attacks."),
    (44, "USA", "Storms leave 5,280 flights late."),
    (45, "TEHRAN", "Khamenei orders a spy agency overhaul."),
    (46, "JUBA", "South Sudan extends voter sign-up."),
]

def draw_also(d):
    d.text((350, 764), "ALSO ON SUNDAY", font=F(SANSB, 9), fill=NAVY)
    bf = F(SERIFB, 10)
    rf = F(SERIF, 10)
    nf = F(SERIFB, 10)
    for col, items in ((352, ALSO_L), (666, ALSO_R)):
        for i, (n, place, text) in enumerate(items):
            y = 790 + 10 * i
            d.text((col, y), f"{n:02d}", font=nf, fill=RED)
            x1 = col + d.textlength(f"{n:02d}", font=nf) + 4
            d.text((x1, y), place, font=bf, fill=NAVY)
            x2 = x1 + d.textlength(place, font=bf) + 4
            d.text((x2, y), text, font=rf, fill=NAVY)

# ---------------------------------------------------------------- date check + footer
def draw_datecheck(d):
    d.rectangle([16, 968, 1008, 1005], outline=(165, 140, 60), width=2)
    d.text((24, 978), "DATE CHECK", font=F(SERIFB, 20), fill=(165, 140, 60))
    bf = F(SERIFB, 11)
    rf = F(SERIF, 11)
    lines = [
        ("REPORTED SUNDAY, HAPPENED SATURDAY:",
         "Taiwan vote \u00b7 Kunar blast \u00b7 LA quake \u00b7 Myanmar wedding strike \u00b7 Victoria election"),
        ("NOT 29 NOV:",
         "Thursday\u2019s Hormuz blasts (26 Nov) \u00b7 Thanksgiving parade (Thu 26 Nov)"),
        ("NOT YET:", "OPEC+ meets Mon 30 Nov \u00b7 Cygnus arrives Tue 1 Dec"),
    ]
    for i, (lead, rest) in enumerate(lines):
        y = 973 + 11 * i
        d.text((340, y), lead, font=bf, fill=NAVY)
        x1 = 340 + d.textlength(lead, font=bf) + 5
        d.text((x1, y), rest, font=rf, fill=NAVY)

def draw_footer(d):
    f = F(SANSB, 9)
    r = F(SANS, 9)
    segs = [("OFFICIAL", OFFGREEN, "from the body itself"),
            ("CONFIRMED", NAVY, "two independent sources"),
            ("REPORTED", GOLD, "one source or witness"),
            ("CLAIM", RED, "asserted, not verified")]
    x = 16
    for lab, col, rest in segs:
        d.text((x, 1009), lab, font=f, fill=col)
        x += d.textlength(lab, font=f) + 4
        d.text((x, 1009), "\u2014 " + rest, font=r, fill=GREY)
        x += d.textlength("\u2014 " + rest, font=r) + 26
    d.text((16, 1016),
           "Sources: Reuters \u00b7 AP \u00b7 AFP \u00b7 Al Jazeera \u00b7 NASA \u00b7 Focus Taiwan \u00b7 Dawn \u00b7 USGS \u00b7 CGTN \u00b7 Swissinfo \u00b7 Pajhwok \u00b7 ABC \u00b7 MSF \u00b7 FIDE. All times UTC. Every story is dated 29 November 2026 unless the DATE CHECK says otherwise.",
           font=F(SANS, 8), fill=GREY)

# ---------------------------------------------------------------- self-check
def self_check(im):
    warns = []
    # pins on land: sample 8 points on a r=9 circle around each pin centre;
    # >=3 land/coast samples means on land or near shore.
    mind = 999.0
    for i, (x1, y1) in enumerate(PINS):
        for x2, y2 in PINS[i + 1:]:
            mind = min(mind, math.hypot(x1 - x2, y1 - y2))
    onland = 0
    for (px, py) in PINS:
        hits = 0
        for k in range(8):
            a = k * math.pi / 4
            sx, sy = int(px + 9 * math.cos(a)), int(py + 9 * math.sin(a))
            if im.getpixel((sx, sy)) in (LAND, COAST):
                hits += 1
        if hits >= 3:
            onland += 1
    print(f"CHECK pins min dist {mind:.1f}px; pins on/near land {onland}/12")
    if mind < 14:
        warns.append(f"pin min dist {mind:.1f} < 14")
    if onland < 12:
        warns.append(f"only {onland}/12 pins on land")
    return warns

def main():
    im = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(im)
    draw_masthead(d)
    draw_seat_bar(d)
    scene_tanker(d, 343, 116, 659, 205)
    scene_kyiv(d, 670, 116, 1007, 205)
    for h in HEROES:
        draw_hero_text(d, h)
    for c in CARDS:
        draw_card(d, c)
    draw_numbar(d)
    draw_pills(d)
    draw_timeline(d)
    draw_map(d)
    draw_also(d)
    draw_datecheck(d)
    draw_footer(d)
    warns = self_check(im)
    for w in warns:
        print("WARN:", w)
    im.save("entry.png")

if __name__ == "__main__":
    main()
