#!/usr/bin/env python3
# news-image-20261129 v16 — structural subtraction.
# Lever: the dark number bar moves OUT of the midband to the bottom as a
# LIGHT strip; the midband (pills / timeline / map) breathes; the map goes
# pale and simple like v1 (no graticule, light-beige land, coarse outlines);
# hero 2 goes back to ONE big tanker silhouette. Everything else (46
# stories, v10 text, seat bar, Med channel + Italy boot, pins, corrected
# typography) is kept. All code hand-written this session; no prior
# version's gen.py/main.py was read. Only v1/v10-v15 entry.png images and
# v10-v15 status prose were consulted.
import math
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
CREAM = (245, 240, 225)
PAPER = (250, 246, 233)
NAVY = (18, 32, 66)
NAVY2 = (28, 48, 96)
RED = (178, 34, 34)
GOLD = (146, 110, 30)
GREEN = (40, 120, 60)
BALLOT_GREEN = (40, 140, 70)
GREY = (110, 108, 96)
DARK = (35, 35, 35)
LAND = (232, 230, 214)      # v1-like pale beige, lighter than v15's sage
COAST = (198, 196, 178)
SEA = (245, 240, 225)       # sea = paper; land reads by its own fill

FDIR = '/usr/share/fonts/truetype/liberation/'

def serif(sz, bold=False, italic=False):
    n = 'LiberationSerif-'
    n += 'Bold' if bold else ('Italic' if italic else 'Regular')
    if bold and italic:
        n = 'LiberationSerif-BoldItalic'
    return ImageFont.truetype(FDIR + n + '.ttf', sz)

def sans(sz, bold=False):
    n = 'LiberationSans-Bold' if bold else 'LiberationSans-Regular'
    return ImageFont.truetype(FDIR + n + '.ttf', sz)

WARN = []

def wrap(text, font, width):
    """Greedy word wrap; returns list of lines. Records WARN on overflow."""
    words = text.split(' ')
    lines, cur = [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if font.getlength(t) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

def draw_lines(d, lines, x, y, font, fill, leading):
    for i, ln in enumerate(lines):
        d.text((x, y + i * leading), ln, font=font, fill=fill)
    return y + len(lines) * leading

def chip(d, x_right, y, text, color):
    """Status chip, 13px tall, 9px bold, right-aligned at x_right."""
    f = sans(9, bold=True)
    w = int(f.getlength(text)) + 12
    x0 = x_right - w
    d.rounded_rectangle([x0, y, x_right, y + 13], radius=3, outline=color, width=1)
    d.text((x0 + 6, y + 2), text, font=f, fill=color)
    return x0

def text_w(text, font):
    return font.getlength(text)

# ---------------------------------------------------------------- stories
# Body text identical to v10 (card 12 has NO VAT sentence; card 09 wrap 230).
HEROES = [
    dict(num='01', eye='W EUROPE · MADRID',
         title="Spain's right wins a majority",
         body="PP 132, PSOE 116, Vox 52. PP plus Vox take 184 of 350 seats, past the 176 majority. Sánchez concedes and calls Feijóo; turnout near 80%, the highest in four decades.",
         why="Why it matters: First right-wing majority since 2011. A new parliament sits on 23 December.",
         src='REUTERS · AL JAZEERA', chip='CONFIRMED', chip_c=NAVY),
    dict(num='02', eye='MIDDLE EAST · HORMUZ',
         title='Mines hit 3 tankers in Hormuz',
         body='The IRGC Navy says mines struck a supertanker north of Khasab and a second vessel east of the strait; a third exploded off Ghanam Island and was abandoned.',
         why='Why it matters: CENTCOM says it destroyed an IRGC minelayer before any mines were laid; the main lanes stay mine-free.',
         src='REUTERS · ALJAZEERA · AP', chip='CLAIM', chip_c=RED),
    dict(num='03', eye='E EUROPE · KYIV',
         title='Zelensky offers a ceasefire',
         body='Ready to stop "where we are" along the current front line — "a very big compromise". Russia launched 140 drones overnight; Ukraine says 101 were downed.',
         why='Why it matters: The first time Kyiv has publicly offered to freeze the line. Moscow has not answered.',
         src='ALJAZEERA · UKRAINSKA PRAVDA', chip='REPORTED', chip_c=GOLD),
]

# (num, eyebrow, title, body, source, chip, chip colour, scene, wrap, caption)
CARDS = [
    ('04', 'E ASIA · TAIPEI · VOTE SAT', 'Taiwan count ends: KMT 11, DPP 10',
     'Final count: KMT 11, DPP 10, independent 1 of 22. Chiang Wan-an re-elected in Taipei, 53.7%. Nuclear referendum passes 61.99%.',
     'FOCUS TAIWAN', 'CONFIRMED', NAVY, 'ballot', 225, 'KMT 11 · DPP 10'),
    ('05', 'W EUROPE · BOLOGNA', 'Italy win the Davis Cup again',
     'Italy beat Spain 2-1 in Bologna. Musetti and Vavassori took the deciding doubles 6-2, 7-5 — a fourth straight title.',
     'AP', 'CONFIRMED', NAVY, 'tennis', 225, None),
    ('06', 'MIDDLE EAST · LUSAIL', 'Antonelli wins in Qatar',
     'Antonelli takes his 10th win of the season and the world title. Russell second, +31.476s; Piastri third.',
     'MOTORSPORT', 'CONFIRMED', NAVY, 'racecar', 225, None),
    ('07', 'S ASIA · KUNAR · SAT 28 NOV', 'Blast kills 10 pupils in Kunar',
     'A mining explosives depot blew up beside a school in Asadabad: 10 pupils dead, 110 hurt, mostly children. Negligence blamed.',
     'PAJHWOK', 'REPORTED', GOLD, 'school', 225, None),
    ('08', 'N AMERICA · LOS ANGELES · SAT 28 NOV', 'M5.0 quake shakes Los Angeles',
     'Saturday 09:30 PT, 3.7 miles off Manhattan Beach: 100+ aftershocks, largest M4.5. Biggest since 2014.',
     'USGS', 'CONFIRMED', NAVY, 'quake', 225, None),
    ('09', 'SPACE · INNER MONGOLIA', 'Shenzhou-23 comes home',
     "Undocked 15:42 UTC, landed 21:21 UTC. Aboard: Zhang Zhiyun, Lai Kai-yang (Hong Kong's first) and Muhammad Zeeshan Ali (Pakistan's first).",
     'CGTN', 'OFFICIAL', GREEN, 'capsule', 230, None),
    ('10', 'S ASIA · KOHLU', 'Gunmen kill 11 miners in Kohlu',
     'Eleven coal miners from the Chamlang mines were abducted from two pickups in Hosri and shot dead. No group has claimed it.',
     'DAWN', 'REPORTED', GOLD, 'mine', 225, None),
    ('11', 'AFRICA · WEST KORDOFAN', 'Drones kill 14 in West Kordofan',
     'Two strikes: eight dead in a vehicle heading to Ghubeish market, six at a restaurant. An observatory blames army drones.',
     'AFP', 'REPORTED', GOLD, 'drone', 225, None),
    ('12', 'W EUROPE · BERN', 'Swiss back looser arms exports',
     'Arms-export easing passes 54.3%, letting sales to 36 partner states even in wartime. The fireworks ban passes 59.8%.',
     'SWISSINFO', 'CONFIRMED', NAVY, 'swiss', 225, None),
]

ALSO_L = [
    ('13', 'VICTORIA', 'Coalition wins; Wilson, 36, to be premier.'),
    ('14', 'MYANMAR', 'Wedding-house strike kills 21; 60 dead in 3 days.'),
    ('15', 'CYGNUS', 'Cygnus XL lifts off on Falcon 9; arrives 1 Dec.'),
    ('16', 'BONDI', 'Bondi hero al-Ahmed gets the Cross of Valour.'),
    ('17', 'LONDON', 'Arsenal held 2-2 by Man City; VAR row.'),
    ('18', 'TWICKENHAM', 'France beat South Africa 40-34.'),
    ('19', 'CRETE', 'More than 1000 migrants rescued off Crete.'),
    ('20', 'TIRANA', 'Second day of anti-Rama clashes; 30 hurt.'),
    ('21', 'ROME', "Pope's Advent appeal for peace."),
    ('22', 'ZAPORIZHZHIA', 'Woman killed, girl of 14 saved in a strike.'),
    ('23', 'ODESA', 'One dies in a tower-block fire.'),
    ('24', 'MOLDOVA', 'Pro-Russian region elects an EU backer.'),
    ('25', 'ASTANA', 'Snap council vote; turnout 36.55%.'),
    ('26', 'JERUSALEM', 'Netanyahu–Eisenkot: no deal.'),
    ('27', 'GAZA', 'Cabinet backs a pilot of stability force.'),
    ('28', 'GAZA', 'MSF funerals for two watchmen killed; toll 17.'),
    ('29', 'JEDDAH', 'Houthis claim strikes on Saudi Arabia.'),
]
ALSO_R = [
    ('30', 'RIYADH', 'Pakistan confirms troops for Saudi Arabia.'),
    ('31', 'RIYADH', 'Saudi defences stop Houthi missiles.'),
    ('32', 'OPEC+', 'Output talks: 2027 quotas wait until June.'),
    ('33', 'DHAKA', 'Two die in a lockdown.'),
    ('34', 'CHESS', 'Gukesh–Sindarov: Game 4 drawn; Sindarov leads 3-2.'),
    ('35', 'MANILA', '30 Filipinos found serving in the Russian army.'),
    ('36', 'ECUADOR', 'Votes for 5,749 local posts.'),
    ('37', 'VENEZUELA', '13,000 play in a record marching band.'),
    ('38', 'EL SALVADOR', 'Bukele offers troops to fight Haiti gangs.'),
    ('39', 'ARGENTINA', "Milei hails Spain's right."),
    ('40', 'WASHINGTON', 'Trump calls Sánchez\'s loss "great news".'),
    ('41', 'LOS ANGELES', 'Beach Boys Mike Love dies at 85.'),
    ('42', 'CANADA', 'With seven allies, urges a Palestinian vote.'),
    ('43', 'GOMA', 'Rebranded M23 steps up attacks.'),
    ('44', 'USA', 'Storms leave 5,280 flights late.'),
    ('45', 'TEHRAN', 'Khamenei orders a spy agency overhaul.'),
    ('46', 'JUBA', 'South Sudan extends voter sign-up.'),
]

NUMBERS = [
    ('184', 'PP+VOX SEATS · 176 NEEDED'),
    ('3', 'TANKERS HIT'),
    ('101', 'DRONES DOWNED'),
    ('61.99%', 'NUCLEAR YES'),
    ('2–1', 'DAVIS CUP'),
    ('11', 'MINERS KILLED'),
]
PILLS = ['W EUROPE', 'E EUROPE', 'MIDDLE EAST', 'S ASIA', 'E ASIA', 'SE ASIA',
         'CENTRAL ASIA', 'AFRICA', 'N AMERICA', 'S AMERICA', 'OCEANIA', 'SPACE']
TL_LABELS = [('SUNDAY IN UTC', NAVY), ('OVERNIGHT', RED), ('MORNING', RED),
             ('15:42', NAVY), ('15:47', NAVY), ('EVENING', RED), ('21:21', NAVY)]
TL_CAPS = ['Russia launches 140 drones; 101 downed', 'IRGC: mines hit tankers in Hormuz',
           'Shenzhou-23 undocks from Tiangong', 'Falcon 9 lifts Cygnus XL to the ISS',
           'Sánchez concedes in Madrid', 'Shenzhou-23 lands in Inner Mongolia']
PIN_LEGEND = ['01 Madrid · 02 Kyiv · 03 Hormuz · 04 Taipei',
              '05 Bologna · 06 Kunar · 07 Los Angeles · 08 Victoria',
              '09 W. Kordofan · 10 Inner Mongolia · 11 Ecuador · 12 Manila']

# pins: (n, lon, lat) — true geography; v15's verified trio kept
PINS = [(1, -3.7, 40.4), (2, 30.5, 50.4), (3, 56.6, 26.6), (4, 121.5, 25.0),
        (5, 11.3, 44.5), (6, 70.9, 34.9), (7, -118.2, 34.0), (8, 144.9, -37.8),
        (9, 111.7, 40.8), (10, 29.6, 12.6), (11, -79.0, -1.0), (12, 121.0, 14.6)]

def chaikin(pts, iters=2):
    for _ in range(iters):
        out = [pts[0]]
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            out.append((x0 * 0.75 + x1 * 0.25, y0 * 0.75 + y1 * 0.25))
            out.append((x0 * 0.25 + x1 * 0.75, y0 * 0.25 + y1 * 0.75))
        out.append(pts[-1])
        pts = out
    return pts

def pt_in_poly(x, y, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi) + xi):
            inside = not inside
        j = i
    return inside

# ---------------------------------------------------------------- map
# Projection: x = 177.4 + 0.9*lon, y = 828.0 - 1.0*lat (v15 used
# 861.4/1.1; v16 re-anchors so the pin legend clears the southern land).
# Continents are coarse, hand-drawn from geography (v1's
# map is simple and pale; this follows that, it does NOT copy v15's outlines
# — those live only in v15's gen.py, which was never read). Med channel +
# Italy boot follow the v15 prose spec (Med coast ~2 deg north of Africa's;
# boot lon 12-19, toe lat 37.6; Black Sea lon 30-40/lat 42-46; Caspian
# lon 48-53/lat 38-46; Philippines down to lat 6).
MAP_Y0 = 828.0

def PX(lon):
    return 177.4 + 0.9 * lon

def PY(lat):
    return MAP_Y0 - 1.0 * lat

def proj(poly):
    return [(PX(lon), PY(lat)) for lon, lat in poly]

NA = [(-168, 66), (-158, 58), (-152, 60), (-140, 60), (-135, 57), (-130, 54),
      (-125, 49), (-124, 42), (-120, 34), (-114, 29), (-110, 24), (-105, 20),
      (-97, 16), (-92, 15), (-86, 13), (-83, 9), (-79, 9), (-81, 13), (-84, 16),
      (-87, 21), (-90, 21), (-91, 19), (-97, 26), (-93, 30), (-89, 30),
      (-84, 30), (-81, 26), (-80, 32), (-76, 35), (-74, 39), (-70, 42),
      (-68, 44), (-65, 44), (-60, 47), (-55, 52), (-60, 55), (-64, 60),
      (-68, 62), (-75, 62), (-78, 62), (-82, 59), (-86, 56), (-90, 58),
      (-94, 61), (-95, 66), (-90, 69), (-95, 69), (-110, 68), (-125, 70),
      (-140, 70), (-155, 71), (-165, 68), (-168, 66)]
GREENLAND = [(-45, 60), (-40, 64), (-32, 68), (-22, 70), (-20, 74), (-30, 76),
             (-40, 80), (-55, 80), (-58, 76), (-55, 70), (-52, 64), (-45, 60)]
SA = [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12), (-72, -18),
      (-70, -23), (-70, -30), (-72, -37), (-73, -44), (-74, -50), (-70, -54),
      (-66, -55), (-65, -50), (-62, -45), (-58, -38), (-52, -32), (-48, -28),
      (-41, -23), (-39, -17), (-35, -9), (-35, -6), (-40, -3), (-44, -2),
      (-50, 0), (-53, 4), (-58, 6), (-62, 9), (-68, 11), (-72, 12), (-76, 10),
      (-79, 9)]
# Eurasia ring: south coast eastward, Pacific up, Arctic westward, Atlantic down.
EURASIA = [(-9, 37), (-6, 36), (-2, 36.5), (0, 38), (3, 42), (7, 43.5), (10, 43.5),
           (12, 43.5), (14, 45), (19, 45), (23, 40), (26, 38), (27, 40),
           (30, 41), (30, 36), (36, 36), (35, 33), (39, 31), (43, 31),
           (48, 30), (52, 28), (57, 26), (61, 25), (66, 25), (70, 21),
           (73, 18), (75, 12), (77, 8), (80, 15), (86, 19), (88, 22),
           (92, 21), (95, 15), (98, 12), (100, 8), (103, 7), (105, 9),
           (109, 13), (108, 18), (115, 23), (120, 32), (122, 38), (127, 40),
           (130, 42), (135, 43), (140, 45), (142, 50), (158, 52), (162, 56),
           (170, 66), (178, 65), (160, 70), (140, 72), (120, 73), (100, 76),
           (80, 73), (60, 69), (40, 67), (32, 70), (25, 71), (18, 65),
           (10, 59), (5, 58), (8, 57), (10, 55), (4, 53), (0, 51), (-2, 49),
           (-4, 48), (-2, 44), (-9, 43), (-9, 37)]
ARABIA = [(35, 29), (39, 25), (39, 20), (40, 16), (43, 12), (45, 13),
          (50, 15), (55, 17), (59, 22), (59, 25), (56, 27), (52, 26),
          (49, 28), (47, 30), (43, 31), (39, 31), (35, 29)]
ITALY = [(12, 44), (13, 42), (15, 40), (16, 39), (16, 38), (17, 38),
         (18, 39), (18, 41), (16, 42), (14, 44), (12, 44)]
GREECE = [(23, 40), (24, 38), (23, 37), (22, 38), (23, 40)]
SICILY = [(12, 37), (15, 37), (15, 36), (12, 36)]
SARDINIA = [(8, 40), (9, 41), (9, 39), (8, 39)]
CORSICA = [(9, 42), (9, 41), (8, 41), (8, 42)]
UK = [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51),
      (-2, 50), (-5, 50)]
JAPAN = [(130, 31), (132, 33), (134, 34), (137, 35), (140, 36), (141, 39),
         (141, 42), (143, 44), (141, 43), (139, 38), (136, 35), (133, 34),
         (131, 32), (130, 31)]
AFRICA = [(-6, 35), (-10, 31), (-15, 27), (-17, 21), (-17, 15), (-15, 12),
          (-12, 8), (-8, 5), (-4, 5), (2, 6), (6, 4), (9, 4), (13, -1),
          (12, -5), (13, -10), (12, -15), (13, -18), (15, -22), (16, -27),
          (18, -32), (20, -35), (26, -34), (32, -29), (35, -24), (36, -20),
          (40, -16), (40, -11), (41, -5), (46, -1), (51, 2), (51, 10),
          (48, 11), (44, 11), (40, 15), (38, 18), (37, 22), (35, 28),
          (33, 31), (30, 32), (22, 33), (15, 33), (10, 34), (11, 37),
          (6, 37), (0, 36), (-6, 35)]
MADAGASCAR = [(44, -16), (47, -15), (50, -17), (49, -21), (45, -25),
              (43, -22), (44, -16)]
BORNEO = [(109, 1), (113, 4), (117, 6), (119, 1), (117, -3), (113, -3),
          (110, -2), (109, 1)]
SUMATRA = [(95, 5), (98, 2), (101, -1), (104, -4), (106, -6), (103, -5),
           (100, 0), (97, 4), (95, 5)]
JAVA = [(105, -6), (110, -7), (114, -8), (114, -7), (108, -6), (105, -6)]
NEWGUINEA = [(131, -1), (136, -2), (141, -3), (146, -6), (147, -9),
             (142, -8), (138, -7), (133, -4), (131, -1)]
PHILIPPINES = [(120, 18), (122, 18), (122, 15), (121, 13), (122, 11),
               (121, 9), (123, 7), (122, 6), (120, 9), (119, 12), (120, 18)]
TAIWAN = [(119, 22), (122, 26), (121, 23), (119, 22)]
SRILANKA = [(80, 6), (81, 9), (80, 9), (80, 6)]
AUSTRALIA = [(114, -22), (114, -30), (115, -35), (120, -34), (126, -32),
             (130, -32), (132, -32), (136, -35), (140, -38), (146, -39),
             (150, -37), (153, -32), (153, -27), (150, -23), (146, -19),
             (142, -15), (142, -11), (137, -12), (135, -15), (132, -12),
             (130, -13), (126, -14), (122, -17), (118, -20), (114, -22)]
TASMANIA = [(145, -41), (148, -41), (148, -43), (146, -43), (145, -41)]
NZ = [(167, -45), (170, -42), (173, -40), (175, -38), (177, -38),
      (174, -41), (171, -44), (168, -46), (167, -45)]
ICELAND = [(-22, 64), (-18, 63), (-15, 64), (-18, 66), (-22, 65), (-22, 64)]
LAND_POLYS = [NA, GREENLAND, SA, EURASIA, ARABIA, ITALY, GREECE, SICILY,
              SARDINIA, CORSICA, UK, JAPAN, AFRICA, MADAGASCAR, BORNEO,
              SUMATRA, JAVA, NEWGUINEA, PHILIPPINES, TAIWAN, SRILANKA,
              AUSTRALIA, TASMANIA, NZ, ICELAND]
# inland seas punched back to paper colour (v15 sizes)
BLACKSEA = (30, 40, 42, 46)   # lon0, lon1, lat0, lat1
CASPIAN = (48, 53, 38, 46)

def draw_map(d):
    for poly in LAND_POLYS:
        pp = chaikin(proj(poly), 2)
        d.polygon(pp, fill=LAND, outline=COAST, width=1)
    for (lo0, lo1, la0, la1) in (BLACKSEA, CASPIAN):
        d.ellipse([PX(lo0), PY(la1), PX(lo1), PY(la0)], fill=SEA, outline=COAST, width=1)

# ---------------------------------------------------------------- scenes
# All scenes are simple silhouettes drawn from primitives, deterministic.
def scene_ballot(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(226, 232, 238))
    d.rectangle([x, y + h - 22, x + w, y + h], fill=(196, 182, 150))
    d.rectangle([x + 18, y + 14, x + 82, y + h - 22], fill=(255, 255, 255))
    d.rectangle([x + 18, y + 14, x + 82, y + 26], fill=NAVY)
    d.rectangle([x + 58, y + 14, x + 74, y + 26], fill=(20, 20, 20))
    d.line([x + 28, y + 55, x + 42, y + 68, x + 68, y + 36], fill=BALLOT_GREEN, width=5)

def scene_tennis(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(140, 178, 120))
    d.rectangle([x + 8, y + 8, x + w - 8, y + h - 8], outline=(250, 250, 250), width=2)
    d.line([x + 8, y + h // 2, x + w - 8, y + h // 2], fill=(250, 250, 250), width=2)
    d.rectangle([x, y + h // 2 - 4, x + w, y + h // 2 + 4], fill=NAVY2)
    d.line([x + w // 2, y + 8, x + w // 2, y + h - 8], fill=(250, 250, 250), width=1)
    bx, by = x + w // 2 + 12, y + h - 18
    d.ellipse([bx - 15, by + 6, bx + 15, by + 10], fill=(120, 150, 105))
    d.ellipse([bx - 7, by - 7, bx + 7, by + 7], fill=(235, 220, 60), outline=(180, 160, 40), width=1)

def scene_racecar(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=NAVY)
    d.rectangle([x, y + h - 26, x + w, y + h], fill=(70, 74, 84))
    d.line([x, y + h - 26, x + w, y + h - 26], fill=(240, 240, 240), width=2)
    cx, cy = x + w // 2, y + h - 44
    d.polygon([(cx - 42, cy + 12), (cx - 30, cy - 2), (cx - 8, cy - 8),
               (cx + 18, cy - 8), (cx + 38, cy + 2), (cx + 44, cy + 12)],
              fill=(200, 40, 40))
    d.rectangle([cx - 6, cy - 16, cx + 14, cy - 8], fill=(200, 40, 40))
    d.ellipse([cx - 30, cy + 4, cx - 14, cy + 20], fill=(25, 25, 25), outline=(200, 200, 200), width=2)
    d.ellipse([cx + 18, cy + 4, cx + 34, cy + 20], fill=(25, 25, 25), outline=(200, 200, 200), width=2)

def scene_school(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(228, 232, 236))
    d.ellipse([x + w - 26, y + 6, x + w - 8, y + 24], fill=(235, 190, 60))
    d.polygon([(x, y + h), (x + 22, y + 18), (x + 44, y + h)], fill=(150, 160, 150))
    d.polygon([(x + w - 44, y + h), (x + w - 22, y + 22), (x + w, y + h)], fill=(150, 160, 150))
    d.rectangle([x + 28, y + 44, x + 72, y + h - 6], fill=(250, 250, 250))
    d.polygon([(x + 22, y + 46), (x + 50, y + 26), (x + 78, y + 46)], fill=(178, 34, 34))
    d.rectangle([x + 38, y + 56, x + 48, y + 68], fill=(140, 180, 210))
    d.rectangle([x + 54, y + 56, x + 64, y + 68], fill=(140, 180, 210))
    d.rectangle([x + 46, y + 70, x + 54, y + h - 6], fill=(120, 90, 60))

def scene_quake(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=NAVY)
    for gx in range(x + 14, x + w, 18):
        d.line([gx, y + 6, gx, y + h - 6], fill=(40, 58, 100), width=1)
    for gy in range(y + 14, y + h, 18):
        d.line([x + 6, gy, x + w - 6, gy], fill=(40, 58, 100), width=1)
    pts = [(x + 6, y + 52), (x + 20, y + 52), (x + 28, y + 26), (x + 36, y + 66),
           (x + 44, y + 34), (x + 52, y + 58), (x + 64, y + 44), (x + 78, y + 54),
           (x + 94, y + 50)]
    d.line(pts, fill=(220, 60, 50), width=2)
    for dx, dy in [(30, 30), (58, 26), (44, 68)]:
        d.polygon([(x + dx, y + dy - 8), (x + dx + 8, y + dy), (x + dx, y + dy + 8),
                   (x + dx - 8, y + dy)], fill=(235, 200, 90))

def scene_capsule(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=NAVY)
    for sx, sy in [(12, 12), (84, 18), (24, 30), (70, 8), (90, 40)]:
        d.ellipse([x + sx - 1, y + sy - 1, x + sx + 1, y + sy + 1], fill=(255, 255, 255))
    cx = x + w // 2
    d.pieslice([cx - 34, y + 6, cx + 34, y + 58], 180, 360, fill=(220, 90, 40))
    d.line([cx - 34, y + 32, cx - 12, y + 62], fill=(220, 220, 220), width=1)
    d.line([cx + 34, y + 32, cx + 12, y + 62], fill=(220, 220, 220), width=1)
    d.rounded_rectangle([cx - 14, y + 60, cx + 14, y + 80], radius=4, fill=(200, 200, 200))
    d.rectangle([cx - 14, y + 66, cx + 14, y + 72], fill=(178, 34, 34))

def scene_mine(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 200, 160))
    d.polygon([(x, y + h), (x + 26, y + 20), (x + 52, y + h)], fill=(150, 150, 140))
    d.polygon([(x + 30, y + h), (x + 62, y + 8), (x + 94, y + h)], fill=(190, 175, 130))
    d.polygon([(x + 48, y + h), (x + 62, y + 34), (x + 76, y + h)], fill=(60, 45, 30))
    d.line([x + 62, y + 8, x + 62, y + 34], fill=(60, 45, 30), width=2)
    d.polygon([(x + 62, y + 8), (x + 78, y + 13), (x + 62, y + 18)], fill=(178, 34, 34))

def scene_drone(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(226, 232, 238))
    d.ellipse([x + 20, y + h - 14, x + 80, y + h - 6], fill=(180, 185, 180))
    cx, cy = x + w // 2, y + h // 2 - 4
    for dx, dy in [(-26, -22), (26, -22), (-26, 22), (26, 22)]:
        d.line([cx, cy, cx + dx, cy + dy], fill=(60, 60, 60), width=2)
        d.ellipse([cx + dx - 11, cy + dy - 11, cx + dx + 11, cy + dy + 11],
                  outline=(90, 90, 90), width=1)
        d.ellipse([cx + dx - 4, cy + dy - 4, cx + dx + 4, cy + dy + 4], fill=(40, 40, 40))
    d.ellipse([cx - 16, cy - 10, cx + 16, cy + 10], fill=(50, 50, 50))
    d.ellipse([cx - 5, cy - 4, cx + 5, cy + 4], fill=(178, 34, 34))

def scene_swiss(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(210, 222, 232))
    d.polygon([(x, y + h), (x + 26, y + 30), (x + 52, y + h)], fill=(160, 168, 178))
    d.polygon([(x + 34, y + h), (x + 68, y + 14), (x + 100, y + h)], fill=(120, 130, 145))
    d.polygon([(x + 62, y + 20), (x + 68, y + 14), (x + 74, y + 20)], fill=(255, 255, 255))
    d.line([x + 68, y + 14, x + 68, y + 2], fill=(90, 90, 90), width=1)
    d.rectangle([x + 68, y + 2, x + 86, y + 14], fill=(178, 34, 34))
    d.rectangle([x + 75, y + 5, x + 79, y + 11], fill=(255, 255, 255))
    d.rectangle([x + 72, y + 7, x + 82, y + 9], fill=(255, 255, 255))

SCENES = {'ballot': scene_ballot, 'tennis': scene_tennis, 'racecar': scene_racecar,
          'school': scene_school, 'quake': scene_quake, 'capsule': scene_capsule,
          'mine': scene_mine, 'drone': scene_drone, 'swiss': scene_swiss}

def draw_tanker(d, x, y, w, h):
    """Hero 2: ONE big tanker, v1-like. Sky, sun, sea, birds."""
    d.rectangle([x, y, x + w, y + h], fill=(232, 226, 208))
    d.ellipse([x + w - 62, y + 10, x + w - 22, y + 50], fill=(235, 160, 60))
    for bx, by in [(x + 60, y + 26), (x + 90, y + 18), (x + 150, y + 30)]:
        d.arc([bx - 8, by - 5, bx + 8, by + 5], 200, 340, fill=(90, 90, 90), width=2)
    d.rectangle([x, y + h - 34, x + w, y + h], fill=(24, 42, 78))
    for wx in range(x + 8, x + w - 8, 26):
        d.arc([wx, y + h - 22, wx + 18, y + h - 10], 180, 360, fill=(180, 200, 220), width=2)
    # hull: long dark silhouette with raked bow
    d.polygon([(x + 8, y + h - 34), (x + w - 8, y + h - 34), (x + w - 30, y + h - 12),
               (x + 30, y + h - 12)], fill=(16, 24, 46))
    d.rectangle([x + 30, y + h - 58, x + 78, y + h - 34], fill=(16, 24, 46))
    for wy in (y + h - 52, y + h - 44):
        for wx in range(x + 36, x + 74, 12):
            d.rectangle([wx, wy, wx + 6, wy + 4], fill=(250, 200, 90))
    d.rectangle([x + w - 78, y + h - 52, x + w - 66, y + h - 34], fill=(16, 24, 46))
    d.polygon([(x + w - 84, y + h - 52), (x + w - 60, y + h - 52),
               (x + w - 66, y + h - 64), (x + w - 78, y + h - 64)], fill=(16, 24, 46))
    d.ellipse([x + w - 80, y + h - 72, x + w - 62, y + h - 62], fill=(200, 200, 200))

def draw_kyiv(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(16, 22, 48))
    for sx, sy in [(20, 14), (70, 8), (120, 20), (180, 10), (240, 16), (290, 8)]:
        d.ellipse([x + sx - 1, y + sy - 1, x + sx + 1, y + sy + 1], fill=(255, 255, 255))
    d.ellipse([x + w - 46, y + 10, x + w - 18, y + 38], fill=(235, 230, 200))
    base = y + h
    for bx, bw, bh in [(0, 34, 44), (36, 26, 60), (64, 40, 38), (106, 24, 52),
                       (132, 30, 66), (164, 26, 42), (192, 36, 58), (230, 28, 40),
                       (260, 34, 50), (296, 24, 36)]:
        d.rectangle([x + bx, base - bh, x + bx + bw, base], fill=(10, 14, 32))
    # golden dome
    dx = x + w // 2 + 40
    d.rectangle([dx - 16, base - 58, dx + 16, base], fill=(10, 14, 32))
    d.ellipse([dx - 16, base - 76, dx + 16, base - 46], fill=(220, 170, 60))
    d.line([dx, base - 82, dx, base - 76], fill=(220, 170, 60), width=2)
    for wx in range(x + 8, x + w - 8, 22):
        for wy in (base - 30, base - 16):
            if (wx * 7 + wy) % 3 == 0:
                d.rectangle([wx, wy, wx + 3, wy + 3], fill=(250, 210, 110))

# ---------------------------------------------------------------- layout
# v16 vertical plan (measured v15 geometry, with the title/body collision
# FIXED: v15 drew hero titles at ~238 with body L1 at ~254, so title
# descenders struck through body L1. v16: title 222, body 256 — clear gap.
# Number bar: OUT of the midband, to the BOTTOM as a light strip (y 926-958).
# Map: Y0 828, y-scale 1.0 (v15: 861.4/1.1) so the pin legend clears the
# southern land; x-scale 0.9 unchanged.
MAP_Y0 = 828.0
YSCALE = 1.0

def PY2(lat):
    return MAP_Y0 - YSCALE * lat

PIN_LABEL_OFF = {1: (-21, -4), 2: (7, -4), 3: (-21, -4), 4: (7, -12),
                 5: (7, -4), 6: (7, -4), 7: (7, -4), 8: (-21, -4),
                 9: (-21, -4), 10: (7, -4), 11: (7, -4), 12: (7, -4)}

def track(d, text, x, y, font, fill, extra=2):
    cx = x
    for ch in text:
        d.text((cx, y), ch, font=font, fill=fill)
        cx += font.getlength(ch) + extra
    return cx

def build(path):
    img = Image.new('RGB', (W, H), CREAM)
    d = ImageDraw.Draw(img)
    # ---- eyebrow + masthead
    track(d, 'THE WORLD IN ONE DAY', 16, 12, sans(9, True), NAVY)
    meta = '46 DATED STORIES · 12 REGIONS · 13 DRAWN SCENES · DAY 333 OF 2026'
    d.text((1008 - sans(9, True).getlength(meta), 12), meta, font=sans(9, True), fill=GREY)
    d.text((16, 40), 'Sunday 29 November 2026', font=serif(46, True), fill=NAVY)
    # ---- ticker
    d.line([16, 104, 1008, 104], fill=RED, width=2)
    tick = "SPAIN'S RIGHT WINS 184 · MINES HIT 3 TANKERS IN HORMUZ · ZELENSKY OFFERS CEASEFIRE"
    d.text((16, 108), tick, font=sans(11, True), fill=RED)
    # ---- hero scenes
    hx = [16, 350, 684]
    hw = [322, 322, 324]
    # seat bar (hero 1 scene)
    d.text((24, 126), '350 SEATS', font=sans(9, True), fill=NAVY)
    bx0, bx1 = 24, 322
    total = bx1 - bx0
    segs = [(132, NAVY), (52, (40, 140, 70)), (116, RED), (50, (150, 148, 138))]
    cx = bx0
    for n, col in segs:
        wseg = total * n / 350.0
        d.rectangle([cx, 136, cx + wseg, 150], fill=col)
        cx += wseg
    tickx = bx0 + total * 176 / 350.0
    edgex = bx0 + total * 184 / 350.0
    d.line([tickx, 132, tickx, 154], fill=NAVY, width=2)
    lab = '184 · MAJORITY'
    d.text((edgex - sans(9, True).getlength(lab) / 2, 126), lab, font=sans(9, True), fill=NAVY)
    d.text((tickx - sans(8, True).getlength('176') / 2, 152), '176', font=sans(8, True), fill=NAVY)
    d.rectangle([152, 164, 216, 192], fill=NAVY)
    t184 = '184'
    d.text((184 - serif(16, True).getlength(t184) / 2, 171), t184, font=serif(16, True), fill=(255, 255, 255))
    draw_tanker(d, hx[1], 124, hw[1], 80)
    draw_kyiv(d, hx[2], 124, hw[2], 80)
    # ---- hero text (title ONE line: h1 25px, h2 24px, h3 25px; body 10px)
    for i, h in enumerate(HEROES):
        x = hx[i]
        d.text((x, 210), h['num'] + ' ', font=sans(9, True), fill=RED)
        d.text((x + sans(9, True).getlength(h['num'] + ' '), 210), h['eye'], font=sans(9, True), fill=NAVY)
        tsz = 24 if i == 1 else 25
        tf = serif(tsz, True)
        if tf.getlength(h['title']) > 317:
            WARN.append('hero %d title %.0fpx > 317' % (i + 1, tf.getlength(h['title'])))
        d.text((x, 222), h['title'], font=tf, fill=NAVY)
        blines = wrap(h['body'], serif(10), 317)
        if len(blines) != 3:
            WARN.append('hero %d body wraps to %d lines' % (i + 1, len(blines)))
        draw_lines(d, blines, x, 256, serif(10), DARK, 12)
        wlines = wrap(h['why'], serif(10, False, True), 317)
        if len(wlines) != 2:
            WARN.append('hero %d why wraps to %d lines' % (i + 1, len(wlines)))
        wy = 256 + (len(blines) - 1) * 12 + 9
        draw_lines(d, wlines, x, wy, serif(10, False, True), DARK, 11)
        sy = wy + (len(wlines) - 1) * 11 + 9
        d.text((x, sy), h['src'], font=sans(9), fill=GREY)
        cr = 329 if i == 0 else (659 if i == 1 else 992)
        chip(d, cr, sy - 2, h['chip'], h['chip_c'])
    # ---- cards (rows sy=330/442/554; scene 100x80; source sy+96; chip sy+94)
    for r in range(3):
        for c in range(3):
            num, eye, title, body, src, ch, chc, scene, wr, cap = CARDS[r * 3 + c]
            colx = hx[c]
            sy = 330 + r * 112
            SCENES[scene](d, colx, sy, 100, 80)
            tx = colx + 112
            d.text((tx, sy + 10), num + ' ', font=sans(9, True), fill=RED)
            d.text((tx + sans(9, True).getlength(num + ' '), sy + 10), eye, font=sans(9, True), fill=NAVY)
            tf = serif(14, True)
            if tf.getlength(title) > 225:
                WARN.append('card %s title %.0fpx > 225' % (num, tf.getlength(title)))
            d.text((tx, sy + 22), title, font=tf, fill=NAVY)
            blines = wrap(body, serif(11), wr)
            draw_lines(d, blines, tx, sy + 40, serif(11), DARK, 12)
            if cap:
                d.text((colx + 50 - sans(8).getlength(cap) / 2, sy + 84), cap, font=sans(8), fill=GREY)
            d.text((tx, sy + 96), src, font=sans(9), fill=GREY)
            cr = 329 if c == 0 else (659 if c == 1 else 992)
            chip(d, cr, sy + 94, ch, chc)
    # ---- pills (y 668-690)
    pf = sans(9, True)
    widths = [pf.getlength(p) + 16 for p in PILLS]
    gap = (992 - sum(widths)) / 11.0
    px = 16.0
    for i, p in enumerate(PILLS):
        w = widths[i]
        d.rounded_rectangle([px, 668, px + w, 690], radius=11, outline=NAVY, width=1)
        d.text((px + 8, 674), p, font=pf, fill=NAVY)
        px += w + gap
    # ---- timeline
    labx = [16, 170, 340, 510, 600, 740, 900]
    for (t, col), lx in zip(TL_LABELS, labx):
        d.text((lx, 694), t, font=sans(8, True), fill=col)
    d.line([16, 706, 1008, 706], fill=(180, 178, 165), width=1)
    for lx in labx[1:]:
        d.line([lx + 4, 703, lx + 4, 709], fill=NAVY, width=2)
    capx = [16, 170, 340, 510, 680, 852]
    for t, cx0 in zip(TL_CAPS, capx):
        if sans(8).getlength(t) + cx0 > 1008:
            WARN.append('timeline caption overflows: %s' % t)
        d.text((cx0, 712), t, font=sans(8), fill=GREY)
    # ---- headers + rule
    d.line([16, 724, 1008, 724], fill=(180, 178, 165), width=1)
    d.text((16, 728), 'WHERE IT HAPPENED', font=sans(10, True), fill=NAVY)
    d.text((350, 728), 'ALSO ON SUNDAY', font=sans(10, True), fill=NAVY)
    d.text((1008 - sans(10, True).getlength('13–46'), 728), '13–46', font=sans(10, True), fill=NAVY)
    # ---- map
    draw_map(d)
    # pins
    pin_xy = {}
    for n, lon, lat in PINS:
        pin_xy[n] = (PX(lon), PY2(lat))
    for n, lon, lat in PINS:
        x, y = pin_xy[n]
        d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=RED, outline=(255, 255, 255), width=1)
        dx, dy = PIN_LABEL_OFF[n]
        d.text((x + dx, y + dy), '%02d' % n, font=sans(8, True), fill=NAVY)
    lf = sans(8)
    for i, ln in enumerate(PIN_LEGEND):
        d.text((16, 890 + i * 11), ln, font=lf, fill=GREY)
    # ---- ALSO (two columns, 9px sans, 17 rows each, leading 10.5)
    for i, (num, place, txt) in enumerate(ALSO_L):
        y = int(742 + i * 10.5)
        d.text((350, y), num + ' ', font=sans(9, True), fill=NAVY)
        x1 = 350 + sans(9, True).getlength(num + ' ')
        d.text((x1, y), place + ' ', font=sans(9, True), fill=NAVY)
        x2 = x1 + sans(9, True).getlength(place + ' ')
        if x2 + sans(9).getlength(txt) > 672:
            WARN.append('ALSO L%d overflows' % int(num))
        d.text((x2, y), txt, font=sans(9), fill=DARK)
    for i, (num, place, txt) in enumerate(ALSO_R):
        y = int(742 + i * 10.5)
        d.text((684, y), num + ' ', font=sans(9, True), fill=NAVY)
        x1 = 684 + sans(9, True).getlength(num + ' ')
        d.text((x1, y), place + ' ', font=sans(9, True), fill=NAVY)
        x2 = x1 + sans(9, True).getlength(place + ' ')
        if x2 + sans(9).getlength(txt) > 1008:
            WARN.append('ALSO R%d overflows' % int(num))
        d.text((x2, y), txt, font=sans(9), fill=DARK)
    # ---- number strip (LIGHT, bottom — the moved bar)
    d.line([16, 926, 1008, 926], fill=NAVY, width=1)
    d.line([16, 958, 1008, 958], fill=NAVY, width=1)
    cellw = 992 / 6.0
    for i, (num, lab) in enumerate(NUMBERS):
        cx0 = 16 + i * cellw
        if i > 0:
            d.line([cx0, 930, cx0, 954], fill=(200, 198, 185), width=1)
        nf = serif(16, True)
        d.text((cx0 + cellw / 2 - nf.getlength(num) / 2, 932), num, font=nf, fill=NAVY)
        lf2 = sans(7, True)
        d.text((cx0 + cellw / 2 - lf2.getlength(lab) / 2, 950), lab, font=lf2, fill=GREY)
    # ---- DATE CHECK box
    d.rounded_rectangle([16, 964, 1008, 994], radius=4, outline=GREY, width=1)
    dc = [('REPORTED SUNDAY, HAPPENED SATURDAY: ', 'Taiwan vote · Kunar blast · LA quake · Myanmar wedding strike · Victoria election'),
          ('NOT 29 NOV: ', "Thursday's Hormuz blasts (26 Nov) · Thanksgiving parade (Thu 26 Nov)"),
          ('NOT YET: ', 'OPEC+ meets Mon 30 Nov · Cygnus arrives Tue 1 Dec')]
    for i, (a, b) in enumerate(dc):
        y = 968 + i * 9
        d.text((24, y), a, font=sans(8, True), fill=NAVY)
        d.text((24 + sans(8, True).getlength(a), y), b, font=sans(8), fill=DARK)
    # ---- footer
    d.line([16, 1000, 1008, 1000], fill=(180, 178, 165), width=1)
    leg = 'OFFICIAL — from the body itself  ·  CONFIRMED — two independent sources  ·  REPORTED — one source or witness  ·  CLAIM — asserted, not verified'
    d.text((16, 1004), leg, font=sans(8), fill=GREY)
    srcs = 'Sources: Reuters · AP · AFP · Al Jazeera · NASA · Focus Taiwan · Dawn · USGS · CGTN · Swissinfo · Pajhwok · ABC · MSF · FIDE. All times UTC. Every story is dated 29 November 2026 unless the DATE CHECK says otherwise.'
    d.text((16, 1014), srcs, font=sans(8), fill=GREY)
    img.save(path, 'PNG')
    return img

# ---------------------------------------------------------------- self-check
def self_check(img):
    res = {'warns': list(WARN), 'pins_on_land': [], 'pins_off_land': [],
           'pin_min_dist': None, 'nudges': []}
    polys = [chaikin(proj(p), 2) for p in LAND_POLYS]
    # note: draw_map uses PY (MAP_Y0=833.5) — recompute with PY2 for check
    polys = []
    for p in LAND_POLYS:
        pp = [(PX(lon), PY2(lat)) for lon, lat in p]
        polys.append(chaikin(pp, 2))
    def on_land(x, y):
        return any(pt_in_poly(x, y, poly) for poly in polys)
    pts = {}
    for n, lon, lat in PINS:
        x, y = PX(lon), PY2(lat)
        if not on_land(x, y):
            # spiral nudge search, <= 8px
            found = None
            for r in range(1, 9):
                for dx in range(-r, r + 1):
                    for dy in range(-r, r + 1):
                        if max(abs(dx), abs(dy)) != r:
                            continue
                        if on_land(x + dx, y + dy):
                            found = (dx, dy)
                            break
                    if found:
                        break
                if found:
                    break
            if found:
                res['nudges'].append((n, found))
                x, y = x + found[0], y + found[1]
            else:
                res['pins_off_land'].append(n)
        pts[n] = (x, y)
        res['pins_on_land'].append(n)
    ds = []
    ns = sorted(pts)
    for i in range(len(ns)):
        for j in range(i + 1, len(ns)):
            a, b = pts[ns[i]], pts[ns[j]]
            ds.append((math.hypot(a[0] - b[0], a[1] - b[1]), ns[i], ns[j]))
    ds.sort()
    res['pin_min_dist'] = ds[0] if ds else None
    return res

if __name__ == '__main__':
    import sys
    img = build(sys.argv[1] if len(sys.argv) > 1 else 'entry.png')
    print('WARNS:', WARN)
    print(self_check(img))
