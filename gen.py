#!/usr/bin/env python3
"""news-27-b48-numbers: render Friday 27 November 2026 front page, 1024x1024.
Build-time renderer (PIL). main.py only copies the PNG out (stdlib-only)."""
import hashlib
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
M = 22  # margin
CREAM = (250, 244, 230)
PAPER = (253, 249, 240)
NAVY = (18, 38, 66)
NAVY2 = (30, 58, 96)
RED = (178, 34, 34)
GOLD = (198, 148, 52)
GOLD_L = (232, 196, 110)
INK = (24, 24, 24)
GREY = (98, 96, 90)
LINE = (120, 110, 92)
TAN = (214, 196, 158)
GREEN = (46, 125, 70)
WHITE = (255, 255, 255)

FB = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
FS = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SN = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def F(size, serif=False, bold=False):
    if serif:
        return ImageFont.truetype(FB if bold else FS, size)
    return ImageFont.truetype(SB if bold else SN, size)


def tw(d, s, f):
    return d.textlength(s, font=f)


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


def fit(d, s, f0, maxw, serif=False, bold=False):
    """Largest font size <= f0 that fits maxw; returns (font, size)."""
    sz = f0
    while sz > 6:
        f = F(sz, serif=serif, bold=bold)
        if tw(d, s, f) <= maxw:
            return f, sz
        sz -= 1
    return F(6, serif=serif, bold=bold), 6


def center(d, x0, x1, y, s, f, fill):
    d.text(((x0 + x1 - tw(d, s, f)) / 2, y), s, font=f, fill=fill)


def badge(d, x, y, code, fill):
    """Literal C / R / CL / O badge, 13px tall."""
    f = F(9, bold=True)
    w = int(tw(d, code, f)) + 8
    d.rounded_rectangle([x, y, x + w, y + 13], radius=3, fill=fill)
    d.text((x + 4, y + 1), code, font=f, fill=WHITE)
    return w


# ---------------------------------------------------------------- data
# Heroes, ROTATED order: EU (left), NZ (centre), DRONE (right). Trio B.
HEROES = [
    dict(num=2, tag="EUROPE", code="C", src="AP",
         scene="eu", art_fill=(26, 48, 88),
         head="EU SUMMIT ENDS WITH NO DEAL",
         deck="Leaders fail on the 2028-2034 budget and the \u20ac45bn Ukraine loan after 12+ hours in Brussels.",
         why="WHY IT MATTERS: 24 of 27 backed the loan \u2014 Bulgaria only the civilian part; Czechia, Slovakia and Hungary said no."),
    dict(num=3, tag="OCEANIA", code="O", src="RNZ",
         scene="nz", art_fill=(34, 64, 46),
         head="NEW ZEALAND HUNG 65-65",
         deck="Official count: National bloc 65 of 130 seats, the other bloc 65. Labour wins the party vote 29.88% to 28.35%.",
         why="WHY IT MATTERS: No bloc reaches 66 \u2014 Opportunity (7) decides who governs."),
    dict(num=1, tag="EUROPE", code="C", src="KYIV POST",
         scene="drones", art_fill=(12, 20, 44),
         head="155 DRONES HIT UKRAINE OVERNIGHT",
         deck="Russia launches 155 drones, 83 jet-powered Shaheds; 110 shot down, 27 sites hit, 1 killed in Zaporizhzhia.",
         why="WHY IT MATTERS: Energy and rail hit in 9 regions \u2014 Ukraine halts power exports."),
]

CARDS = [
    dict(num=4, tag="MIDDLE EAST", code="CL", src="OPENCHRONICLE", scene="hormuz",
         head="HORMUZ TENSION, BRENT $97.71",
         deck="Tanker incident rattles supply fears; IRGC claims it drove off a US F-16 near Hengam Island."),
    dict(num=5, tag="ASIA-PACIFIC", code="C", src="BRIEF DAILY", scene="stocks",
         head="CHINA STOCKS JUMP +4.2%",
         deck="Biggest one-day surge in two years as markets rally across Shanghai and Shenzhen."),
    dict(num=6, tag="MIDDLE EAST", code="R", src="BRIEF DAILY", scene="jazan",
         head="HOUTHI STRIKE HITS JAZAN REFINERY",
         deck="Thu 26 Nov: Aramco refinery hit; 1 Nepali worker killed, part of the plant halted."),
    dict(num=7, tag="MIDDLE EAST", code="R", src="BRIEF DAILY", scene="gaza",
         head="GAZA: 10 PALESTINIANS KILLED",
         deck="Thu 26 Nov: Israeli strikes kill 10, hospital officials say; Hamas weighs its response."),
    dict(num=8, tag="AMERICAS", code="C", src="BRIEF DAILY", scene="storm",
         head="THANKSGIVING STORM CUTS POWER",
         deck="Nearly 1 million customers without power on the US East Coast; flights delayed."),
    dict(num=9, tag="AFRICA", code="C", src="BRIEF DAILY", scene="ebola",
         head="EBOLA IN CONGO PASSES 12,000",
         deck="Cases top 12,000 with 5,904 deaths, health officials report on Friday."),
    dict(num=10, tag="MIDDLE EAST", code="R", src="NEWS DIGEST", scene="mecca",
         head="MECCA PACT RATIFIED BY ERDOGAN",
         deck="Turkiye approves joint defence pact with Pakistan and Saudi Arabia; talks held in Islamabad."),
    dict(num=11, tag="EUROPE", code="R", src="WIRE REPORTS", scene="latvia",
         head="MYSTERY DRONE OVER LATVIA",
         deck="Unknown drone enters Latvian airspace at dawn; NATO jets scrambled, alert in Ludza."),
    dict(num=12, tag="EUROPE", code="R", src="WIRE REPORTS", scene="factory",
         head="UKRAINE HITS YEFREMOV PLANT",
         deck="Drones strike a synthetic-rubber plant in Tula making rocket-fuel parts for Iskander."),
    dict(num=13, tag="EUROPE", code="R", src="WIRE REPORTS", scene="blackout",
         head="CRIMEA BLACKOUT: SEVASTOPOL DARK",
         deck="Major power cuts hit Sevastopol; restrictions may last up to 10 days."),
    dict(num=14, tag="EUROPE", code="C", src="WIRE REPORTS", scene="boats",
         head="2,000 MIGRANTS REACH CANARIES",
         deck="Record 2,000 arrivals in 24 hours on 15 boats, most landing on El Hierro."),
    dict(num=15, tag="ASIA-PACIFIC", code="R", src="BRIEF DAILY", scene="chip",
         head="NVIDIA CHIPS FOUND IN CHINA",
         deck="Top Nvidia chips found at a Chinese firm under US investigation."),
]

# ALSO 16-38: breadth first, hero sub-facts capped at six (27-32).
ALSO = [
    (16, "R", "Russian sabotage in Europe +16% this year (IISS)"),
    (17, "R", "US cyber intrusion involves the US Air Force"),
    (18, "R", "Ukraine hits Marinovka airfield, Volgograd; Su-34s hit"),
    (19, "R", "Ukraine hits Subkhankulovo station, Bashkortostan"),
    (20, "R", "Trump: ~80,000 US troops stay in Europe (26 Nov)"),
    (21, "R", "Poland weighs no-fly zone after 3 Russian missiles fell"),
    (22, "R", "Trump softens joint NATO statement shared with Rutte"),
    (23, "R", "NFL Thanksgiving: 3 games end in last-second drama (26 Nov)"),
    (24, "O", "Wairarapa flips to Labour by 81 votes"),
    (25, "O", "Hamilton East flips to Labour by 173 votes"),
    (26, "O", "Labour wins party vote 29.88% vs 28.35% (+44,226)"),
    (27, "C", "UK sends ~1,000 long-range drones to Ukraine, \u00a3260M"),
    (28, "C", "Pablo Hern\u00e1ndez de Cos named next ECB president"),
    (29, "C", "Macron: no budget reopening after 31 Dec 2026"),
    (30, "R", "Zelenskyy warns of further Russian strikes on power grid"),
    (31, "C", "Ukraine halts power exports after overnight strikes"),
    (32, "R", "Bulgaria backs only the civilian part of the \u20ac45bn loan"),
    (33, "R", "Jazan refinery partially halted after Houthi strike"),
    (34, "R", "Hamas weighs response after Gaza strikes"),
    (35, "CL", "IRGC claims it drove off a US F-16 near Hengam"),
    (36, "C", "Canary arrivals: 15 boats, most land at El Hierro"),
    (37, "C", "Thanksgiving storm delays flights on US East Coast"),
    (38, "R", "Nvidia Blackwell chips found at firm under US probe"),
]

NUMBERS = [
    ("155", "DRONES AT UKRAINE"),
    ("\u20ac45BN", "EU LOAN STALLED"),
    ("65-65", "NZ DEADLOCK"),
    ("+4.2%", "CHINA STOCKS"),
    ("$97.71", "BRENT CRUDE"),
    ("12,000", "EBOLA CASES"),
]

REGIONS = [("EUROPE", 19, NAVY), ("MIDDLE EAST", 7, RED),
           ("AMERICAS", 4, (42, 110, 90)), ("OCEANIA", 4, (90, 90, 150)),
           ("ASIA-PACIFIC", 3, GOLD), ("AFRICA", 1, GREEN)]

DATE_LEFT = [
    "COP31 ends with no deal \u2014 22 Nov",
    "Macy's parade postponed \u2014 25 Nov",
    "Trump tariffs announced \u2014 25 Nov",
    "Houthi strike on Ras Tanura \u2014 25 Nov",
    "SpaceX Starmind approved \u2014 25 Nov",
    "Shenzhou-24 launches \u2014 25 Nov",
    "Cairo tanker blast, 31 killed \u2014 25 Nov",
    "Cartagena hostages freed \u2014 25 Nov",
]
DATE_NOTYET = [
    "EU budget decision: summit 17-18 Dec",
    "NZ government: Opportunity (7) still deciding",
    "NZ repeat election if no deal is reached",
]

PINS = [  # (story num, lon, lat, label)
    (1, 30.5, 50.4, "Kyiv"), (2, 4.35, 50.85, "Brussels"),
    (3, 174.8, -41.3, "Wellington"), (4, 56.0, 26.5, "Hormuz"),
    (5, 121.5, 31.2, "Shanghai"), (6, 42.5, 17.0, "Jazan"),
    (7, 34.5, 31.5, "Gaza"), (8, -74.0, 40.7, "New York"),
    (9, 15.3, -4.3, "Kinshasa"), (10, 32.9, 39.9, "Ankara"),
    (11, 24.1, 56.9, "Riga"), (12, 37.6, 54.2, "Tula"),
    (13, 33.5, 44.6, "Sevastopol"), (14, -18.0, 27.8, "El Hierro"),
    (15, 116.4, 39.9, "Beijing"),
]

# Rough continent polygons (lon, lat) - recognisable land, dotted fill.
CONTINENTS = [
    [(-168, 66), (-150, 70), (-130, 71), (-115, 68), (-100, 69), (-88, 68),
     (-82, 66), (-76, 62), (-70, 58), (-65, 60), (-60, 52), (-55, 47),
     (-60, 45), (-70, 42), (-75, 35), (-80, 32), (-84, 30), (-90, 29),
     (-97, 26), (-105, 22), (-110, 24), (-115, 30), (-122, 37), (-125, 48),
     (-135, 58), (-155, 58), (-165, 60)],
    [(-78, 8), (-72, 11), (-62, 10), (-55, 6), (-52, 4), (-50, 0),
     (-44, -3), (-38, -5), (-35, -9), (-40, -20), (-48, -28), (-52, -33),
     (-58, -38), (-65, -41), (-68, -50), (-70, -54), (-73, -44), (-73, -30),
     (-77, -18), (-80, -8), (-81, 0), (-79, 7)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (3, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (24, 58), (28, 60), (30, 62), (30, 70), (40, 68),
     (45, 66), (40, 60), (38, 55), (35, 50), (30, 46), (28, 44), (23, 40),
     (20, 40), (15, 38), (10, 37), (3, 38), (-5, 36)],
    [(35, 62), (45, 68), (60, 69), (75, 72), (90, 75), (110, 76), (130, 72),
     (150, 70), (170, 67), (178, 65), (170, 60), (162, 56), (156, 51),
     (142, 50), (140, 40), (135, 35), (130, 33), (127, 35), (122, 38),
     (120, 32), (115, 23), (110, 20), (108, 12), (105, 9), (100, 7),
     (97, 10), (95, 16), (92, 21), (89, 22), (86, 20), (80, 13), (77, 8),
     (75, 12), (72, 20), (68, 23), (65, 25), (60, 25), (57, 26), (52, 26),
     (50, 29), (48, 30), (44, 29), (42, 15), (40, 12), (38, 18), (35, 28),
     (36, 36), (33, 36), (30, 36), (27, 37), (26, 40), (23, 36), (22, 38)],
    [(-17, 15), (-15, 20), (-10, 28), (-5, 32), (0, 36), (10, 37), (15, 32),
     (20, 32), (25, 32), (30, 31), (33, 27), (35, 23), (38, 20), (40, 15),
     (43, 12), (46, 11), (51, 12), (48, 14), (45, 13), (42, 15), (40, 10),
     (38, 5), (36, 0), (34, -5), (32, -10), (30, -15), (28, -20), (25, -28),
     (20, -35), (17, -32), (15, -27), (12, -18), (10, -12), (8, -2),
     (9, 4), (4, 6), (-2, 5), (-8, 5), (-13, 8), (-17, 12)],
    [(114, -22), (118, -20), (122, -17), (126, -14), (130, -12), (135, -12),
     (136, -15), (140, -17), (142, -11), (146, -19), (150, -22), (153, -27),
     (153, -32), (150, -37), (146, -39), (140, -38), (136, -35), (132, -32),
     (129, -32), (125, -33), (120, -34), (116, -35), (114, -30), (113, -25)],
]


# ---------------------------------------------------------------- scenes
def _drone(d, cx, cy, s, fill):
    d.ellipse([cx - s, cy - s * 0.4, cx + s, cy + s * 0.4], fill=fill)
    d.line([cx - s * 1.6, cy - s * 0.5, cx + s * 1.6, cy - s * 0.5],
           fill=fill, width=2)
    d.ellipse([cx - s * 1.9, cy - s * 0.8, cx - s * 1.1, cy - s * 0.2],
              outline=fill, width=2)
    d.ellipse([cx + s * 1.1, cy - s * 0.8, cx + s * 1.9, cy - s * 0.2],
              outline=fill, width=2)


def scene(d, kind, x0, y0, x1, y1, fill):
    d.rectangle([x0, y0, x1, y1], fill=fill)
    w, h = x1 - x0, y1 - y0
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    if kind == "drones":
        for sx, sy in [(0.2, 0.3), (0.5, 0.22), (0.8, 0.35), (0.35, 0.55),
                       (0.65, 0.6), (0.85, 0.2)]:
            d.ellipse([x0 + w * sx - 1, y0 + h * sy - 1, x0 + w * sx + 1,
                       y0 + h * sy + 1], fill=(220, 220, 200))
        for sx, sy, s in [(0.25, 0.4, 9), (0.55, 0.3, 11), (0.8, 0.5, 8)]:
            _drone(d, x0 + w * sx, y0 + h * sy, s, (200, 205, 215))
        d.ellipse([x0 + w * 0.62, y0 + h * 0.72, x0 + w * 0.78, y0 + h * 0.9],
                  fill=(255, 150, 40))
        d.ellipse([x0 + w * 0.66, y0 + h * 0.76, x0 + w * 0.74, y0 + h * 0.86],
                  fill=(255, 210, 90))
        d.rectangle([x0, y1 - 8, x1, y1], fill=(10, 14, 30))
    elif kind == "eu":
        d.rectangle([x0, y0, x1, y0 + h * 0.62], fill=(28, 52, 96))
        for i in range(12):
            import math
            a = math.pi * 2 * i / 12 - math.pi / 2
            sx, sy = cx + 26 * math.cos(a), y0 + h * 0.31 + 16 * math.sin(a)
            d.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=GOLD_L)
        d.rectangle([x0, y1 - h * 0.38, x1, y1], fill=(120, 90, 60))
        d.rectangle([x0 + w * 0.1, y1 - 14, x1 - w * 0.1, y1 - 8],
                    fill=(70, 50, 30))
        f = F(15, bold=True)
        d.text((x0 + 8, y1 - h * 0.36), "NO DEAL", font=f, fill=WHITE)
    elif kind == "nz":
        d.rectangle([x0, y0 + h * 0.55, x1, y1], fill=(40, 80, 55))
        d.rounded_rectangle([x0 + w * 0.32, y0 + h * 0.18, x0 + w * 0.68,
                             y0 + h * 0.6], radius=12, fill=(210, 205, 190))
        for i in range(4):
            yy = y0 + h * (0.28 + i * 0.08)
            d.line([x0 + w * 0.36, yy, x0 + w * 0.64, yy], fill=NAVY, width=2)
        bx, bw = x0 + w * 0.08, w * 0.84
        d.rectangle([bx, y1 - 26, bx + bw / 2 - 2, y1 - 12], fill=RED)
        d.rectangle([bx + bw / 2 + 2, y1 - 26, bx + bw, y1 - 12], fill=NAVY2)
        f = F(11, bold=True)
        center(d, bx, bx + bw / 2 - 2, y1 - 25, "65", f, WHITE)
        center(d, bx + bw / 2 + 2, bx + bw, y1 - 25, "65", f, WHITE)
    elif kind == "hormuz":
        d.rectangle([x0, y0 + h * 0.6, x1, y1], fill=(24, 70, 110))
        d.rectangle([x0 + w * 0.18, y0 + h * 0.38, x0 + w * 0.82,
                     y0 + h * 0.58], fill=(40, 40, 44))
        d.rectangle([x0 + w * 0.42, y0 + h * 0.2, x0 + w * 0.58,
                     y0 + h * 0.38], fill=(70, 70, 76))
        d.ellipse([x0 + w * 0.68, y0 + h * 0.12, x0 + w * 0.8, y0 + h * 0.3],
                  fill=(255, 150, 40))
        f = F(13, bold=True)
        d.text((x0 + 6, y0 + 4), "$97.71", font=f, fill=GOLD_L)
    elif kind == "stocks":
        d.rectangle([x0, y0, x1, y1], fill=(16, 60, 40))
        pts = [(x0 + w * i / 6, y1 - h * (0.15 + 0.12 * i) - (10 if i > 3 else 0))
               for i in range(7)]
        for i in range(6):
            d.line([pts[i], pts[i + 1]], fill=(90, 230, 140), width=4)
        d.polygon([(pts[-1][0], pts[-1][1]), (pts[-1][0] + 8, pts[-1][1] - 12),
                   (pts[-1][0] - 2, pts[-1][1] - 4)], fill=(90, 230, 140))
        f = F(14, bold=True)
        d.text((x0 + 6, y0 + 4), "+4.2%", font=f, fill=(140, 255, 170))
    elif kind == "jazan":
        d.rectangle([x0, y0 + h * 0.55, x1, y1], fill=(60, 50, 40))
        for fx in (0.2, 0.45, 0.7):
            d.rectangle([x0 + w * fx, y0 + h * 0.25, x0 + w * (fx + 0.1),
                         y0 + h * 0.6], fill=(150, 150, 155))
        d.ellipse([x0 + w * 0.55, y0 + h * 0.08, x0 + w * 0.75, y0 + h * 0.3],
                  fill=(255, 140, 30))
        d.ellipse([x0 + w * 0.6, y0 + h * 0.13, x0 + w * 0.7, y0 + h * 0.25],
                  fill=(255, 210, 90))
        d.ellipse([x0 + w * 0.3, y0 + h * 0.12, x0 + w * 0.5, y0 + h * 0.26],
                  fill=(120, 120, 125))
    elif kind == "gaza":
        d.rectangle([x0, y0 + h * 0.5, x1, y1], fill=(90, 85, 75))
        for bx, bh in [(0.08, 0.4), (0.3, 0.55), (0.55, 0.35), (0.75, 0.5)]:
            d.rectangle([x0 + w * bx, y1 - h * bh, x0 + w * (bx + 0.16), y1],
                        fill=(60, 58, 55))
        for sx in (0.25, 0.6):
            d.ellipse([x0 + w * sx, y0 + h * 0.08, x0 + w * (sx + 0.18),
                       y0 + h * 0.3], fill=(140, 135, 125))
    elif kind == "storm":
        d.rectangle([x0, y0, x1, y1], fill=(40, 48, 66))
        for sx, sy in [(0.25, 0.25), (0.6, 0.18), (0.8, 0.35)]:
            d.ellipse([x0 + w * sx, y0 + h * sy, x0 + w * (sx + 0.22),
                       y0 + h * (sy + 0.16)], fill=(70, 78, 96))
        d.line([x0 + w * 0.5, y0 + h * 0.35, x0 + w * 0.44, y0 + h * 0.55,
                x0 + w * 0.52, y0 + h * 0.55, x0 + w * 0.44, y0 + h * 0.78],
               fill=(255, 230, 90), width=3)
        for rx in (0.15, 0.35, 0.7, 0.9):
            d.line([x0 + w * rx, y0 + h * 0.6, x0 + w * rx, y0 + h * 0.85],
                   fill=(140, 170, 210), width=2)
    elif kind == "chip":
        d.rectangle([x0, y0, x1, y1], fill=(14, 60, 44))
        for i in range(4):
            d.line([x0 + 6, y0 + 10 + i * 11, x1 - 6, y0 + 10 + i * 11],
                   fill=(30, 110, 80), width=2)
        d.rectangle([cx - 16, cy - 14, cx + 16, cy + 14], fill=(20, 20, 24),
                    outline=GOLD, width=2)
        f = F(9, bold=True)
        center(d, cx - 16, cx + 16, cy - 5, "NV", f, GOLD_L)
    elif kind == "ebola":
        d.rectangle([x0, y0, x1, y1], fill=(200, 220, 215))
        d.rectangle([cx - 22, y0 + h * 0.25, cx + 22, y1 - 10], fill=WHITE,
                    outline=RED, width=2)
        d.rectangle([cx - 4, y0 + h * 0.32, cx + 4, y0 + h * 0.58], fill=RED)
        d.rectangle([cx - 12, y0 + h * 0.4, cx + 12, y0 + h * 0.5], fill=RED)
        for sx, sy in [(0.15, 0.2), (0.85, 0.25), (0.8, 0.75)]:
            d.ellipse([x0 + w * sx - 5, y0 + h * sy - 5, x0 + w * sx + 5,
                       y0 + h * sy + 5], fill=RED)
    elif kind == "mecca":
        d.rectangle([x0, y0, x1, y1], fill=(30, 70, 50))
        flags = [(0.12, RED), (0.42, (20, 90, 60)), (0.72, (30, 120, 60))]
        for fx, col in flags:
            d.rectangle([x0 + w * fx, y0 + h * 0.2, x0 + w * (fx + 0.18),
                         y0 + h * 0.55], fill=col, outline=WHITE, width=1)
        d.arc([x0 + w * 0.25, y0 + h * 0.55, x0 + w * 0.75, y0 + h * 0.95],
              200, 340, fill=GOLD_L, width=4)
    elif kind == "latvia":
        d.rectangle([x0, y0, x1, y1], fill=(18, 40, 70))
        for r in (14, 24, 34):
            d.arc([cx - r, cy - r, cx + r, cy + r], 200, 340, fill=(120, 200, 140),
                  width=2)
        _drone(d, cx + w * 0.22, y0 + h * 0.25, 7, (220, 220, 210))
        d.polygon([(x0 + w * 0.6, y0 + h * 0.7), (x0 + w * 0.85, y0 + h * 0.62),
                   (x0 + w * 0.6, y0 + h * 0.8)], fill=(200, 200, 190))
    elif kind == "factory":
        d.rectangle([x0, y0 + h * 0.55, x1, y1], fill=(70, 70, 76))
        d.rectangle([x0 + w * 0.12, y0 + h * 0.35, x0 + w * 0.5, y0 + h * 0.6],
                    fill=(50, 50, 56))
        for fx in (0.55, 0.7):
            d.rectangle([x0 + w * fx, y0 + h * 0.18, x0 + w * (fx + 0.07),
                         y0 + h * 0.6], fill=(90, 90, 96))
        d.ellipse([x0 + w * 0.52, y0 + h * 0.06, x0 + w * 0.68, y0 + h * 0.2],
                  fill=(150, 150, 155))
        d.ellipse([x0 + w * 0.78, y0 + h * 0.05, x0 + w * 0.85, y0 + h * 0.3],
                  fill=(255, 140, 40))
    elif kind == "blackout":
        d.rectangle([x0, y0, x1, y1], fill=(10, 12, 26))
        for bx, bh in [(0.1, 0.5), (0.32, 0.65), (0.55, 0.45), (0.76, 0.6)]:
            d.rectangle([x0 + w * bx, y1 - h * bh, x0 + w * (bx + 0.14), y1],
                        fill=(24, 26, 44))
        d.rectangle([x0 + w * 0.36, y1 - h * 0.5, x0 + w * 0.42, y1 - h * 0.4],
                    fill=(255, 220, 120))
        d.line([x0 + w * 0.7, y0 + h * 0.1, x0 + w * 0.62, y0 + h * 0.35,
                x0 + w * 0.72, y0 + h * 0.35, x0 + w * 0.62, y0 + h * 0.6],
               fill=(255, 230, 90), width=3)
    elif kind == "boats":
        d.rectangle([x0, y0 + h * 0.55, x1, y1], fill=(30, 90, 140))
        d.rectangle([x0, y0, x1, y0 + h * 0.55], fill=(250, 240, 220))
        for bx, by in [(0.15, 0.6), (0.45, 0.68), (0.72, 0.58)]:
            d.polygon([(x0 + w * bx, y0 + h * by), (x0 + w * (bx + 0.16),
                        y0 + h * by), (x0 + w * (bx + 0.08), y0 + h * (by + 0.12))],
                      fill=(120, 70, 40))
            d.line([x0 + w * (bx + 0.08), y0 + h * by, x0 + w * (bx + 0.08),
                    y0 + h * (by - 0.16)], fill=(60, 60, 60), width=2)


# ---------------------------------------------------------------- map
def _in_poly(x, y, poly):
    inside, n = False, len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi) + xi):
            inside = not inside
        j = i
    return inside


def draw_map(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(238, 228, 204),
                outline=LINE, width=1)
    lon0, lon1, lat0, lat1 = -170, 190, 78, -58
    step = 5
    lon = lon0
    while lon <= lon1:
        lat = lat0
        while lat >= lat1:
            if any(_in_poly(lon, lat, c) for c in CONTINENTS):
                px = x0 + (lon - lon0) / (lon1 - lon0) * (x1 - x0)
                py = y0 + (lat0 - lat) / (lat0 - lat1) * (y1 - y0)
                d.ellipse([px - 1.4, py - 1.4, px + 1.4, py + 1.4],
                          fill=(150, 128, 92))
            lat -= step
        lon += step
    for num, lon, lat, label in PINS:
        px = x0 + (lon - lon0) / (lon1 - lon0) * (x1 - x0)
        py = y0 + (lat0 - lat) / (lat0 - lat1) * (y1 - y0)
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED,
                  outline=WHITE, width=1)
        f = F(8, bold=True)
        s = str(num)
        d.text((px - tw(d, s, f) / 2, py - 5), s, font=f, fill=WHITE)
    return (x0, y0, x1, y1)


# ---------------------------------------------------------------- render
def render():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    max_font = 0

    # header: kicker row
    y = 12
    f_kick = F(13, bold=True)
    d.text((M, y), "THE WORLD IN ONE DAY", font=f_kick, fill=NAVY)
    s = "38 STORIES \u00b7 6 REGIONS"
    d.text((W - M - tw(d, s, f_kick), y), s, font=f_kick, fill=RED)
    d.line([M, y + 20, W - M, y + 20], fill=NAVY, width=2)

    # giant serif date: largest text on the page
    f_date, sz_date = fit(d, "Friday 27 November 2026", 58, W - 2 * M,
                          serif=True, bold=True)
    max_font = sz_date
    y = 36
    w1 = tw(d, "Friday ", f_date)
    d.text((M, y), "Friday ", font=f_date, fill=NAVY)
    d.text((M + w1, y), "27 November 2026", font=f_date, fill=RED)
    assert tw(d, "Friday 27 November 2026", f_date) <= W - 2 * M

    # strip: 6 big numbers
    y = 100
    cw = (W - 2 * M) / 6
    d.rectangle([M, y, W - M, y + 48], fill=NAVY)
    for i, (num, lab) in enumerate(NUMBERS):
        x0 = M + i * cw
        f_n, sz_n = fit(d, num, 26, cw - 10, bold=True)
        assert sz_n < max_font, "number strip must not outsize the date"
        center(d, x0, x0 + cw, y + 2, num, f_n, GOLD_L)
        f_l = F(8, bold=True)
        center(d, x0, x0 + cw, y + 30, lab, f_l, WHITE)
        if i:
            d.line([x0, y + 6, x0, y + 42], fill=(90, 110, 150), width=1)

    # region bar
    y = 152
    total = sum(n for _, n, _ in REGIONS)
    x = M
    f_r = F(10, bold=True)
    for name, n, col in REGIONS:
        seg = (W - 2 * M) * n / total
        d.rectangle([x, y, x + seg - 1, y + 20], fill=col)
        lab = f"{name} {n}"
        f_lab, _ = fit(d, lab, 10, seg - 6, bold=True)
        center(d, x, x + seg - 1, y + 4, lab, f_lab, WHITE)
        x += seg

    # UTC strip: only the verified time
    y = 176
    f_u = F(11, bold=True)
    d.text((M, y), "THE DAY IN UTC", font=f_u, fill=NAVY)
    f_u2 = F(11)
    d.text((M + tw(d, "THE DAY IN UTC  ", f_u), y),
           "01:00 \u00b7 NZ OFFICIAL COUNT RELEASED (14:00 NZDT)",
           font=f_u2, fill=INK)
    d.line([M, y + 16, W - M, y + 16], fill=LINE, width=1)

    # heroes: 3 equal columns, art on top
    hy, hh = 200, 228
    hw = (W - 2 * M - 16) / 3
    for i, hero in enumerate(HEROES):
        x0 = M + i * (hw + 8)
        x1 = x0 + hw
        d.rectangle([x0, hy, x1, hy + hh], fill=PAPER, outline=LINE, width=1)
        scene(d, hero["scene"], x0 + 1, hy + 1, x1 - 1, hy + 92,
              hero["art_fill"])
        num_f = F(13, bold=True)
        d.ellipse([x0 + 8, hy + 8, x0 + 28, hy + 28], fill=RED)
        s = str(hero["num"])
        d.text((x0 + 18 - tw(d, s, num_f) / 2, hy + 10), s, font=num_f,
               fill=WHITE)
        bw = badge(d, x1 - 34, hy + 100, hero["code"],
                   RED if hero["code"] == "CL" else
                   (GREEN if hero["code"] == "C" else NAVY2))
        f_tag = F(9, bold=True)
        d.text((x0 + 8, hy + 100), hero["tag"], font=f_tag, fill=RED)
        yy = hy + 116
        for ln in wrap(d, hero["head"], F(13, serif=True, bold=True), hw - 16):
            d.text((x0 + 8, yy), ln, font=F(13, serif=True, bold=True),
                   fill=NAVY)
            yy += 16
        yy += 2
        for ln in wrap(d, hero["deck"], F(10), hw - 16):
            d.text((x0 + 8, yy), ln, font=F(10), fill=INK)
            yy += 13
        yy += 3
        f_w = F(8, bold=True)
        for ln in wrap(d, hero["why"], f_w, hw - 16):
            d.text((x0 + 8, yy), ln, font=f_w, fill=GREY)
            yy += 11
        f_src = F(8)
        d.text((x0 + 8, hy + hh - 14), "Source: " + hero["src"], font=f_src,
               fill=GREY)
        assert yy <= hy + hh - 16, f"hero {hero['num']} overflow"
    return img, d, max_font


def render_cards(d):
    cy0 = 436
    ch, cw = 116, (W - 2 * M - 24) / 4
    art_h = 48
    assert art_h / ch >= 0.40, "card art must be >=40% of card height"
    for r in range(3):
        for c in range(4):
            card = CARDS[r * 4 + c]
            x0 = M + c * (cw + 8)
            y0 = cy0 + r * (ch + 6)
            x1, y1 = x0 + cw, y0 + ch
            d.rectangle([x0, y0, x1, y1], fill=PAPER, outline=LINE, width=1)
            scene(d, card["scene"], x0 + 1, y0 + 1, x1 - 1, y0 + art_h,
                  (30, 50, 80))
            num_f = F(11, bold=True)
            d.ellipse([x0 + 6, y0 + 6, x0 + 22, y0 + 22], fill=NAVY)
            s = str(card["num"])
            d.text((x0 + 14 - tw(d, s, num_f) / 2, y0 + 8), s, font=num_f,
                   fill=WHITE)
            badge(d, x1 - 30, y0 + art_h + 4, card["code"],
                  RED if card["code"] == "CL" else
                  (GREEN if card["code"] == "C" else NAVY2))
            f_tag = F(8, bold=True)
            d.text((x0 + 6, y0 + art_h + 5), card["tag"], font=f_tag, fill=RED)
            yy = y0 + art_h + 17
            f_head, _ = fit(d, card["head"], 11, cw - 12, serif=True, bold=True)
            d.text((x0 + 6, yy), card["head"], font=f_head, fill=NAVY)
            yy += 13
            deck_lines = wrap(d, card["deck"], F(9), cw - 12)[:2]
            assert len(wrap(d, card["deck"], F(9), cw - 12)) <= 2, \
                f"card {card['num']} deck too long"
            for ln in deck_lines:
                d.text((x0 + 6, yy), ln, font=F(9), fill=INK)
                yy += 11
            d.text((x0 + 6, y1 - 12), "Source: " + card["src"], font=F(8),
                   fill=GREY)
            assert yy <= y1 - 13, f"card {card['num']} overflow"


def render_bottom(d):
    # map (left) + ALSO (right)
    y0, hgt = 816, 104
    map_w = 300
    draw_map(d, M, y0, M + map_w, y0 + hgt)
    f_mt = F(10, bold=True)
    d.text((M, y0 - 16), "WHERE IT HAPPENED", font=f_mt, fill=NAVY)
    ax0 = M + map_w + 14
    ax1 = W - M
    d.text((ax0, y0 - 16), "ALSO ON FRIDAY \u2014 23 MORE STORIES",
           font=f_mt, fill=NAVY)
    col_w = (ax1 - ax0 - 10) / 2
    row_h = 9
    for i, (num, code, txt) in enumerate(ALSO):
        col = i // 12
        row = i % 12
        x = ax0 + col * (col_w + 10)
        yy = y0 + row * row_h
        bw = badge(d, x, yy, code,
                   RED if code == "CL" else
                   (GREEN if code == "C" else NAVY2))
        line = f"{num}. {txt}"
        f_line, _ = fit(d, line, 9, col_w - bw - 4)
        d.text((x + bw + 3, yy), line, font=f_line, fill=INK)
        assert tw(d, line, f_line) <= col_w - bw - 3, f"ALSO {num} too long"


def render_datecheck(d):
    y0, hgt = 926, 56
    d.rectangle([M, y0, W - M, y0 + hgt], fill=PAPER, outline=RED, width=2)
    f_t = F(10, bold=True)
    d.text((M + 8, y0 + 5), "DATE CHECK \u2014 LEFT OUT ON PURPOSE (NOT 27 NOV)",
           font=f_t, fill=RED)
    f_i = F(9)
    left = ["\u2022 " + t for t in DATE_LEFT]
    for i, t in enumerate(left):
        col, row = i // 4, i % 4
        d.text((M + 8 + col * 330, y0 + 22 + row * 10), t, font=f_i, fill=INK)
    d.line([M + 668, y0 + 5, M + 668, y0 + hgt - 5], fill=LINE, width=1)
    d.text((M + 676, y0 + 5), "NOT YET", font=f_t, fill=RED)
    for i, t in enumerate(DATE_NOTYET):
        d.text((M + 676, y0 + 22 + i * 10), "\u2022 " + t, font=f_i, fill=INK)


def main():
    # pin coordinates must sit on the city they label (lon/lat windows)
    _pin_windows = {1: (28, 33, 48, 52), 2: (2, 6, 49, 52),
                    3: (172, 177, -43, -40), 4: (54, 58, 25, 28),
                    5: (119, 123, 29, 33), 6: (40, 45, 15, 19),
                    7: (33, 36, 30, 33), 8: (-76, -72, 39, 42),
                    9: (13, 17, -6, -3), 10: (31, 35, 38, 41),
                    11: (22, 26, 55, 58), 12: (35, 40, 52, 56),
                    13: (31, 35, 43, 46), 14: (-20, -16, 26, 29),
                    15: (114, 118, 38, 41)}
    for _num, _lon, _lat, _lab in PINS:
        _lo0, _lo1, _la0, _la1 = _pin_windows[_num]
        assert _lo0 <= _lon <= _lo1 and _la0 <= _lat <= _la1, \
            f"pin {_num} ({_lab}) off its city"
    img, d, max_font = render()
    render_cards(d)
    render_bottom(d)
    render_datecheck(d)
    # HOW SURE legend + footer
    y = 988
    f_h = F(9, bold=True)
    d.text((M, y), "HOW SURE:", font=f_h, fill=NAVY)
    legend = ("OFFICIAL = authority on the record \u00b7 CONFIRMED = 2+ outlets "
              "\u00b7 REPORTED = 1 outlet \u00b7 CLAIM = one side, unverified")
    d.text((M + tw(d, "HOW SURE:  ", f_h), y), legend, font=F(9), fill=INK)
    y = 1000
    f_f = F(8)
    foot = ("Sources: Kyiv Post \u00b7 Reuters \u00b7 AP \u00b7 BBC \u00b7 RNZ \u00b7 Electoral "
            "Commission NZ \u00b7 Brief Daily \u00b7 Argus \u00b7 OpenChronicle \u00b7 "
            "Microsoft. Scenes are drawn illustrations, not photographs. "
            "Compiled after Friday 27 Nov 2026 ended in UTC.")
    for ln in wrap(d, foot, f_f, W - 2 * M):
        d.text((M, y), ln, font=f_f, fill=GREY)
        y += 10
    assert y <= H - 2, "footer overflow"
    # final asserts
    assert len(HEROES) + len(CARDS) + len(ALSO) == 38, "story count must be 38"
    assert len(NUMBERS) == 6, "strip must hold 6 numbers"
    assert sum(n for _, n, _ in REGIONS) == 38, "region counts must sum to 38"
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, optimize=True)
    data = open(out, "rb").read()
    print("entry.png", len(data), "bytes", img.size,
          "sha256", hashlib.sha256(data).hexdigest())
    assert len(data) <= 1048576, "over 1 MiB"
    assert img.size == (1024, 1024)


if __name__ == "__main__":
    main()
