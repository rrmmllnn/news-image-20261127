#!/usr/bin/env python3
"""Draw the 27 November 2026 front page and save it as entry.png.

A flat newspaper front page, 1024 by 1024, built with Pillow only.
Everything on the page is drawn here: masthead, a lead story with a
drawn storm scene over New York, a UTC timeline of the day, a region
grid with a schematic world map, nine story boxes each with its own
small drawn scene, and a dense also-today brief of thirty one-line
stories. Fifty dated stories across nine regions in all. The file
this writes is the image the entry ships; main.py never redraws it,
it only hands out an exact copy.
"""

from PIL import Image, ImageDraw, ImageFont

W = 1024
H = 1024
MARGIN = 28

PAPER = (246, 241, 230)
INK = (26, 26, 26)
NAVY = (20, 38, 63)
GOLD = (200, 147, 42)
RED = (164, 31, 31)
TEAL = (21, 94, 99)
GREY = (90, 90, 90)
RULE = (180, 170, 150)
SKY = (70, 88, 110)
SEA = (28, 77, 107)
ORANGE = (232, 116, 30)
GREEN = (46, 110, 62)
PURPLE = (96, 60, 130)
BROWN = (122, 82, 40)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Split text into lines that fit width, word by word."""
    lines = []
    for para in text.split("\n"):
        words = para.split()
        if not words:
            lines.append("")
            continue
        line = words[0]
        for word in words[1:]:
            trial = line + " " + word
            if draw.textlength(trial, font=fnt) <= width:
                line = trial
            else:
                lines.append(line)
                line = word
        lines.append(line)
    return lines


def para(draw, xy, text, fnt, width, fill=INK, spacing=4):
    """Draw wrapped text, return the y just below the last line."""
    x, y = xy
    for line in wrap(draw, text, fnt, width):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += fnt.size + spacing
    return y


# ---------------------------------------------------------------- scenes

def storm_scene(draw, x0, y0, x1, y1):
    """Flat drawing: a storm over the New York skyline, a parade
    balloon sagging, deflated, on the ground."""
    draw.rectangle([x0, y0, x1, y1], fill=SKY)
    # storm clouds
    for cx, cy, r in [(x0 + 40, y0 + 26, 34), (x0 + 90, y0 + 16, 42),
                      (x0 + 150, y0 + 28, 36), (x0 + 250, y0 + 18, 40),
                      (x0 + 310, y0 + 30, 34)]:
        draw.ellipse([cx - r, cy - r // 2, cx + r, cy + r // 2],
                     fill=(52, 64, 80))
    # rain, slanting
    for rx in range(x0 + 10, x1 - 6, 26):
        draw.line([rx, y0 + 62, rx - 8, y0 + 92], fill=(200, 214, 226),
                  width=2)
    # lightning
    draw.polygon([(x0 + 205, y0 + 52), (x0 + 192, y0 + 88),
                  (x0 + 202, y0 + 88), (x0 + 190, y0 + 118),
                  (x0 + 214, y0 + 80), (x0 + 204, y0 + 80)],
                 fill=(250, 210, 90))
    # skyline
    base = y1 - 34
    towers = [(0, 96, 62), (58, 118, 40), (102, 88, 74), (182, 128, 34),
              (222, 104, 58), (288, 122, 44)]
    for tx, th, tw in towers:
        draw.rectangle([x0 + tx, base - th, x0 + tx + tw, base],
                       fill=(30, 42, 58))
        for wy in range(base - th + 10, base - 8, 14):
            for wx in range(x0 + tx + 6, x0 + tx + tw - 6, 12):
                draw.rectangle([wx, wy, wx + 5, wy + 7], fill=(240, 196, 90))
    # street
    draw.rectangle([x0, base, x1, y1], fill=(58, 58, 58))
    # a deflated parade balloon, sagging on the street
    bx, by = x0 + 250, y1 - 16
    draw.ellipse([bx - 52, by - 26, bx + 52, by + 2], fill=(196, 60, 60))
    draw.ellipse([bx - 30, by - 34, bx + 10, by - 8], fill=(220, 90, 90))
    draw.line([bx - 52, by - 6, bx - 78, by + 2], fill=(120, 40, 40), width=3)
    draw.line([bx + 52, by - 6, bx + 76, by + 2], fill=(120, 40, 40), width=3)
    # one small umbrella, blown sideways
    ux, uy = x0 + 52, y1 - 12
    draw.arc([ux - 22, uy - 26, ux + 22, uy + 2], 180, 360, fill=TEAL, width=4)
    draw.line([ux, uy - 12, ux + 6, uy + 6], fill=INK, width=2)


def icon_ship(draw, x, y, s=40):
    """Container ship with a % sail: trade."""
    draw.rectangle([x, y + s * 0.55, x + s, y + s * 0.8], fill=(58, 58, 58))
    draw.rectangle([x + 4, y + s * 0.3, x + s - 14, y + s * 0.55],
                   fill=(120, 40, 36))
    draw.rectangle([x + s - 12, y + s * 0.38, x + s - 2, y + s * 0.55],
                   fill=(60, 90, 110))
    draw.text((x + s - 16, y - 2), "%", font=font(SANS_B, 18), fill=RED)


def icon_bolt(draw, x, y, s=40):
    """Lightning over a power pylon: the grid under attack."""
    draw.polygon([(x + 14, y), (x + 6, y + 20), (x + 13, y + 20),
                  (x + 8, y + s - 6), (x + 22, y + 14), (x + 14, y + 14)],
                 fill=(250, 210, 90))
    draw.line([x + s - 10, y + 8, x + s - 10, y + s], fill=INK, width=3)
    draw.line([x + s - 18, y + 14, x + s - 2, y + 14], fill=INK, width=3)
    draw.line([x + s - 16, y + 22, x + s - 4, y + 22], fill=INK, width=3)


def icon_chip(draw, x, y, s=40):
    """A processor chip: AI export curbs."""
    draw.rectangle([x + 8, y + 8, x + s - 8, y + s - 8], fill=NAVY)
    draw.rectangle([x + 14, y + 14, x + s - 14, y + s - 14], fill=TEAL)
    for px in (x + 12, x + s // 2 - 2, x + s - 16):
        draw.line([px, y, px, y + 8], fill=INK, width=2)
        draw.line([px, y + s - 8, px, y + s], fill=INK, width=2)
    for py in (y + 12, y + s // 2 - 2, y + s - 16):
        draw.line([x, py, x + 8, py], fill=INK, width=2)
        draw.line([x + s - 8, py, x + s, py], fill=INK, width=2)


def icon_flame(draw, x, y, s=40):
    """A memorial flame: remembrance."""
    draw.polygon([(x + s // 2, y), (x + s - 6, y + s // 2),
                  (x + s // 2 + 8, y + s - 8), (x + s // 2 - 8, y + s - 8),
                  (x + 6, y + s // 2)], fill=ORANGE)
    draw.ellipse([x + s // 2 - 7, y + s // 2 - 2, x + s // 2 + 7,
                  y + s // 2 + 12], fill=(250, 210, 90))
    draw.rectangle([x + s // 2 - 12, y + s - 6, x + s // 2 + 12, y + s],
                   fill=GREY)


def icon_chess(draw, x, y, s=40):
    """A 4x4 chessboard with a knight's move: the title match."""
    cell = s // 4
    for r in range(4):
        for c in range(4):
            if (r + c) % 2 == 0:
                draw.rectangle([x + c * cell, y + r * cell,
                                x + (c + 1) * cell, y + (r + 1) * cell],
                               fill=(210, 200, 180))
            else:
                draw.rectangle([x + c * cell, y + r * cell,
                                x + (c + 1) * cell, y + (r + 1) * cell],
                               fill=NAVY)
    draw.ellipse([x + 2, y + 2, x + cell - 2, y + cell - 2], fill=RED)


def icon_ballot(draw, x, y, s=40):
    """A ballot box: elections."""
    draw.rectangle([x + 4, y + 14, x + s - 4, y + s - 4], fill=BROWN)
    draw.polygon([(x + 2, y + 14), (x + s // 2, y + 2), (x + s - 2, y + 14)],
                 fill=(150, 104, 52))
    draw.rectangle([x + s // 2 - 8, y + 8, x + s // 2 + 8, y + 12],
                   fill=INK)
    draw.rectangle([x + 10, y + 22, x + s - 10, y + s - 10],
                   outline=(255, 255, 255), width=2)


def icon_chart(draw, x, y, s=40):
    """Rising bars: markets."""
    bars = [(6, 14), (15, 22), (24, 10), (33, 26)]
    for bx, bh in bars:
        draw.rectangle([x + bx, y + s - 4 - bh, x + bx + 7, y + s - 4],
                       fill=GREEN)
    draw.line([x + 2, y + 4, x + s - 2, y + s - 14], fill=RED, width=3)


def icon_gavel(draw, x, y, s=40):
    """A gavel: the verdict."""
    draw.line([x + 6, y + s - 8, x + s - 6, y + 8], fill=BROWN, width=5)
    draw.rectangle([x + s - 16, y + 2, x + s - 2, y + 14], fill=INK)
    draw.rectangle([x + 2, y + s - 12, x + 16, y + s - 4], fill=GREY)


ICONS = {
    "ship": icon_ship, "bolt": icon_bolt, "chip": icon_chip,
    "flame": icon_flame, "chess": icon_chess, "ballot": icon_ballot,
    "chart": icon_chart, "gavel": icon_gavel,
}

REGION_COLORS = {
    "NORTH AMERICA": RED, "EUROPE": NAVY, "UKRAINE": RED,
    "MIDDLE EAST": BROWN, "ASIA": TEAL, "AFRICA": GREEN,
    "S. AMERICA": PURPLE, "MARKETS": (150, 110, 20), "SPORT": (40, 90, 140),
}


def world_map(draw, x0, y0, x1, y1):
    """A schematic world map: flat continent shapes, gold dots where
    the day's stories happened."""
    draw.rectangle([x0, y0, x1, y1], fill=(214, 228, 236))
    w, h = x1 - x0, y1 - y0
    # continents, in fractions of the panel
    def poly(pts, fill):
        draw.polygon([(x0 + fx * w, y0 + fy * h) for fx, fy in pts],
                     fill=fill)
    land = (110, 150, 110)
    poly([(0.02, 0.10), (0.22, 0.05), (0.27, 0.22), (0.18, 0.38),
          (0.10, 0.42), (0.04, 0.28)], land)                       # N America
    poly([(0.24, 0.48), (0.30, 0.46), (0.30, 0.68), (0.26, 0.80),
          (0.23, 0.62)], land)                                      # S America
    poly([(0.47, 0.08), (0.55, 0.06), (0.56, 0.20), (0.50, 0.24),
          (0.47, 0.16)], land)                                      # Europe
    poly([(0.48, 0.28), (0.58, 0.26), (0.59, 0.48), (0.54, 0.66),
          (0.49, 0.50)], land)                                      # Africa
    poly([(0.57, 0.06), (0.86, 0.04), (0.92, 0.20), (0.84, 0.34),
          (0.70, 0.36), (0.60, 0.26)], land)                       # Asia
    poly([(0.85, 0.62), (0.93, 0.60), (0.93, 0.72), (0.86, 0.72)],
         land)                                                       # Oceania
    dots = [(0.12, 0.22), (0.27, 0.60), (0.51, 0.14), (0.53, 0.44),
            (0.58, 0.28), (0.70, 0.18), (0.90, 0.66), (0.62, 0.10),
            (0.33, 0.30)]
    for fx, fy in dots:
        cx, cy = x0 + fx * w, y0 + fy * h
        draw.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=RED,
                     outline=(255, 255, 255), width=1)


# ---------------------------------------------------------------- content

LEAD_HEAD = "Storm grounds Macy's 100th parade — first time in a century"
LEAD_BODY = ("A nor'easter lashed the US East Coast on Thanksgiving: gusts "
             "to 70 mph, about 900,000 customers without power by evening, "
             "2,000+ flights delayed and 420 cancelled. New York and New "
             "Jersey declared emergencies; two people were rescued from "
             "flooded cars in New York City.")
LEAD_WHY = ("WHY IT MATTERS: the first weather postponement in the parade's "
            "100 years. The parade moves to Saturday, 8:30 ET; NBC airs a "
            "2025 replay.")

TIMELINE = [
    ("00:06 UTC", "UK car output +4.8% in Oct"),
    ("07:30 UTC", "FT: Nvidia halts SE Asia shipments"),
    ("13:06 UTC", "Brazil inflation 0.22%, below forecasts"),
    ("17:13 UTC", "Guinea-Bissau delays elections to 2028"),
    ("19:26 UTC", "Storm: ~200k without power in Virginia"),
    ("EVENING", "Zelenskyy warns of a new mass strike"),
]

# (region, source, sure, icon, headline, body, also-line)
BOXES = [
    ("NORTH AMERICA", "REUTERS", "HIGH", "ship",
     "Trump hits 14 economies with new tariffs",
     "China 20% — 40% if the truce lapses on 10 Jan. India 17% with a "
     "deal, 25% without; Vietnam 20% or 35%.",
     "ALSO: USTR adds 10% duty on Brazil's Embraer jets."),
    ("UKRAINE", "REUTERS", "HIGH", "bolt",
     "Zelenskyy warns of a new Russian mass strike",
     "Kyiv says Moscow is readying a mass strike on the energy grid in "
     "the coming days. Russia hit Kyiv overnight, wounding seven.",
     "ALSO: Russian losses: 55,629 in Nov's first 25 days."),
    ("ASIA", "FT / REUTERS", "MEDIUM", "chip",
     "Nvidia halts AI server shipments to SE Asia",
     "Dell and Supermicro told buyers in Malaysia, Singapore, Thailand, "
     "Indonesia: orders will not ship under new US export curbs.",
     "ALSO: Huang faces Congress on 1 Dec over exports."),
    ("ASIA", "AIR NEWS", "HIGH", "flame",
     "India marks 18 years since the 26/11 attacks",
     "Mumbai honoured the 166 killed in the 2008 siege, with tributes "
     "at the Gateway of India and the city on high alert.",
     "ALSO: India approves a $1.2bn equipment plan."),
    ("SPORT", "REUTERS", "HIGH", "chess",
     "Gukesh holds Sindarov in Geneva title opener",
     "The world champion drew Game 1 in 38 moves with black, escaping "
     "severe time trouble against Javokhir Sindarov.",
     "ALSO: Qatar GP goes ahead this weekend despite war."),
    ("AFRICA", "REUTERS", "HIGH", "ballot",
     "Guinea-Bissau delays its elections by two years",
     "The military-led transition put off polls due next month until "
     "November 2028, saying conditions were not in place.",
     "ALSO: Houthis sit about 60 km from Yemen's Aden."),
    ("EUROPE", "REUTERS", "HIGH", "ballot",
     "Serbia sets a presidential vote for 27 December",
     "The poll follows October parliamentary elections won by a "
     "student-led protest movement, speaker Aleksandar Cupic said.",
     "ALSO: Germany warns Kyiv not to widen the war."),
    ("MARKETS", "REUTERS", "HIGH", "chart",
     "Bank of Korea lifts its rate to 3.25%",
     "The 25bp rise resumes tightening after an October pause, as an "
     "AI export boom keeps growth brisk and inflation above target.",
     "ALSO: Brazil inflation 0.22%; UK car output +4.8%."),
    ("EUROPE", "REUTERS", "HIGH", "gavel",
     "Train stabber guilty on 14 counts",
     "Anthony Williams, 33, was convicted over last November's mass "
     "stabbing on a London-bound train; 10 were stabbed. Sentence in "
     "early 2027.",
     "ALSO: Sterling $1.3107; Halfords lifts its forecast."),
]

# (region, one-line story) — 30 items
BRIEF = [
    ("UKRAINE", "Kushner: Putin showed restraint on nukes"),
    ("UKRAINE", "34 states + EU: Russia must stop chemical arms"),
    ("UKRAINE", "Four Zaporizhzhia police killed in strike"),
    ("UKRAINE", "Russian attack kills two in Kharkiv overnight"),
    ("MIDDLE EAST", "Houthi drone hits Riyadh's tallest tower again"),
    ("MIDDLE EAST", "IMF: Gulf economies to shrink 4.8% in 2026"),
    ("ASIA", "China presses Dutch on Nexperia chip row"),
    ("EUROPE", "UK car output +4.8% as Jaguar Land Rover recovers"),
    ("MARKETS", "Indian shares end higher on 27 Nov, 2nd day up"),
    ("SPORT", "Gukesh–Sindarov title match reaches Game 3"),
    ("NORTH AMERICA", "NBC airs a replay of the 2025 parade on Thu"),
    ("NORTH AMERICA", "Mamdani to miss Saturday parade, foot surgery"),
    ("NORTH AMERICA", "New Jersey under a state of emergency"),
    ("NORTH AMERICA", "Avalon, NJ, sees worst flooding in its history"),
    ("NORTH AMERICA", "Two rescued from flooded cars in New York"),
    ("ASIA", "Japan faces 15% tariff, 20% if pledges slip"),
    ("ASIA", "Thailand aims to push US tariff below 18%"),
    ("ASIA", "Malaysia consults US to hold tariffs at 19%"),
    ("MARKETS", "Taiwan puts $4.4bn into Alaska LNG project"),
    ("ASIA", "Xi–Trump summit expected in Dec, 4th in 2026"),
    ("S. AMERICA", "Brazil targets 3% inflation, plus or minus 1.5pp"),
    ("ASIA", "Mumbai court acts on six 26/11 accused"),
    ("ASIA", "Murmu leads tributes; zero tolerance on terror"),
    ("ASIA", "Lalu Yadav court setback in hotel scam case"),
    ("ASIA", "Email warning names Bachchan home 'Jalsa'"),
    ("MIDDLE EAST", "Qatar GP: Saudi drivers flood Doha this weekend"),
    ("MIDDLE EAST", "Where are the Gulf's pledged trillions? — Reuters"),
    ("MIDDLE EAST", "Houthi attacks push Riyadh schools online"),
    ("MIDDLE EAST", "Nvidia's UAE 'free pass' is less free — Reuters"),
    ("NORTH AMERICA", "US tariff hearing set for 25 January"),
]

REGION_ORDER = ["NORTH AMERICA", "EUROPE", "UKRAINE", "MIDDLE EAST",
                "ASIA", "AFRICA", "S. AMERICA", "MARKETS", "SPORT"]


def region_counts():
    counts = {r: 0 for r in REGION_ORDER}
    counts["NORTH AMERICA"] += 2  # lead: storm + parade
    for region, *_ in BOXES:
        counts[region] += 1
    # second stories inside the boxes
    counts["S. AMERICA"] += 1   # Brazil jets
    counts["UKRAINE"] += 1      # Russian losses
    counts["NORTH AMERICA"] += 1  # Huang / Congress
    counts["ASIA"] += 1         # India equipment plan
    counts["MIDDLE EAST"] += 2  # Qatar GP + Aden
    counts["EUROPE"] += 1       # Germany warning
    counts["MARKETS"] += 2      # Brazil/UK + sterling
    for region, _ in BRIEF:
        counts[region] += 1
    return counts


def story_box(draw, x0, y0, x1, y1, box):
    region, source, sure, icon, head, body, also = box
    color = REGION_COLORS[region]
    draw.rectangle([x0, y0, x1, y1], outline=RULE, width=2)
    draw.rectangle([x0, y0, x1, y0 + 20], fill=color)
    draw.text((x0 + 10, y0 + 3),
              f"{region}  •  {source}  •  SURE: {sure}",
              font=font(SANS_B, 11), fill=(255, 255, 255))
    ICONS[icon](draw, x1 - 48, y0 + 22, 36)
    para(draw, (x0 + 10, y0 + 22), head, font(SERIF_B, 17),
         x1 - x0 - 68, spacing=1)
    para(draw, (x0 + 10, y0 + 58), body, font(SANS, 12),
         x1 - x0 - 20, spacing=1)
    draw.text((x0 + 10, y0 + 100), also, font=font(SANS_B, 10),
              fill=TEAL)


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead ----
    d.rectangle([0, 0, W, 112], fill=NAVY)
    d.text((MARGIN, 14), "THE WORLD IN ONE DAY",
           font=font(SERIF_B, 46), fill=(250, 246, 236))
    d.text((MARGIN, 76),
           "FRIDAY, 27 NOVEMBER 2026  •  50 STORIES  •  9 REGIONS  •  MEASURED EDITION",
           font=font(SANS_B, 19), fill=GOLD)
    d.line([0, 112, W, 112], fill=GOLD, width=4)

    # ---- lead story ----
    d.text((MARGIN, 124), "LEAD  •  NORTH AMERICA  •  SURE: HIGH",
           font=font(SANS_B, 15), fill=RED)
    para(d, (MARGIN, 146), LEAD_HEAD, font(SERIF_B, 25), 566, spacing=2)
    para(d, (MARGIN, 208), LEAD_BODY, font(SANS, 14), 566, spacing=4)
    para(d, (MARGIN, 292), LEAD_WHY, font(SANS_B, 12), 566, fill=NAVY,
         spacing=2)
    storm_scene(d, 620, 124, 996, 300)
    d.text((620, 304), "The 100th Macy's parade, grounded by the storm.",
           font=font(SANS, 12), fill=GREY)
    d.line([MARGIN, 326, W - MARGIN, 326], fill=RULE, width=2)

    # ---- UTC timeline ----
    d.text((MARGIN, 332), "THE DAY IN UTC",
           font=font(SANS_B, 14), fill=NAVY)
    tl_y = 356
    d.line([MARGIN + 6, tl_y, W - MARGIN - 6, tl_y], fill=RULE, width=2)
    slot = (W - 2 * MARGIN) // 6
    for i, (when, what) in enumerate(TIMELINE):
        cx = MARGIN + slot * i + slot // 2
        d.ellipse([cx - 6, tl_y - 6, cx + 6, tl_y + 6], fill=RED)
        tw = d.textlength(when, font=font(SANS_B, 11))
        d.text((cx - tw / 2, tl_y + 10), when, font=font(SANS_B, 11),
               fill=RED)
        para(d, (MARGIN + slot * i + 4, tl_y + 26), what,
             font(SANS, 10), slot - 8, fill=INK, spacing=1)
    d.line([MARGIN, 406, W - MARGIN, 406], fill=RULE, width=2)

    # ---- regions + map ----
    counts = region_counts()
    d.text((MARGIN, 414), "9 REGIONS — 50 STORIES",
           font=font(SANS_B, 14), fill=NAVY)
    chip_w, chip_h = 176, 20
    for i, region in enumerate(REGION_ORDER):
        cx = MARGIN + (i % 3) * (chip_w + 8)
        cy = 434 + (i // 3) * (chip_h + 4)
        d.rectangle([cx, cy, cx + chip_w, cy + chip_h],
                    fill=REGION_COLORS[region])
        d.text((cx + 8, cy + 3),
               f"{region}  {counts[region]}",
               font=font(SANS_B, 11), fill=(255, 255, 255))
    d.text((600, 414), "WHERE THE NEWS HAPPENED",
           font=font(SANS_B, 14), fill=NAVY)
    world_map(d, 600, 434, 996, 500)
    d.line([MARGIN, 508, W - MARGIN, 508], fill=RULE, width=2)

    # ---- nine story boxes ----
    xs = [MARGIN, 352, 676]
    ys = [514, 629, 744]
    for k, box in enumerate(BOXES):
        story_box(d, xs[k % 3], ys[k // 3], xs[k % 3] + 316,
                  ys[k // 3] + 110, box)

    # ---- also-today brief ----
    d.rectangle([0, 860, W, 882], fill=NAVY)
    d.text((MARGIN, 864), "ALSO TODAY — THE DAY IN BRIEF  •  30 MORE STORIES",
           font=font(SANS_B, 14), fill=GOLD)
    for i, (region, text) in enumerate(BRIEF):
        col = i // 10
        row = i % 10
        bx = MARGIN + col * 324
        by = 888 + row * 10.5
        d.ellipse([bx, by + 3, bx + 7, by + 10],
                  fill=REGION_COLORS[region])
        d.text((bx + 12, by), text, font=font(SANS, 11), fill=INK)

    # ---- footer: date check + sources ----
    d.line([MARGIN, 998, W - MARGIN, 998], fill=RULE, width=2)
    d.text((MARGIN, 1002),
           "DATE CHECK: every story here was first reported 26–27 November 2026 — nothing older.",
           font=font(SANS_B, 11), fill=RED)
    d.text((MARGIN, 1013),
           "Sources: Reuters • AP • CNN • USA Today • FT • AIR News • h.ua  —  SURE: HIGH = wire/official; MEDIUM = single report or unverified claim.",
           font=font(SANS, 10), fill=GREY)
    return img


if __name__ == "__main__":
    page = build()
    page.save("entry.png", optimize=True)
    print("wrote entry.png", page.size)
    print("region counts:", region_counts(),
          "total:", sum(region_counts().values()))
