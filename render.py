#!/usr/bin/env python3
"""render.py — news-image-20261128 entry.

Code-renders a 1024x1024 newspaper front page summing up Saturday 28
November 2026 (UTC) from the verified research file. Python + PIL only, no
AI image generation. Deterministic: no randomness, no timestamps, no network.

Layout follows the winner spec + Leons 28 Nov quality correction: 40 stories
(NOT 50), big detailed lead scenes, THE DAY IN NUMBERS sidebar, prominent
red DATE CHECK box with a real left-out list + NOT YET, 10 regions, clean
readable layout. Every fact comes from research-20261128.md.

Revision 29 Nov (Leons feedback, phone): THE DAY IN NUMBERS is now a big
pale-yellow panel with 28pt figures, and WHERE IT HAPPENS is a taller map
with 22px pins and a darker land outline — both were too small to read on
a phone. Vertical budget reclaimed from header gaps, rule gaps, brief rows
(11->10px) and the DATE CHECK box so content still ends <= y=1000.

Overhaul 29 Nov (Leons: plntky #2, 27 Nov — "tulisanku buram, kualitas"):
Liberation fonts throughout (narrower than DejaVu, so bigger sizes fit);
region strip is now coloured chips (one colour per region, white bold text);
THE DAY IN NUMBERS is a dark NAVY vertical panel beside the cards with big
coloured figures; briefs use region-coloured round dots; card scenes use
bolder figures; a HOW SURE legend is added to the footer. Cards are 4 x 3
(wider, more readable) with the navy panel as the 5th column.

Card-tag revision 29 Nov (Leons: "judul 12 kartu kurang warna"): each card
now has a coloured "REGION · FIELD" category tag above its headline plus a
coloured verification pill (green CONFIRMED / blue REPORTED / orange CLAIM)
at the right of the tag row, plntky style; headlines are 12pt serif bold
and the source moves into the body in parens. Four bodies were trimmed a
few words (facts unchanged) so body + source still fits 2 lines.

Layout v2, 29 Nov evening (Leons: "harus bisa dibaca di HP tanpa zoom" —
plntky is readable unzoomed, ours was not): phone readability is the top
priority. A 1024px image on a ~400px phone screen scales down ~2.5x, so
10pt in the image is ~4pt on the phone — unreadable. v2 raises all key
fonts: card headlines 15pt serif bold, card bodies 12pt, numbers 24pt,
tags 10pt. THE DAY IN NUMBERS moves to the top-right corner, sharing the
leads row (leads ~74% + panel ~24%); lead scenes are rendered at reference
width and resized to fit the narrower leads. Cards go full width (4 x 3),
each with a region-colour top strip + bigger coloured tag. WHERE IT
HAPPENED shrinks to the bottom-right corner (~360x62 map + compact pin
list); DATE CHECK takes the wider left bottom. Lead decks are shortened
to one line at 12pt (facts unchanged — figures stay in body/numbers).
Content still ends y<=1000.
"""

import math

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (246, 241, 227)
INK = (25, 25, 25)
RED = (163, 29, 21)
BLUE = (39, 75, 115)
GREY = (96, 90, 78)
LIGHT = (233, 226, 208)
SEA = (186, 212, 228)
LAND = (232, 216, 178)
LAND_LINE = (110, 92, 65)
DATE_BG = (253, 237, 233)
GREEN = (31, 110, 60)
NAVY = (13, 27, 62)
NAVY_LINE = (32, 52, 96)
YELLOW = (255, 210, 0)
LGREEN = (110, 230, 130)
WHITE = (255, 255, 255)

FDIR = "/usr/share/fonts/truetype/liberation/"
SERIF = "LiberationSerif-Regular.ttf"
SERIF_B = "LiberationSerif-Bold.ttf"
SANS = "LiberationSans-Regular.ttf"
SANS_B = "LiberationSans-Bold.ttf"


def F(name, size):
    return ImageFont.truetype(FDIR + name, size)


def wrap(d, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=fnt) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(d, x, y, text, fnt, max_w, fill=INK, leading=None,
                  max_lines=None):
    lines = wrap(d, text, fnt, max_w)
    if max_lines is not None:
        lines = lines[:max_lines]
    lh = leading if leading is not None else int(fnt.size * 1.18)
    for ln in lines:
        d.text((x, y), ln, font=fnt, fill=fill)
        y += lh
    return y


def center(d, y, text, fnt, fill=INK, cx=W // 2):
    w = d.textlength(text, font=fnt)
    d.text((cx - w / 2, y), text, font=fnt, fill=fill)
    return y + fnt.size


def fit_font(d, text, name, start_size, max_w, min_size=7):
    size = start_size
    while size > min_size:
        fnt = F(name, size)
        if d.textlength(text, font=fnt) <= max_w:
            return fnt
        size -= 1
    return F(name, min_size)


def rule(d, y, x0=14, x1=W - 14, width=2, fill=INK):
    d.line([(x0, y), (x1, y)], fill=fill, width=width)


# ---------------------------------------------------------------- data ----
# All facts verbatim from research-20261128.md (Reuters/AP/AFP/BBC/Xinhua).

LEADS = [
    {
        "n": 1, "region": "South Asia", "tag": "CONFIRMED",
        "src": "AP / Reuters",
        "head": "SCHOOL BLAST KILLS 10",
        "deck": "Kunar school blast: 10 dead, 110 hurt",
        "body": "A blast beside a primary and secondary school in Andar Ser, "
                "Kunar, killed 10 people \u2014 mostly children \u2014 and hurt "
                "110. Cause: negligence at a mining firm\u2019s explosives "
                "depot beside the school.",
        "why": "An explosives depot beside a school \u2014 negligence killed "
               "children in class.",
    },
    {
        "n": 2, "region": "East & SE Asia", "tag": "CONFIRMED",
        "src": "AP / Reuters / CEC",
        "head": "TAIWAN VOTES, NUCLEAR WINS",
        "deck": "KMT 11, DPP 10; YES 7.43M to 4.56M",
        "body": "Taiwan voted for mayors in 22 cities as 33 Chinese "
                "warplanes circled the island. KMT kept Taipei, New Taipei "
                "and Taoyuan; DPP retook Taichung. Referendum No. 22 passed "
                "7,434,677 to 4,557,768.",
        "why": "KMT\u2019s edge shrank 14\u20135 to 11\u201310; the nuclear vote "
               "changes Taiwan\u2019s energy future.",
    },
    {
        "n": 3, "region": "Oceania", "tag": "CONFIRMED",
        "src": "ABC / Reuters",
        "head": "VICTORIA TURNS BLUE",
        "deck": "Liberals end 12 years of Labor",
        "body": "The Liberal/National coalition won a majority in "
                "Victoria\u2019s 88-seat house. Jess Wilson, 36, becomes the "
                "51st premier \u2014 the first woman directly elected. "
                "Premier Ben Carroll conceded and may lose his seat.",
        "why": "Not just a change of government \u2014 a generational "
               "electoral collapse in one night.",
    },
]

CARDS = [
    {
        "n": 4, "scene": "bag", "tag": "CONFIRMED", "src": "Reuters / Adobe",
        "head": "Black Friday online $13.1B, a record",
        "body": "US online +11.1% YoY, beats $12.9B forecast; AI +100%.",
    },
    {
        "n": 5, "scene": "drone", "tag": "CLAIM", "src": "Reuters",
        "head": "Russia claims 1,246 drones downed; Kyiv offers truce",
        "body": "Moscow\u2019s biggest claim yet, unverified. Kyiv: 162 "
                "launched, 141 downed.",
    },
    {
        "n": 6, "scene": "missile", "tag": "CONFIRMED", "src": "AFP / Reuters",
        "head": "Riyadh\u2013Sanaa: capitals trade fire, 2nd time in 4 days",
        "body": "Saudi intercepts Houthi missile to Riyadh; Sanaa strikes "
                "hurt 13\u201315.",
    },
    {
        "n": 7, "scene": "plane", "tag": "CONFIRMED", "src": "AFP / BBC",
        "head": "Airstrike on Myanmar wedding: 21 killed",
        "body": "Jets bombed a wedding site in Moe Bye: 21 dead incl. 5 "
                "children, 40+ hurt.",
    },
    {
        "n": 8, "scene": "handshake", "tag": "CONFIRMED", "src": "Reuters",
        "head": "Netanyahu offers Eisenkot the premiership first",
        "body": "Rotation unity govt; bloc 48 seats, needs 61; deadline "
                "6 Dec.",
    },
    {
        "n": 9, "scene": "aid", "tag": "CONFIRMED", "src": "Reuters / MSF",
        "head": "Israeli drone strike kills 2 MSF staff in Gaza",
        "body": "Unarmed guards at Gaza clinic; 17 MSF staff killed since "
                "Oct 2023.",
    },
    {
        "n": 10, "scene": "protest", "tag": "CONFIRMED", "src": "Reuters / AP",
        "head": "Albanian student protests turn violent on Independence Day",
        "body": "Thousands march in Tirana; 30 hurt, police use water "
                "cannon, tear gas.",
    },
    {
        "n": 11, "scene": "oil", "tag": "CONFIRMED", "src": "Reuters / AFP",
        "head": "ITLOS rejects Argentina bid over Falklands oil",
        "body": "Tribunal votes 18\u20133; Sea Lion field holds ~1.7B barrels.",
    },
    {
        "n": 12, "scene": "chess", "tag": "CONFIRMED", "src": "Chess.com",
        "head": "Gukesh\u2013Sindarov Game 4 drawn, 2\u20132",
        "body": "34 moves in Geneva; 10 games left. Gukesh\u2019s 5.Be2 "
                "near-novelty.",
    },
    {
        "n": 13, "scene": "football", "tag": "CONFIRMED", "src": "Reuters",
        "head": "Man Utd 0\u20134 Brentford: Pochettino humiliated at home",
        "body": "Brentford\u2019s first win at Old Trafford in 89 years; "
                "Utd 19th, 8 points.",
    },
    {
        "n": 14, "scene": "parade", "tag": "CONFIRMED", "src": "AP / NBC",
        "head": "Macy\u2019s 100th parade finally marches",
        "body": "First time in 100 years off Thanksgiving; a nor\u2019easter "
                "forced the delay.",
    },
    {
        "n": 15, "scene": "parliament2", "tag": "CONFIRMED",
        "src": "Daily Jagran",
        "head": "India: Lok Sabha 543 \u2192 816 seats",
        "body": "New delimitation map; bill enters parliament Mon 30 Nov.",
    },
]

# (number, text, badge, source) — badge: C confirmed, R reported, CL claim.
BRIEFS = [
    (16, "Spain votes tomorrow; last polls put PP+Vox above 176", "C", "Reuters"),
    (17, "Algeria local polls: 24.2M voters, ~21.9% turnout by 16:00", "C", "APS"),
    (18, "Cargo ship hijacked off Yemen, 64 nm off Balhaf", "C", "Reuters/UKMTO"),
    (19, "Thanksgiving storm: <200,000 still without power Sat", "C", "PowerOutage.us"),
    (20, "India beat China 3\u20131, record 4th women\u2019s Asian hockey title", "C", "AHF"),
    (21, "Delhi air very poor, stations above 400 AQI", "C", "RealFeed"),
    (22, "Seoul watches possible Kim Jong Un visit to China", "R", "CNA"),
    (23, "US report: China used AI personas in Taiwan election", "R", "US report"),
    (24, "Broncos lose 27\u20135 in Pittsburgh", "C", "AP"),
    (25, "Leeds 3\u20130 Coventry; Ipswich 2\u20132 Aston Villa", "C", "PL"),
    (26, "Canada wins women\u2019s 3,000m short-track relay gold", "C", "ISU"),
    (27, "AU, IGAD, UN launch joint task force for South Sudan", "C", "Juba Global"),
    (28, "Mourners\u2019 boat capsizes in Bayelsa, Nigeria: \u226524 dead", "C", "NEMA"),
    (29, "Somalia airstrike kills 2 senior Al-Shabaab commanders", "C", "Horseed"),
    (30, "South Sudan extends voter registration", "C", "Eye Radio"),
    (31, "Burundi bars opposition leader Rwasa from 2027 race", "C", "Radio Gen."),
    (32, "Morocco king calls for rain prayers amid historic drought", "R", "Daily Plug"),
    (33, "UN rapporteur Albanese freed, leaves Costa Rica", "C", "WH News"),
    (34, "Brazil slams new US tariff proposal \u201cunacceptable\u201d", "C", "Al Jazeera"),
    (35, "U-17 World Cup: Chile 4\u20132 Algeria; Brazil, Mexico win", "C", "Al Jazeera"),
    (36, "Cartagena supermarket hostage-taking: \u226530 hostages", "R", "WH News"),
    (37, "Tata Sons files caveat ahead of Mon board meet", "C", "Indian Express"),
    (38, "Pentagon: systems secure after Cloud One hack report", "C", "AP"),
    (39, "EPA: first test after Iowa blast shows no contamination rise", "C", "AP"),
    (40, "Modi: clear hurdles to women\u2019s reservation bill", "C", "Hindu BusinessLine"),
]

NUMBERS = [
    ("10", "dead in Kunar school blast"),
    ("1,246", "drones Russia claims downed"),
    ("$13.1B", "Black Friday online sales"),
    ("21", "dead in Myanmar wedding strike"),
    ("18\u20133", "ITLOS rejects Argentina bid"),
    ("7,434,677", "YES votes, Taiwan nuclear vote"),
]

TIMELINE = [
    ("~03:20", "Saudi downs Houthi cruise missile to Riyadh"),
    ("05:30", "Kunar school blast, 10 dead"),
    ("06:30", "Gunmen board cargo ship off Yemen"),
    ("07:00", "Algeria local polls open"),
    ("08:00", "Taiwan polls close; count begins"),
    ("13:30", "100th Macy\u2019s parade starts, Manhattan"),
    ("15:48", "Black Friday online $13.1B (Adobe)"),
    ("20:54", "AFP: Myanmar wedding strike, ~20 dead"),
]

FIELD_STRIP = ("18 FIELDS \u2014 War 4 \u00b7 Politics 7 \u00b7 Sport 7 \u00b7 "
               "Elections 3 \u00b7 Diplomacy 3 \u00b7 Disaster 2 \u00b7 "
               "Security 2 \u00b7 Environment 2 \u00b7 Markets 1 \u00b7 "
               "Justice 1 \u00b7 Culture 1 \u00b7 Weather 1 \u00b7 Tech 1 \u00b7 "
               "Business 1 \u00b7 Trade 1 \u00b7 Cyber 1 \u00b7 Religion 1 \u00b7 "
               "Crime 1")

# Map pins: (number, lon, lat, display-x nudge, display-y nudge, place)
PINS = [
    (1, 71.0, 34.9, -12, -8, "Kunar"),
    (2, 121.6, 25.0, 6, 0, "Taipei"),
    (3, 145.0, -37.8, -8, -4, "Melbourne"),
    (4, -87.6, 41.9, -12, -6, "Chicago"),
    (5, 37.6, 55.8, 4, -6, "Moscow"),
    (6, 46.7, 24.6, 0, 6, "Riyadh"),
    (7, 97.0, 19.5, 0, 0, "Moe Bye"),
    (8, 35.2, 31.8, 8, -10, "Jerusalem"),
    (9, 34.5, 31.5, -20, 16, "Gaza City"),
    (10, 19.8, 41.3, -6, 4, "Tirana"),
    (11, 10.0, 53.6, 0, -8, "Hamburg"),
    (12, 6.1, 46.2, -6, 10, "Geneva"),
    (13, -2.3, 53.5, -14, -10, "Manchester"),
    (14, -74.0, 40.7, 10, 8, "New York"),
    (15, 77.2, 28.6, 12, 10, "New Delhi"),
]

# Rough continent outlines in (lon, lat); equirectangular, good enough for
# a newspaper locator map.
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66),
     (-80, 73), (-65, 62), (-55, 52), (-60, 47), (-70, 42), (-75, 35),
     (-80, 26), (-84, 30), (-90, 21), (-97, 16), (-94, 17), (-105, 20),
     (-110, 23), (-117, 32), (-125, 40), (-124, 48), (-135, 58),
     (-155, 58), (-165, 60), (-168, 66)],
    # South America
    [(-80, 9), (-75, 11), (-62, 10), (-52, 5), (-50, 0), (-44, -3),
     (-35, -8), (-40, -20), (-48, -28), (-58, -38), (-65, -45),
     (-68, -52), (-70, -55), (-73, -50), (-73, -37), (-70, -20),
     (-77, -12), (-80, -5), (-80, 9)],
    # Europe
    [(-10, 36), (-9, 43), (-2, 48), (-4, 50), (0, 51), (3, 53), (8, 57),
     (10, 59), (5, 60), (5, 62), (12, 65), (18, 69), (25, 71), (30, 70),
     (40, 68), (45, 66), (40, 60), (35, 55), (30, 50), (28, 45), (23, 40),
     (26, 38), (22, 37), (19, 42), (12, 44), (8, 44), (3, 43), (-2, 37),
     (-6, 36), (-10, 36)],
    # Africa
    [(-6, 35), (0, 36), (10, 37), (11, 34), (20, 32), (30, 31), (32, 31),
     (35, 28), (37, 22), (39, 18), (43, 12), (48, 11), (51, 10), (44, 0),
     (40, -10), (35, -18), (32, -26), (28, -33), (20, -35), (16, -28),
     (12, -18), (9, -1), (9, 4), (-8, 5), (-13, 8), (-17, 15), (-17, 21),
     (-15, 27), (-10, 31), (-6, 35)],
    # Asia (incl. Middle East)
    [(40, 36), (43, 38), (48, 38), (50, 40), (55, 42), (60, 44), (65, 45),
     (70, 45), (75, 45), (80, 50), (85, 55), (90, 60), (95, 65), (100, 68),
     (110, 70), (120, 72), (130, 72), (140, 72), (150, 70), (160, 70),
     (170, 66), (178, 65), (170, 60), (162, 55), (158, 50), (150, 45),
     (142, 40), (140, 35), (135, 33), (130, 30), (127, 35), (122, 38),
     (120, 32), (118, 25), (112, 22), (108, 18), (105, 10), (103, 7),
     (100, 8), (98, 12), (95, 16), (92, 21), (90, 22), (88, 22), (85, 20),
     (80, 15), (77, 8), (75, 12), (72, 20), (68, 22), (65, 25), (60, 25),
     (57, 26), (54, 27), (50, 29), (48, 30), (45, 32), (42, 35), (40, 36)],
    # Australia
    [(113, -22), (114, -30), (115, -35), (120, -34), (124, -33),
     (129, -32), (132, -32), (135, -35), (138, -35), (140, -38),
     (145, -38), (150, -37), (153, -32), (153, -27), (150, -23),
     (146, -19), (142, -11), (140, -17), (136, -15), (132, -12),
     (130, -13), (126, -14), (122, -17), (118, -20), (113, -22)],
    # New Zealand
    [(167, -45), (170, -43), (173, -41), (175, -38), (177, -38),
     (175, -40), (172, -43), (167, -45)],
    # Japan
    [(130, 31), (133, 34), (137, 35), (140, 38), (141, 41), (143, 43),
     (141, 45), (140, 42), (138, 37), (135, 34), (132, 33), (130, 31)],
    # UK
    [(-5, 50), (-3, 53), (-5, 56), (-2, 58), (0, 53), (1, 51), (-3, 50),
     (-5, 50)],
    # Indonesia (schematic)
    [(95, 5), (105, 6), (115, -2), (125, -1), (135, -3), (140, -8),
     (130, -8), (120, -10), (110, -7), (100, -2), (95, 5)],
]

# ------------------------------------------------------------- scenes -----
# Each lead scene is drawn with flat PIL shapes, >= 5 elements.

def scene_lead1(d, x, y, w, h):
    """Kunar school blast: school building, explosion burst, rubble, rescue.
    h = 104."""
    d.rectangle([x, y, x + w, y + h], fill=(226, 222, 210))
    # sky + distant hills
    d.rectangle([x, y, x + w, y + 52], fill=(203, 222, 231))
    d.polygon([(x, y + 52), (x + 90, y + 18), (x + 180, y + 52)],
              fill=(170, 180, 160))
    d.polygon([(x + 120, y + 52), (x + 220, y + 24), (x + w, y + 52)],
              fill=(160, 172, 150))
    # school building: long low block, flat roof, windows, door, sign
    bx, by = x + 16, y + 52
    d.rectangle([bx, by, bx + 210, by + 34], fill=(232, 214, 170))
    d.rectangle([bx - 4, by - 6, bx + 214, by], fill=(120, 90, 60))
    for i in range(5):
        wx = bx + 12 + i * 40
        d.rectangle([wx, by + 8, wx + 22, by + 24], fill=(60, 70, 90))
        d.line([(wx + 11, by + 8), (wx + 11, by + 24)], fill=(232, 214, 170),
               width=1)
    d.rectangle([bx + 176, by + 10, bx + 196, by + 34], fill=(90, 60, 40))
    d.rectangle([bx + 60, by - 18, bx + 150, by - 6], fill=(255, 255, 255),
                outline=INK)
    d.text((bx + 66, by - 16), "SCHOOL", font=F(SANS_B, 9), fill=RED)
    # flag pole + flag
    d.line([(bx + 216, by - 26), (bx + 216, by)], fill=INK, width=2)
    d.polygon([(bx + 216, by - 26), (bx + 236, by - 21), (bx + 216, by - 16)],
              fill=(163, 29, 21))
    # explosion burst at the depot (right of the school)
    ex, ey = x + w - 52, y + 66
    for ang in range(0, 360, 30):
        dx = math.cos(math.radians(ang)) * 20
        dy = math.sin(math.radians(ang)) * 20
        d.line([(ex, ey), (ex + dx, ey + dy)], fill=(255, 140, 30), width=4)
    d.ellipse([ex - 12, ey - 12, ex + 12, ey + 12], fill=(255, 200, 60))
    d.ellipse([ex - 5, ey - 5, ex + 5, ey + 5], fill=(255, 255, 255))
    # smoke puffs rising
    for sx, sy, r in ((ex - 26, y + 34, 12), (ex - 8, y + 22, 14),
                      (ex + 12, y + 34, 11)):
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(120, 120, 120))
    # rubble: broken wall blocks at the base
    for rx, ry, rw, rh in ((bx + 8, by + 34, 26, 10), (bx + 40, by + 34, 20, 8),
                           (bx + 66, by + 34, 30, 12), (bx + 100, by + 34, 18, 9)):
        d.rectangle([rx, ry, rx + rw, ry + rh], fill=(150, 140, 120),
                    outline=GREY)
    # scattered books / bags (small coloured squares)
    for px, py, c in ((bx + 20, by + 48, RED), (bx + 48, by + 50, BLUE),
                      (bx + 84, by + 47, GREEN), (bx + 120, by + 49, RED)):
        d.rectangle([px, py, px + 8, py + 6], fill=c)
    # rescue: white ambulance with red cross, bottom-left
    ax, ay = x + 10, y + h - 22
    d.rectangle([ax, ay, ax + 46, ay + 16], fill=(255, 255, 255),
                outline=INK)
    d.rectangle([ax + 32, ay, ax + 46, ay + 6], fill=(255, 255, 255),
                outline=INK)
    d.rectangle([ax + 18, ay + 4, ax + 26, ay + 12], fill=RED)
    d.rectangle([ax + 21, ay + 1, ax + 23, ay + 15], fill=RED)
    d.ellipse([ax + 6, ay + 13, ax + 12, ay + 19], fill=INK)
    d.ellipse([ax + 32, ay + 13, ax + 38, ay + 19], fill=INK)
    # tag
    d.rectangle([x + w - 132, y + h - 22, x + w - 8, y + h - 4], fill=INK)
    d.text((x + w - 127, y + h - 19), "10 DEAD \u00b7 110 HURT",
           font=F(SANS_B, 9), fill=(255, 255, 255))


def scene_lead2(d, x, y, w, h):
    """Taiwan votes + nuclear: ballot box, cooling tower, YES tally. h = 104."""
    d.rectangle([x, y, x + w, y + h], fill=(222, 230, 240))
    # sky + sun
    d.ellipse([x + w - 48, y + 8, x + w - 20, y + 36], fill=(240, 200, 90))
    for cx in (x + 16, x + 58):
        d.ellipse([cx, y + 12, cx + 38, y + 23], fill=(255, 255, 255))
    # ballot box (left) + ballot going in + checkmark
    bx, by = x + 14, y + 44
    d.rectangle([bx, by, bx + 66, by + 40], fill=(39, 75, 115))
    d.rectangle([bx + 6, by - 6, bx + 60, by], fill=(25, 50, 85))
    d.line([(bx + 24, by - 6), (bx + 42, by - 6)], fill=(255, 255, 255),
           width=2)
    d.polygon([(bx + 26, by - 30), (bx + 44, by - 30), (bx + 42, by - 6),
               (bx + 28, by - 6)], fill=(255, 255, 255), outline=INK)
    d.line([(bx + 30, by - 24), (bx + 35, by - 18), (bx + 42, by - 28)],
           fill=GREEN, width=3)
    d.text((bx + 2, by + 42), "BALLOT", font=F(SANS_B, 9), fill=INK)
    # cooling tower (centre-right) + steam + atom symbol
    tx = x + 116
    d.polygon([(tx, y + 34), (tx + 14, y + 34), (tx + 10, y + 84),
               (tx + 4, y + 84)], fill=(200, 205, 210), outline=GREY)
    d.rectangle([tx - 4, y + 30, tx + 18, y + 36], fill=(180, 185, 190),
                outline=GREY)
    for sx, sy, r in ((tx + 2, y + 20, 7), (tx + 12, y + 14, 9),
                      (tx + 5, y + 8, 6)):
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(255, 255, 255))
    # atom symbol on the tower
    ax, ay = tx + 7, y + 56
    for ang in (0, 60, 120):
        a = math.radians(ang)
        d.ellipse([ax - 10, ay - 4, ax + 10, ay + 4], outline=RED, width=2)
    d.ellipse([ax - 2, ay - 2, ax + 2, ay + 2], fill=RED)
    # YES tally box (right) + NO line
    rx = x + w - 118
    d.rectangle([rx, y + 44, x + w - 10, y + 70], fill=GREEN)
    d.text((rx + 6, y + 47), "YES 7,434,677", font=F(SANS_B, 11),
           fill=(255, 255, 255))
    d.text((rx + 6, y + 72), "NO 4,557,768", font=F(SANS, 9), fill=INK)
    # KMT/DPP seat line
    d.rectangle([x + 14, y + 88, x + 120, y + 100], fill=INK)
    d.text((x + 19, y + 90), "KMT 11 \u00b7 DPP 10", font=F(SANS_B, 9),
           fill=(255, 255, 255))
    # small voters queue (three heads)
    for i, vx in enumerate((x + 140, x + 158, x + 176)):
        d.ellipse([vx, y + 88, vx + 12, y + 100], fill=(200, 150, 100))
        d.rectangle([vx - 1, y + 100, vx + 13, y + 104], fill=BLUE)
    d.text((x + 196, y + 90), "22 CITIES", font=F(SANS_B, 8), fill=INK)


def scene_lead3(d, x, y, w, h):
    """Victoria landslide: parliament, blue wave, crumbling red seats.
    h = 104."""
    d.rectangle([x, y, x + w, y + h], fill=(222, 232, 238))
    # sky + sun
    d.ellipse([x + 18, y + 8, x + 44, y + 34], fill=(240, 200, 90))
    for cx in (x + 70, x + 120):
        d.ellipse([cx, y + 12, cx + 36, y + 22], fill=(255, 255, 255))
    # parliament building: base + columns + dome
    px, py = x + 30, y + 46
    d.rectangle([px, py + 20, px + 150, py + 44], fill=(240, 238, 230),
                outline=GREY)
    for i in range(6):
        cx = px + 14 + i * 24
        d.rectangle([cx, py + 2, cx + 10, py + 20], fill=(255, 255, 255),
                    outline=GREY)
    d.rectangle([px - 6, py - 2, px + 156, py + 2], fill=(200, 195, 185))
    d.polygon([(px + 55, py - 2), (px + 75, py - 20), (px + 95, py - 2)],
              fill=(200, 195, 185))
    d.ellipse([px + 68, py - 26, px + 82, py - 14], fill=(200, 195, 185))
    # blue wave sweeping left -> right over the building
    wave = [(x, y + 84), (x + 60, y + 62), (x + 120, y + 74),
            (x + 180, y + 58), (x + 240, y + 70), (x + w, y + 56),
            (x + w, y + h), (x, y + h)]
    d.polygon(wave, fill=(39, 75, 115))
    for wx in range(x + 20, x + w - 10, 46):
        d.arc([wx, y + 62, wx + 24, y + 74], 180, 360, fill=(255, 255, 255),
              width=2)
    # crumbling red seats (small red blocks tumbling off the wave)
    for rx, ry, a in ((x + 210, y + 78, 0), (x + 236, y + 84, 20),
                      (x + 262, y + 76, -15), (x + 288, y + 86, 10)):
        d.rectangle([rx, ry, rx + 12, ry + 8], fill=RED)
    # seat bar: blue majority vs red remnant
    d.rectangle([x + 14, y + h - 18, x + 210, y + h - 8], fill=BLUE)
    d.rectangle([x + 210, y + h - 18, x + 236, y + h - 8], fill=RED)
    d.text((x + 18, y + h - 17), "COALITION MAJORITY", font=F(SANS_B, 8),
           fill=(255, 255, 255))
    # tag
    d.rectangle([x + w - 118, y + h - 20, x + w - 8, y + h - 4], fill=INK)
    d.text((x + w - 113, y + h - 17), "12 YEARS END", font=F(SANS_B, 9),
           fill=(255, 255, 255))


# --------------------------------------------------------- card scenes ----
# Mini scenes, each a tinted panel with 3+ drawn elements + tiny label.

def _panel(d, x, y, w, h, fill):
    d.rectangle([x, y, x + w, y + h], fill=fill)
    d.rectangle([x, y, x + w, y + h], outline=GREY)


def card_scene(d, kind, x, y, w, h, region):
    """Mini scenes, h = 26. Every branch stays inside the panel.
    A solid region-colour dot sits top-right (colour = region)."""
    if kind == "bag":
        _panel(d, x, y, w, h, (240, 228, 220))
        d.rectangle([x + 10, y + 8, x + 34, y + h - 4], fill=RED)
        d.arc([x + 15, y + 2, x + 29, y + 12], 180, 360, fill=RED, width=3)
        d.text((x + 15, y + 12), "BF", font=F(SANS_B, 10),
               fill=(255, 255, 255))
        d.text((x + 50, y + 1), "$13.1B", font=F(SERIF_B, 17), fill=INK)
        d.text((x + 50, y + 16), "RECORD +11.1%", font=F(SANS_B, 9),
               fill=GREEN)
    elif kind == "drone":
        _panel(d, x, y, w, h, (222, 228, 240))
        # drone body + 4 rotors
        d.ellipse([x + 20, y + 9, x + 34, y + 17], fill=INK)
        for rx, ry in ((x + 10, y + 4), (x + 38, y + 4), (x + 10, y + 18),
                       (x + 38, y + 18)):
            d.line([(rx - 5, ry), (rx + 5, ry)], fill=INK, width=2)
        d.line([(x + 22, y + 13), (x + 10, y + 5)], fill=INK, width=1)
        d.line([(x + 32, y + 13), (x + 44, y + 5)], fill=INK, width=1)
        d.line([(x + 22, y + 13), (x + 10, y + 19)], fill=INK, width=1)
        d.line([(x + 32, y + 13), (x + 44, y + 19)], fill=INK, width=1)
        # radar arcs
        for r in (8, 14):
            d.arc([x + 66 - r, y + 13 - r, x + 66 + r, y + 13 + r], 270, 90,
                  fill=RED, width=2)
        d.text((x + 90, y + 1), "1,246", font=F(SERIF_B, 17), fill=RED)
        d.text((x + 90, y + 16), "CLAIMED", font=F(SANS_B, 9), fill=INK)
    elif kind == "missile":
        _panel(d, x, y, w, h, (232, 226, 220))
        # city skyline
        for bx, bw, bh in ((x + 8, 14, 14), (x + 26, 10, 18), (x + 40, 16, 12)):
            d.rectangle([bx, y + h - bh, bx + bw, y + h - 4], fill=(120, 120, 130))
        # missile + trail
        d.polygon([(x + 84, y + 4), (x + 92, y + 10), (x + 84, y + 16),
                   (x + 78, y + 10)], fill=RED)
        d.line([(x + 78, y + 10), (x + 58, y + 14)], fill=GREY, width=2)
        # intercept burst
        for ang in range(0, 360, 60):
            dx = math.cos(math.radians(ang)) * 7
            dy = math.sin(math.radians(ang)) * 7
            d.line([(x + 112, y + 10), (x + 112 + dx, y + 10 + dy)],
                   fill=(255, 140, 30), width=2)
        d.ellipse([x + 108, y + 6, x + 116, y + 14], fill=(255, 200, 60))
        d.text((x + 132, y + 1), "03:17", font=F(SERIF_B, 14), fill=INK)
        d.text((x + 128, y + 15), "INTERCEPTED", font=F(SANS_B, 9),
               fill=GREEN)
    elif kind == "plane":
        _panel(d, x, y, w, h, (236, 228, 214))
        # jet
        d.polygon([(x + 10, y + 8), (x + 34, y + 13), (x + 10, y + 18)],
                  fill=(60, 60, 70))
        d.polygon([(x + 18, y + 6), (x + 24, y + 13), (x + 18, y + 18)],
                  fill=(90, 90, 100))
        d.line([(x + 10, y + 13), (x - 2, y + 13)], fill=GREY, width=2)
        # burst at target
        bx, by = x + 62, y + 14
        for ang in range(0, 360, 45):
            dx = math.cos(math.radians(ang)) * 8
            dy = math.sin(math.radians(ang)) * 8
            d.line([(bx, by), (bx + dx, by + dy)], fill=(255, 140, 30),
                   width=2)
        d.ellipse([bx - 4, by - 4, bx + 4, by + 4], fill=(255, 200, 60))
        d.text((x + 90, y + 1), "21 DEAD", font=F(SERIF_B, 14), fill=RED)
        d.text((x + 90, y + 15), "5 CHILDREN", font=F(SANS_B, 9), fill=INK)
    elif kind == "handshake":
        _panel(d, x, y, w, h, (228, 232, 240))
        # two figures + clasped hands
        d.ellipse([x + 12, y + 4, x + 24, y + 16], fill=(200, 150, 100))
        d.rectangle([x + 10, y + 16, x + 26, y + h - 4], fill=BLUE)
        d.ellipse([x + 34, y + 4, x + 46, y + 16], fill=(180, 130, 90))
        d.rectangle([x + 32, y + 16, x + 48, y + h - 4], fill=(90, 90, 100))
        d.ellipse([x + 26, y + 12, x + 36, y + 20], fill=(220, 180, 140),
                  outline=INK)
        d.text((x + 64, y + 1), "PM FIRST", font=F(SERIF_B, 14), fill=INK)
        d.text((x + 64, y + 15), "48 / 61 SEATS", font=F(SANS_B, 9), fill=INK)
    elif kind == "aid":
        _panel(d, x, y, w, h, (240, 232, 228))
        # ambulance
        d.rectangle([x + 10, y + 8, x + 42, y + h - 4], fill=(255, 255, 255),
                    outline=INK)
        d.rectangle([x + 32, y + 4, x + 42, y + 10], fill=(255, 255, 255),
                    outline=INK)
        d.rectangle([x + 18, y + 11, x + 26, y + 19], fill=RED)
        d.rectangle([x + 21, y + 8, x + 23, y + 22], fill=RED)
        d.ellipse([x + 14, y + 19, x + 20, y + 25], fill=INK)
        d.ellipse([x + 32, y + 19, x + 38, y + 25], fill=INK)
        d.text((x + 60, y + 1), "2 DEAD", font=F(SERIF_B, 14), fill=RED)
        d.text((x + 60, y + 15), "MSF STAFF", font=F(SANS_B, 9), fill=INK)
    elif kind == "protest":
        _panel(d, x, y, w, h, (238, 232, 226))
        # crowd heads + placard
        for i, hx in enumerate((x + 10, x + 24, x + 38)):
            d.ellipse([hx, y + 10, hx + 12, y + 22], fill=(200, 150, 100))
        d.line([(x + 58, y + 4), (x + 58, y + h - 4)], fill=INK, width=2)
        d.rectangle([x + 48, y + 2, x + 82, y + 12], fill=(255, 255, 255),
                    outline=RED)
        d.text((x + 51, y + 3), "RAMA OUT", font=F(SANS_B, 8), fill=RED)
        d.text((x + 96, y + 1), "30 HURT", font=F(SERIF_B, 14), fill=INK)
        d.text((x + 96, y + 15), "TIRANA", font=F(SANS_B, 9), fill=INK)
    elif kind == "oil":
        _panel(d, x, y, w, h, (226, 232, 228))
        # oil rig
        d.rectangle([x + 10, y + 16, x + 40, y + h - 4], fill=(90, 90, 100))
        d.line([(x + 16, y + 16), (x + 22, y + 4)], fill=INK, width=2)
        d.line([(x + 34, y + 16), (x + 28, y + 4)], fill=INK, width=2)
        d.line([(x + 22, y + 4), (x + 28, y + 4)], fill=INK, width=2)
        d.line([(x + 50, y + 6), (x + 56, y + 6)], fill=INK, width=2)
        # gavel
        d.line([(x + 66, y + 8), (x + 82, y + 20)], fill=(120, 90, 50),
               width=3)
        d.rectangle([x + 78, y + 16, x + 88, y + 22], fill=(120, 90, 50))
        d.text((x + 104, y + 1), "18\u20133", font=F(SERIF_B, 17), fill=INK)
        d.text((x + 104, y + 16), "1.7B BBL", font=F(SANS_B, 9), fill=INK)
    elif kind == "chess":
        _panel(d, x, y, w, h, (238, 234, 226))
        # 4x4 board
        for r in range(4):
            for c in range(4):
                fill = (240, 235, 220) if (r + c) % 2 == 0 else (60, 60, 70)
                d.rectangle([x + 10 + c * 7, y + 3 + r * 5,
                             x + 17 + c * 7, y + 8 + r * 5], fill=fill)
        # knight piece
        d.ellipse([x + 44, y + 6, x + 56, y + 18], fill=INK)
        d.polygon([(x + 44, y + 10), (x + 50, y + 2), (x + 56, y + 10)],
                  fill=INK)
        d.text((x + 72, y + 1), "2\u20132", font=F(SERIF_B, 17), fill=INK)
        d.text((x + 72, y + 16), "GAME 4", font=F(SANS_B, 9), fill=INK)
    elif kind == "football":
        _panel(d, x, y, w, h, (226, 236, 228))
        # goal + ball
        d.rectangle([x + 8, y + 6, x + 34, y + h - 4], outline=INK, width=2)
        d.line([(x + 8, y + 6), (x + 34, y + 6)], fill=INK, width=2)
        d.ellipse([x + 42, y + 8, x + 56, y + 22], fill=(255, 255, 255),
                  outline=INK)
        d.polygon([(x + 47, y + 12), (x + 51, y + 12), (x + 49, y + 16)],
                  fill=INK)
        d.text((x + 72, y + 1), "0\u20134", font=F(SERIF_B, 17), fill=RED)
        d.text((x + 72, y + 16), "89 YEARS", font=F(SANS_B, 9), fill=INK)
    elif kind == "parade":
        _panel(d, x, y, w, h, (240, 232, 226))
        # balloon + string + confetti
        d.ellipse([x + 10, y + 3, x + 36, y + 20], fill=(200, 60, 120))
        d.line([(x + 23, y + 20), (x + 23, y + h - 4)], fill=INK, width=1)
        for px, py, c in ((x + 48, y + 5, RED), (x + 58, y + 10, BLUE),
                          (x + 52, y + 16, GREEN), (x + 64, y + 6, RED)):
            d.rectangle([px, py, px + 3, py + 3], fill=c)
        d.text((x + 82, y + 1), "100TH", font=F(SERIF_B, 17), fill=INK)
        d.text((x + 82, y + 16), "MACY\u2019S", font=F(SANS_B, 9), fill=INK)
    elif kind == "parliament2":
        _panel(d, x, y, w, h, (228, 236, 222))
        # parliament + rising arrow
        d.rectangle([x + 10, y + 12, x + 46, y + h - 4], fill=(90, 110, 90))
        d.polygon([(x + 6, y + 12), (x + 28, y + 4), (x + 50, y + 12)],
                  fill=(70, 90, 70))
        for cx in (x + 16, x + 26, x + 36):
            d.rectangle([cx, y + 16, cx + 5, y + h - 8],
                        fill=(255, 255, 255))
        d.line([(x + 58, y + h - 6), (x + 74, y + 10), (x + 86, y + 4)],
               fill=GREEN, width=3)
        d.polygon([(x + 86, y + 4), (x + 76, y + 2), (x + 82, y + 14)],
                  fill=GREEN)
        d.text((x + 100, y + 1), "816", font=F(SERIF_B, 17), fill=INK)
        d.text((x + 100, y + 16), "WAS 543", font=F(SANS_B, 9), fill=INK)
    # region-colour bar along the bottom of the scene panel
    d.rectangle([x, y + h - 3, x + w, y + h],
                fill=REGION_COLORS[region])
    # region colour dot, top-right corner (colour = region)
    d.ellipse([x + w - 14, y + 3, x + w - 4, y + 13],
              fill=REGION_COLORS[region], outline=WHITE, width=2)

# ------------------------------------------------------------- layout -----

REGION_COLORS = {
    "N. America": (178, 34, 34), "Latin America": (220, 120, 0),
    "Europe": (30, 90, 160), "Middle East": (140, 40, 120),
    "N. Africa": (0, 140, 90), "Sub-Saharan Africa": (110, 60, 160),
    "South Asia": (0, 150, 150), "East & SE Asia": (210, 60, 130),
    "Oceania": (150, 110, 0), "Global": (90, 90, 95),
}
# (chip label, count, region key) — drawn as coloured chips, plntky style.
REGION_CHIPS = [
    ("N. AMERICA", 6, "N. America"), ("LATIN AMERICA", 5, "Latin America"),
    ("EUROPE", 6, "Europe"), ("MIDDLE EAST", 4, "Middle East"),
    ("N. AFRICA", 2, "N. Africa"),
    ("SUB-SAHARAN AFRICA", 5, "Sub-Saharan Africa"),
    ("SOUTH ASIA", 6, "South Asia"), ("EAST & SE ASIA", 4, "East & SE Asia"),
    ("OCEANIA", 1, "Oceania"), ("GLOBAL", 1, "Global"),
]
PIN_REGIONS = {1: "South Asia", 2: "East & SE Asia", 3: "Oceania",
               4: "N. America", 5: "Europe", 6: "Middle East",
               7: "East & SE Asia", 8: "Middle East", 9: "Middle East",
               10: "Europe", 11: "Europe", 12: "Europe", 13: "Europe",
               14: "N. America", 15: "South Asia"}
# Region for each card (4-15), for the coloured chip on its mini scene.
CARD_REGIONS = {
    4: "N. America", 5: "Europe", 6: "Middle East",
    7: "East & SE Asia", 8: "Middle East", 9: "Middle East",
    10: "Europe", 11: "Latin America", 12: "Europe",
    13: "Europe", 14: "N. America", 15: "South Asia",
}
# Category tag per card (REGION · FIELD), plntky style — drawn above each
# card headline in the region colour; region/field from research-20261128.md.
CARD_CATS = {
    4: ("N. AMERICA \u00b7 MARKETS", "N. America"),
    5: ("EUROPE \u00b7 WAR", "Europe"),
    6: ("MID. EAST \u00b7 WAR", "Middle East"),
    7: ("E. & SE ASIA \u00b7 WAR", "East & SE Asia"),
    8: ("MID. EAST \u00b7 POLITICS", "Middle East"),
    9: ("MID. EAST \u00b7 WAR", "Middle East"),
    10: ("EUROPE \u00b7 POLITICS", "Europe"),
    11: ("LATIN AM. \u00b7 JUSTICE", "Latin America"),
    12: ("EUROPE \u00b7 SPORT", "Europe"),
    13: ("EUROPE \u00b7 SPORT", "Europe"),
    14: ("N. AMERICA \u00b7 CULTURE", "N. America"),
    15: ("S. ASIA \u00b7 POLITICS", "South Asia"),
}
# Verification badge pill colours (plntky style).
TAG_COLORS = {"CONFIRMED": GREEN, "REPORTED": (30, 90, 160),
              "CLAIM": (220, 120, 0)}
# Short chip labels per region.
REGION_SHORT = {
    "N. America": "N. AMERICA", "Latin America": "LATIN AM.",
    "Europe": "EUROPE", "Middle East": "MID. EAST", "N. Africa": "N. AFRICA",
    "Sub-Saharan Africa": "SUB-SAH. AFR.", "South Asia": "S. ASIA",
    "East & SE Asia": "E. & SE ASIA", "Oceania": "OCEANIA",
    "Global": "GLOBAL",
}
# Region colour dot for each brief (16-40), plntky style.
BRIEF_REGIONS = {
    16: "Europe", 17: "N. Africa", 18: "Middle East", 19: "N. America",
    20: "South Asia", 21: "South Asia", 22: "East & SE Asia",
    23: "East & SE Asia", 24: "N. America", 25: "Europe",
    26: "N. America", 27: "Sub-Saharan Africa", 28: "Sub-Saharan Africa",
    29: "Sub-Saharan Africa", 30: "Sub-Saharan Africa",
    31: "Sub-Saharan Africa", 32: "N. Africa", 33: "Latin America",
    34: "Latin America", 35: "Global", 36: "Latin America",
    37: "South Asia", 38: "N. America", 39: "N. America",
    40: "South Asia",
}


def project(lon, lat, box):
    x0, y0, w, h = box
    return (x0 + (lon + 170) / 350.0 * w, y0 + (75 - lat) / 120.0 * h)


def draw_lead_scene(img, scene_fn, x, y, w, h):
    """Render a lead scene at its reference size (325x104, the v1 lead
    width it was drawn for) then resize to the target box, keeping
    proportions. v2 leads are narrower (~255), so the scene is scaled
    rather than redrawn; the headline/deck/body below it are drawn at
    full size and stay phone-readable."""
    ref_w, ref_h = 325, 104
    tmp = Image.new("RGB", (ref_w, ref_h), PAPER)
    td = ImageDraw.Draw(tmp)
    scene_fn(td, 0, 0, ref_w, ref_h)
    tmp = tmp.resize((w, h), Image.LANCZOS)
    img.paste(tmp, (x, y))


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    y = 4

    # ---- header: kicker, count line, masthead, subhead
    center(d, y, "THE WORLD IN ONE DAY", F(SANS_B, 10), fill=RED)
    y += 9
    center(d, y, "40 STORIES \u00b7 10 REGIONS \u00b7 18 FIELDS \u00b7 ALL FIRST "
                 "REPORTED ON SATURDAY 28 NOVEMBER 2026", F(SANS_B, 10))
    y += 9
    center(d, y, "Saturday 28 November 2026", F(SERIF_B, 76))
    y += 80
    center(d, y, "Kunar school blast \u00b7 Taiwan and Victoria vote \u00b7 "
                 "Black Friday hits $13.1bn", F(SERIF, 12), fill=RED)
    y += 11
    rule(d, y)
    y += 2

    # ---- region chips (coloured, plntky style) + field strip
    for sz in (10, 9, 8):
        fnt = F(SANS_B, sz)
        widths = [d.textlength(f"{n} {c}", font=fnt) + 12
                  for n, c, _ in REGION_CHIPS]
        if sum(widths) + 4 * (len(widths) - 1) <= W - 28:
            break
    cx = 14
    for (name, count, key), wch in zip(REGION_CHIPS, widths):
        col = REGION_COLORS[key]
        d.rounded_rectangle([cx, y, cx + wch, y + 18], radius=3, fill=col)
        tw = d.textlength(f"{name} {count}", font=fnt)
        d.text((cx + (wch - tw) / 2, y + 3), f"{name} {count}", font=fnt,
               fill=WHITE)
        cx += wch + 4
    y += 18
    fnt = fit_font(d, FIELD_STRIP, SANS_B, 10, W - 28)
    center(d, y, FIELD_STRIP, fnt)
    y += 9
    rule(d, y, width=1)
    y += 2

    # ---- timeline UTC (8 events, 2 lines each)
    d.text((14, y), "THE DAY IN UTC", font=F(SANS_B, 11), fill=RED)
    y += 10
    tw = (W - 28) // 8
    for i, (t, txt) in enumerate(TIMELINE):
        tx = 14 + i * tw
        d.text((tx, y), t, font=F(SANS_B, 10), fill=RED)
        draw_wrapped(d, tx, y + 11, txt, F(SANS, 9), tw - 8, leading=10,
                     max_lines=2)
        if i:
            d.line([(tx - 4, y), (tx - 4, y + 28)], fill=GREY, width=1)
    y += 31
    rule(d, y)
    y += 2

    # ---- 3 leads + THE DAY IN NUMBERS panel (top-right corner)
    # v2: numbers move to the top-right corner, sharing the leads row
    # (leads ~74% + panel ~24%). Lead scenes are scaled to the narrower
    # leads; all lead text stays full-size and phone-readable.
    panel_w = 200
    leads_w = W - 28 - panel_w - 10
    lw = (leads_w - 2 * 10) // 3
    scene_h = 82
    lead_h = 230
    lead_top = y
    for i, lead in enumerate(LEADS):
        lx = 14 + i * (lw + 10)
        scene = (scene_lead1, scene_lead2, scene_lead3)[i]
        draw_lead_scene(img, scene, lx, y, lw, scene_h)
        ty = y + scene_h + 2
        fnt_h = fit_font(d, f"{lead['n']}.  {lead['head']}", SERIF_B, 18, lw)
        d.text((lx, ty), f"{lead['n']}.  {lead['head']}", font=fnt_h,
               fill=INK)
        ty += 19
        draw_wrapped(d, lx, ty, lead["deck"], F(SERIF, 12), lw, fill=INK,
                     leading=13, max_lines=1)
        ty += 13
        ty = draw_wrapped(d, lx, ty, lead["body"], F(SANS, 12), lw,
                          leading=12, max_lines=5)
        ty += 2
        lab = "WHY IT MATTERS \u2014 "
        d.text((lx, ty), lab, font=F(SANS_B, 11), fill=RED)
        wlen = d.textlength(lab, font=F(SANS_B, 11))
        draw_wrapped(d, lx + wlen, ty, lead["why"], F(SANS, 11), lw - wlen,
                     leading=12, max_lines=3)
        ty += 36
        d.text((lx, ty), f"{lead['tag']} \u00b7 {lead['src']}",
               font=F(SANS_B, 9), fill=GREY)
    # navy numbers panel (dark, big coloured figures), top-right corner
    px = 14 + leads_w + 10
    d.rectangle([px, y, px + panel_w, y + lead_h], fill=NAVY)
    fnt_t = fit_font(d, "THE DAY IN NUMBERS", SANS_B, 12, panel_w - 16)
    d.text((px + 8, y + 8), "THE DAY IN NUMBERS", font=fnt_t, fill=YELLOW)
    num_cols = [WHITE, YELLOW, LGREEN, WHITE, YELLOW, WHITE]
    cell_top = y + 26
    for i, (num, lbl) in enumerate(NUMBERS):
        cy = cell_top + i * 34
        fnt_n = fit_font(d, num, SERIF_B, 24, panel_w - 16)
        d.text((px + 8, cy), num, font=fnt_n, fill=num_cols[i])
        d.text((px + 8, cy + 24), lbl, font=F(SANS, 10), fill=WHITE)
    y = lead_top + lead_h
    rule(d, y, width=1)
    y += 2

    # ---- 12 cards, 4 x 3, full width (numbers panel moved to top)
    # v2: bigger + more colourful — region-colour top strip, 15pt serif
    # bold headlines, 12pt bodies, 10pt coloured category tags.
    # Phone-readable without zoom: headline ~6pt and body ~5pt effective
    # on a ~400px phone screen.
    cw = (W - 28 - 3 * 8) // 4
    row_h = 96
    cards_top = y
    for row in range(3):
        for col in range(4):
            c = CARDS[row * 4 + col]
            cx = 14 + col * (cw + 8)
            cy = y + row * row_h
            reg = CARD_REGIONS[c["n"]]
            colr = REGION_COLORS[reg]
            # coloured top strip (region colour, full card width)
            d.rectangle([cx, cy, cx + cw, cy + 3], fill=colr)
            card_scene(d, c["scene"], cx, cy + 4, cw, 26, reg)
            # coloured category tag (left, bigger) + verification pill
            cat, _ = CARD_CATS[c["n"]]
            fnt_cat = fit_font(d, cat, SANS_B, 10, cw - 66)
            d.text((cx, cy + 31), cat, font=fnt_cat, fill=colr)
            badge = c["tag"]
            bfnt = F(SANS_B, 9)
            bw = d.textlength(badge, font=bfnt) + 12
            bx0 = cx + cw - bw
            d.rounded_rectangle([bx0, cy + 30, cx + cw, cy + 42], radius=5,
                                fill=TAG_COLORS[badge])
            d.text((bx0 + 6, cy + 31), badge, font=bfnt, fill=WHITE)
            ty = cy + 43
            ty = draw_wrapped(d, cx, ty, f"{c['n']}. {c['head']}",
                              F(SERIF_B, 15), cw, leading=15, max_lines=2)
            ty = draw_wrapped(d, cx, ty, c["body"] + f" ({c['src']})",
                              F(SANS, 12), cw, leading=11, max_lines=2)
    y = cards_top + 3 * row_h
    rule(d, y, width=1)
    y += 3

    # ---- briefs 16-40 (left) + WHERE IT HAPPENED map (right, beside
    # them) — per Leons 19:51 WIB: the map moves up beside ALSO ON
    # SATURDAY; DATE CHECK stays at the bottom, full width.
    d.text((14, y), "ALSO ON SATURDAY 28 NOVEMBER", font=F(SANS_B, 11),
           fill=RED)
    y += 10
    briefs_top = y
    briefs_w = 786
    col_w = (briefs_w - 24) // 3
    n_rows = (len(BRIEFS) + 2) // 3
    for col in range(3):
        items = BRIEFS[col * n_rows:(col + 1) * n_rows]
        bx = 14 + col * (col_w + 12)
        by = y
        for n, txt, badge, src in items:
            colr = REGION_COLORS[BRIEF_REGIONS[n]]
            d.ellipse([bx, by + 1, bx + 10, by + 11], fill=colr)
            fnt_n = F(SANS_B, 10)
            d.text((bx + 14, by), f"{n}.", font=fnt_n, fill=RED)
            nw = d.textlength(f"{n}. ", font=fnt_n)
            line = f"{txt}  [{badge}] {src}"
            draw_wrapped(d, bx + 14 + nw, by, line, F(SANS, 10),
                         col_w - 14 - nw, leading=11, max_lines=2)
            by += 22
    # WHERE IT HAPPENED as a NAVY panel like THE DAY IN NUMBERS (per
    # Leons 19:54 WIB) — dark panel, yellow title, square-ish map, NOT a
    # long sideways strip. Briefs widen to fill the freed space.
    map_w = 200
    map_x = W - 14 - map_w
    panel_h = 140
    d.rectangle([map_x, y, map_x + map_w, y + panel_h], fill=NAVY)
    fnt_mt = fit_font(d, "WHERE IT HAPPENED", SANS_B, 12, map_w - 16)
    d.text((map_x + 8, y + 8), "WHERE IT HAPPENED", font=fnt_mt, fill=YELLOW)
    map_h = 95
    map_box = (map_x + 8, y + 26, map_w - 16, map_h)
    d.rectangle([map_box[0], map_box[1], map_box[0] + map_box[2],
                 map_box[1] + map_box[3]], fill=SEA, outline=WHITE, width=1)
    for poly in CONTINENTS:
        pts = [project(lon, lat, map_box) for lon, lat in poly]
        d.polygon(pts, fill=LAND)
        d.line(pts + [pts[0]], fill=LAND_LINE, width=2)
    for n, lon, lat, dx, dy, place in PINS:
        px2, py2 = project(lon, lat, map_box)
        px2 += int(dx * (map_w - 16) / 676)
        py2 += int(dy * map_h / 92)
        col = REGION_COLORS[PIN_REGIONS[n]]
        d.ellipse([px2 - 8, py2 - 8, px2 + 8, py2 + 8], fill=col,
                  outline=WHITE, width=2)
        fnt = F(SANS_B, 9)
        tw2 = d.textlength(str(n), font=fnt)
        d.text((px2 - tw2 / 2, py2 - 5), str(n), font=fnt, fill=WHITE)
    pin_txt = "  \u00b7  ".join(f"{n} {place}"
                               for n, lon, lat, dx, dy, place in PINS)
    draw_wrapped(d, map_x + 8, y + 26 + map_h + 4, pin_txt, F(SANS, 8),
                 map_w - 16, leading=9, max_lines=3, fill=WHITE)
    y = briefs_top + max(n_rows * 22, panel_h)
    rule(d, y, width=1)
    y += 3

    # ---- bottom: DATE CHECK (full width) — stays at the bottom per
    # Leons 19:51 WIB; the map moved up beside ALSO ON SATURDAY.
    dc_w = W - 28
    d.rectangle([14, y, 14 + dc_w, y + 58], fill=DATE_BG, outline=RED,
                width=2)
    d.text((22, y + 4), "DATE CHECK \u2014 EVERY STORY ABOVE HAPPENED OR WAS "
                        "FIRST REPORTED ON SATURDAY 28 NOVEMBER 2026",
           font=F(SANS_B, 10), fill=RED)
    left = ("LEFT OUT, NOT 28 NOVEMBER:  \u00d7 Dow +5.5% week, best since "
            "Oct 2022 (Fri 27)  \u00d7 US goods deficit $149.5B, record "
            "imports (Fri 27)  \u00d7 Kenya cult leader guilty, 123 "
            "manslaughter (Fri 27)  \u00d7 NZ coalition one seat short "
            "(Fri 27)  \u00d7 Canada upholds Quebec symbols ban (Fri 27)  "
            "\u00d7 \u201cCyber Friday\u201d hacks: Cloud One, SAP, FIFA, DWP "
            "(Fri 27)")
    ty = draw_wrapped(d, 22, y + 17, left, F(SANS, 9), dc_w - 16,
                      leading=10, max_lines=2)
    notyet = ("NOT YET:  Spain election (Sun 29)  \u00b7  Gukesh\u2013Sindarov "
              "Game 5 (Sun 29)  \u00b7  ICC Duterte trial opens (Mon 30)  "
              "\u00b7  India delimitation bill (Mon 30)  \u00b7  Cyber Monday "
              "($15.1B forecast)  \u00b7  Eisenkot deadline (6 Dec)  \u00b7  "
              "EU budget summit (17\u201318 Dec)")
    draw_wrapped(d, 22, ty + 2, notyet, F(SANS, 9), dc_w - 16,
                 leading=10, max_lines=2)
    y += 58
    rule(d, y, width=1)
    y += 3

    # ---- footer: sources + HOW SURE legend
    center(d, y, "Sources: Reuters, AP, AFP, BBC, Xinhua, APS, UKMTO, CEC, "
                 "Adobe Analytics, Chess.com, ABC. Every story happened or "
                 "was first reported on Saturday 28 November 2026. Every "
                 "drawing original.", F(SANS, 9), fill=GREY)
    y += 9
    # HOW SURE legend with coloured terms (match badge colours)
    fnt_hs = F(SANS_B, 9)
    hs_segs = [
        ("HOW SURE:  ", INK),
        ("OFFICIAL", NAVY),
        (" \u2014 authority\u2019s own record  \u00b7  ", INK),
        ("CONFIRMED", GREEN),
        (" \u2014 2+ independent outlets  \u00b7  ", INK),
        ("REPORTED", (30, 90, 160)),
        (" \u2014 one outlet  \u00b7  ", INK),
        ("CLAIM", (220, 120, 0)),
        (" \u2014 one side\u2019s account, attributed", INK),
    ]
    hs_w = sum(d.textlength(t, font=fnt_hs) for t, _ in hs_segs)
    hx = (W - hs_w) // 2
    for text, col in hs_segs:
        d.text((hx, y), text, font=fnt_hs, fill=col)
        hx += d.textlength(text, font=fnt_hs)
    y += 9
    return img, y


def main():
    assert len(LEADS) == 3 and len(CARDS) == 12 and len(BRIEFS) == 25, \
        "story counts must be 3 + 12 + 25"
    assert len(LEADS) + len(CARDS) + len(BRIEFS) == 40
    img, end_y = build()
    assert end_y <= 1000, f"layout overflow: end_y={end_y}"
    img.save("entry.png")
    print(f"rendered entry.png, content ends at y={end_y}")


if __name__ == "__main__":
    main()
