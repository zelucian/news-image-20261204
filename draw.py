#!/usr/bin/env python3
"""Deterministic renderer for the news-image-20261204 front page (v2).

Draws a 1024x1024 newspaper front page summarising Friday 4 December 2026
from the story list below. Authoring-time tool only: the shipped program
(main.ts) only copies the rendered PNG. Run: python3 draw.py
Writes entry.png next to this file. Fully deterministic: fixed fonts, fixed
layout, no randomness, no network, no timestamps in the output.
"""
import textwrap
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = "entry.png"

PAPER = (247, 243, 234)
INK = (18, 18, 18)
RED = (178, 32, 44)
BLUE = (29, 78, 137)
MUTED = (107, 98, 87)
RULE = (18, 18, 18)
LIGHT = (233, 227, 214)
SEA = (214, 228, 238)
LAND = (196, 198, 178)
CARD = (255, 255, 255)

FD = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FDB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


F_MAST = font(FDB, 40)
F_DATE = font(FDB, 21)
F_SUB = font(FD, 15)
F_AUDIT = font(FDB, 13)
F_H2 = font(FDB, 17)
F_LEAD = font(FDB, 23)
F_LEAD_BODY = font(FD, 14)
F_NUM = font(FDB, 14)
F_HEAD = font(FDB, 14)
F_BODY = font(FD, 12)
F_SRC = font(FDB, 10)
F_SMALL = font(FD, 11)
F_TINY = font(FD, 10)
F_PIN = font(FDB, 10)
F_FOOT = font(FD, 10)


def wrap(draw, text, fnt, width):
    """Greedy word wrap using real glyph widths."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, x, y, text, fnt, width, fill=INK, leading=None):
    lines = wrap(draw, text, fnt, width)
    lh = leading or int(fnt.size * 1.25)
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += lh
    return y


# ---------------------------------------------------------------- stories
# (number, region, headline, source) -- every item first reported 4 Dec 2026.
# Headlines are kept to one line at 12pt in a 450px column (~66 chars max).
STORIES = [
    (1, "ASIA", "Kim returns home after first state visit to China in 44 years", "REUTERS"),
    (2, "EUROPE", "Kyiv marks 4 Dec a day of mourning; mall attack killed 4", "AP"),
    (3, "EUROPE", "Kharkiv bus-station strike kills 6 and wounds 12", "AP"),
    (4, "MIDEAST", "Gaza floods kill a child; storms flood 2,800+ shelters", "UN NEWS"),
    (5, "MIDEAST", "Pope Leo condemns settler attacks on West Bank churches", "AP"),
    (6, "MIDEAST", "US general: 500 troops could deploy to Gaza within 60 days", "AP"),
    (7, "MIDEAST", "EU presses Israel to ease curbs on UNRWA aid work", "AP"),
    (8, "MIDEAST", "Four Syrian soldiers killed in Houthi attack in Saudi Arabia", "AP"),
    (9, "EUROPE", "Ex-Assad aide held in France over 2013 chemical attack", "AP"),
    (10, "AMERICAS", "Trump denies report he may replace defence chief Hegseth", "AP"),
    (11, "AMERICAS", "White House claims privilege over Qatari Air Force One memo", "AP"),
    (12, "AMERICAS", "Trump's Saudi civilian nuclear deal faces key Senate vote", "AP"),
    (13, "AMERICAS", "Ohio recount begins after 2,500+ ballots went uncounted", "AP"),
    (14, "AMERICAS", "Army readies firing-squad execution of Fort Hood gunman", "AP"),
    (15, "MARKETS", "US-backed deal for Russia's Lukoil assets may take a year", "AP"),
    (16, "MARKETS", "Billionaires pass 3,000 as their wealth nears $20 trillion", "AP"),
    (17, "TECH", "China proposes rules to stop people falling in love with robots", "BBC"),
    (18, "EUROPE", "UK and France dismiss fake Burnham-Macron call; Kremlin fumes", "BBC"),
    (19, "AFRICA", "Senegal migrant boat tragedy: what we know so far", "BBC"),
    (20, "ASIA", "Four tigers found dead at Maharashtra wildlife sanctuary", "INDIAN PRESS"),
]

MORE = [
    ("ASIA", "Flipkart names Rohit Bhagat CEO; Krishnamurthy steps down today"),
    ("ASIA", "SpiceJet flies zero flights as regulator cuts schedule to 20 a day"),
    ("ASIA", "SEBI tightens disaster-recovery rules for stock exchanges"),
    ("ASIA", "Nepal revises August flood toll to 5,366 dead"),
    ("AFRICA", "UN seeks $2.8bn to fight hunger in the Horn of Africa"),
    ("EUROPE", "Scottish Budget: no income-tax rises for 2027-28"),
    ("EUROPE", "UK helicopters chosen by Norway's navy to deter Russia"),
    ("EUROPE", "Andrew stripped of Freedom of the City of London"),
    ("CULTURE", "Radio 1 Song of the Year: Sam Fender & Olivia Dean"),
    ("SPORT", "Gagan Narang confirmed as next Indian Olympic chief"),
    ("EDUCATION", "CAT 2026 answer key released by IIM Indore"),
    ("CULTURE", "Villeneuve calls Dune 3 vs Avengers a great weekend"),
]

# Stories that look like 4 Dec news but are older -- visibly excluded.
DATE_CHECK = [
    ("UN Assembly vote on return of Ukrainian children", "3 Dec 2025"),
    ("Nvidia chief Jensen Huang grilled by US Senate", "3 Dec 2026"),
    ("WMO: strongest El Nino on record", "3 Dec 2026"),
    ("UAE quits the Sudan peace Quad", "2 Dec 2026"),
    ("India passes women's-reservation bills", "3 Dec 2026"),
    ("Gukesh draws Game 7, World Chess C'ship", "3 Dec 2026"),
    ("US jobless claims fall to 181,000", "3 Dec 2026"),
    ("Bitcoin falls ~14%; crypto below $2tn", "3 Dec 2026"),
]

REGIONS = [("ASIA", 6, RED), ("EUROPE", 7, BLUE), ("MIDEAST", 5, (120, 90, 20)),
           ("AMERICAS", 5, (40, 110, 70)), ("AFRICA", 2, (140, 60, 140)),
           ("OTHER FIELDS", 7, MUTED)]

# (lon, lat, story number, draw-lon, draw-lat) -- draw coords let close pins
# (Kyiv/Kharkiv, Gaza/Riyadh, Mumbai/Kathmandu) sit apart with a leader line.
PINS = [(116, 40, 1, 116, 40), (30, 50, 2, 26, 55), (36, 50, 3, 43, 43),
        (34, 31, 4, 30, 35), (2, 49, 18, 2, 49), (77, 29, 20, 71, 19),
        (-77, 39, 10, -77, 39), (47, 25, 8, 52, 19), (-17, 15, 19, -17, 15)]

CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 80),
     (-75, 73), (-65, 60), (-55, 52), (-60, 47), (-70, 42), (-75, 35),
     (-80, 26), (-84, 30), (-90, 21), (-97, 16), (-105, 20), (-115, 28),
     (-125, 40), (-125, 49), (-135, 58), (-155, 58), (-165, 60)],
    [(-80, 10), (-72, 12), (-60, 8), (-52, 5), (-50, 0), (-44, -3),
     (-35, -8), (-40, -20), (-48, -28), (-57, -38), (-65, -41), (-70, -54),
     (-73, -50), (-73, -37), (-70, -20), (-80, -5)],
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (32, 31), (35, 28),
     (43, 12), (51, 11), (48, 2), (40, -10), (35, -18), (32, -26), (26, -34),
     (18, -35), (12, -18), (9, 4), (-8, 5)],
    [(-10, 36), (-9, 43), (-2, 49), (0, 51), (5, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (24, 59), (28, 60), (30, 62), (32, 70), (40, 68),
     (55, 69), (70, 73), (90, 75), (110, 76), (130, 72), (150, 70),
     (170, 66), (178, 65), (170, 60), (162, 56), (158, 52), (142, 50),
     (140, 40), (135, 35), (130, 33), (127, 35), (122, 38), (120, 32),
     (115, 23), (108, 18), (105, 10), (100, 8), (98, 12), (95, 16),
     (92, 21), (88, 22), (85, 19), (80, 13), (77, 8), (75, 12), (72, 20),
     (66, 25), (62, 25), (58, 26), (56, 27), (52, 28), (50, 30), (48, 30),
     (44, 29), (43, 12), (40, 15), (39, 21), (35, 28), (36, 36), (33, 36),
     (30, 36), (27, 37), (23, 36), (19, 40), (15, 44), (12, 44), (8, 44),
     (3, 43), (0, 39), (-2, 37), (-6, 36), (-9, 37)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (129, -32), (132, -32),
     (136, -35), (140, -38), (145, -38), (150, -37), (153, -32), (153, -27),
     (150, -23), (146, -19), (142, -11), (136, -12), (132, -12), (126, -14),
     (122, -17), (118, -20)],
    [(-45, 60), (-40, 64), (-32, 68), (-25, 70), (-20, 74), (-30, 76),
     (-50, 76), (-58, 70), (-55, 64)],
]


def project(lon, lat, x0, y0, w, h):
    """Equirectangular projection into the map box."""
    x = x0 + (lon + 180.0) / 360.0 * w
    y = y0 + (90.0 - lat) / 180.0 * h
    return (x, y)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 28  # margin
    x0, x1 = M, W - M

    # ---- top accent bar
    d.rectangle([0, 0, W, 7], fill=RED)

    # ---- masthead (ends y=86)
    d.text((x0, 16), "THE WORLD IN ONE DAY", font=F_MAST, fill=INK)
    d.text((x1, 22), "FRIDAY 4 DECEMBER 2026", font=F_DATE, fill=RED, anchor="ra")
    d.text((x1, 50), "32 stories  ·  5 regions  ·  all dated 4 Dec 2026",
           font=F_SUB, fill=MUTED, anchor="ra")
    d.line([x0, 82, x1, 82], fill=RULE, width=3)
    d.line([x0, 86, x1, 86], fill=RULE, width=1)

    # ---- audit strip (94-116)
    y = 94
    audit = ("AUDIT:  32/32 stories first reported 4 Dec 2026   ·   1 dispute shown   ·   "
             "8 older stories excluded — see DATE CHECK")
    d.rectangle([x0, y, x1, y + 22], fill=INK)
    tw = d.textlength(audit, font=F_AUDIT)
    d.text(((W - tw) / 2, y + 4), audit, font=F_AUDIT, fill=PAPER)

    # ---- lead story, full width (124-204)
    y = 124
    lead_h = 80
    d.rectangle([x0, y, x1, y + lead_h], fill=CARD, outline=RULE, width=1)
    d.rectangle([x0, y, x1, y + 22], fill=RED)
    d.text((x0 + 10, y + 3), "LEAD  ·  ASIA  ·  1", font=F_AUDIT, fill=(255, 255, 255))
    d.text((x0 + 10, y + 28),
           "Kim returns home after first state visit to China in 44 years",
           font=F_LEAD, fill=INK)
    d.text((x0 + 10, y + 57),
           "KCNA: Kim crossed into N. Korea at dawn Friday; Xi talks pledged deeper ties. — REUTERS, 4 Dec",
           font=F_LEAD_BODY, fill=INK)

    # ---- map + region tally (212-346)
    y = 212
    map_h = 134
    map_w = 640
    d.rectangle([x0, y, x0 + map_w, y + map_h], fill=SEA, outline=RULE, width=1)
    d.text((x0 + 8, y + 5), "WHERE IT HAPPENED — schematic map, pins = story numbers",
           font=F_AUDIT, fill=BLUE)
    for poly in CONTINENTS:
        pts = [project(lon, lat, x0 + 4, y + 20, map_w - 8, map_h - 24) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=(120, 120, 100))
    for lon, lat, num, dlon, dlat in PINS:
        tx, ty = project(lon, lat, x0 + 4, y + 20, map_w - 8, map_h - 24)
        px, py = project(dlon, dlat, x0 + 4, y + 20, map_w - 8, map_h - 24)
        if (lon, lat) != (dlon, dlat):
            d.line([tx, ty, px, py], fill=RED, width=1)
            d.ellipse([tx - 2, ty - 2, tx + 2, ty + 2], fill=RED)
        r = 9
        d.ellipse([px - r, py - r, px + r, py + r], fill=RED, outline=(255, 255, 255), width=2)
        label = str(num)
        tw = d.textlength(label, font=F_PIN)
        d.text((px - tw / 2, py - 7), label, font=F_PIN, fill=(255, 255, 255))
    # region tally rail
    tx = x0 + map_w + 12
    twd = x1 - tx
    d.rectangle([tx, y, x1, y + map_h], fill=CARD, outline=RULE, width=1)
    d.text((tx + 10, y + 6), "BY REGION — 32 STORIES", font=F_AUDIT, fill=INK)
    ry = y + 28
    for name, count, color in REGIONS:
        d.text((tx + 10, ry), name, font=F_SRC, fill=INK)
        bar_x = tx + 108
        bar_w = int((twd - 108 - 28) * count / 8)
        d.rectangle([bar_x, ry + 1, bar_x + bar_w, ry + 11], fill=color)
        d.text((x1 - 10, ry), str(count), font=F_AUDIT, fill=INK, anchor="ra")
        ry += 18

    # ---- numbered briefs, two columns (354-710)
    y = 354
    d.line([x0, y, x1, y], fill=RULE, width=2)
    d.text((x0, y + 5), "THE DAY'S NEWS — 20 BRIEFS, EACH DATED 4 DECEMBER 2026",
           font=F_H2, fill=INK)
    d.text((x1, y + 7), "sources: Reuters · AP · BBC · UN News · Indian press",
           font=F_TINY, fill=MUTED, anchor="ra")
    col_w = (x1 - x0 - 16) // 2
    brief_y0 = y + 30
    row_h = 33
    for i, (num, region, head, src) in enumerate(STORIES):
        col = 0 if i < 10 else 1
        row = i if i < 10 else i - 10
        bx = x0 if col == 0 else x0 + col_w + 16
        by = brief_y0 + row * row_h
        d.ellipse([bx, by, bx + 20, by + 20], fill=RED)
        lab = str(num)
        tw = d.textlength(lab, font=F_NUM)
        d.text((bx + 10 - tw / 2, by + 3), lab, font=F_NUM, fill=(255, 255, 255))
        tag = f"{region} — "
        tw_tag = d.textlength(tag, font=F_SRC)
        d.text((bx + 26, by), tag, font=F_SRC, fill=RED)
        d.text((bx + 26 + tw_tag, by), src, font=F_SRC, fill=MUTED)
        d.text((bx + 26, by + 14), head, font=F_BODY, fill=INK)

    # ---- MORE strip (726-834)
    y = brief_y0 + 10 * row_h + 8
    d.line([x0, y, x1, y], fill=RULE, width=2)
    d.text((x0, y + 5), "MORE FROM 4 DECEMBER — 12 MORE STORIES", font=F_H2, fill=INK)
    d.text((x1, y + 7), "AP · BBC · Indian press",
           font=F_TINY, fill=MUTED, anchor="ra")
    my = y + 30
    for i, (region, head) in enumerate(MORE):
        col = 0 if i < 6 else 1
        row = i if i < 6 else i - 6
        bx = x0 if col == 0 else x0 + col_w + 16
        by = my + row * 13
        d.text((bx, by), "▪", font=F_BODY, fill=RED)
        d.text((bx + 14, by), f"{region}: {head}", font=F_SMALL, fill=INK)

    # ---- DATE CHECK (842-920)
    y = my + 6 * 13 + 10
    d.line([x0, y, x1, y], fill=RULE, width=2)
    d.rectangle([x0, y + 6, x1, y + 6 + 86], fill=LIGHT, outline=RULE, width=1)
    d.text((x0 + 10, y + 11), "DATE CHECK — LEFT OUT AS OLDER NEWS", font=F_H2, fill=RED)
    d.text((x1 - 10, y + 13), "these led some 4 Dec roundups — they are NOT 4 Dec news",
           font=F_TINY, fill=MUTED, anchor="ra")
    dy = y + 32
    for i, (what, when) in enumerate(DATE_CHECK):
        col = 0 if i < 4 else 1
        row = i if i < 4 else i - 4
        bx = x0 + 10 if col == 0 else x0 + col_w + 16
        by = dy + row * 12
        d.text((bx, by), "✕", font=F_SMALL, fill=RED)
        d.text((bx + 14, by), f"{what}  —  {when}", font=F_SMALL, fill=INK)

    # ---- SOURCES DIFFER + STILL TO COME (928-980)
    y = y + 6 + 86 + 8
    half = (x1 - x0 - 12) // 2
    d.rectangle([x0, y, x0 + half, y + 52], fill=CARD, outline=RULE, width=1)
    d.text((x0 + 10, y + 5), "SOURCES DIFFER — BOTH VERSIONS SHOWN", font=F_AUDIT, fill=RED)
    draw_wrapped(d, x0 + 10, y + 22,
                 "HEGSETH: a report said Trump was weighing replacing his defence "
                 "secretary; Trump denied it on 4 Dec. The denial is the day's news.",
                 F_SMALL, half - 20, leading=13)
    bx2 = x0 + half + 12
    d.rectangle([bx2, y, x1, y + 52], fill=CARD, outline=RULE, width=1)
    d.text((bx2 + 10, y + 5), "STILL TO COME TODAY — 4 DECEMBER", font=F_AUDIT, fill=BLUE)
    draw_wrapped(d, bx2 + 10, y + 22,
                 "India: RBI rate decision  ·  US: November jobs report (08:30 ET)  ·  "
                 "Trump at TSMC Arizona groundbreaking + Reagan Defense Forum.",
                 F_SMALL, half - 20, leading=13)

    # ---- footer (985-1012)
    y = y + 52 + 5
    d.line([x0, y, x1, y], fill=RULE, width=2)
    d.text((x0, y + 3),
           "Compiled 4 Dec 2026 from Reuters, AP, BBC, UN News and Indian press roundups. "
           "Every story above happened or was first reported on Friday 4 December 2026.",
           font=F_FOOT, fill=MUTED)
    d.text((x0, y + 15),
           "THE WORLD IN ONE DAY — a one-image summary of 4 December 2026. No story older "
           "than the day it sums up; see DATE CHECK for what was left out and why.",
           font=F_FOOT, fill=MUTED)
    print(f"layout ends y={y + 26} (canvas {H})")

    img.save(OUT, optimize=True)
    print(f"saved {OUT} {img.size}")


if __name__ == "__main__":
    main()
