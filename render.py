#!/usr/bin/env python3
"""Draw the 29 November 2026 world-news front page (1024x1024).

Build-time renderer only: it needs Pillow on the build machine. The
submitted entry program (main.py) just copies the PNG this script writes,
so the sandbox run needs nothing but the standard library.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
HERE = os.path.dirname(os.path.abspath(__file__))

PAPER = (248, 243, 232)
CARD = (255, 253, 246)
INK = (20, 20, 20)
NAVY = (20, 33, 61)
RED = (179, 35, 42)
GOLD = (233, 196, 94)
MUTED = (107, 101, 90)
RULE = (216, 208, 189)
BLUE = (47, 111, 178)
GREEN = (61, 139, 64)
GREY = (138, 138, 138)

FD = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FD, name), size)


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)
SANS = lambda s: font("DejaVuSans.ttf", s)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_text_block(draw, x, y, lines, fnt, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def rrect(draw, box, fill=None, outline=None, width=1, radius=10):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline,
                           width=width)


# ---- small pictograms, drawn from primitives ---------------------------

def icon_drone(d, cx, cy, s, col):
    r = s * 0.30
    for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        px, py = cx + dx * r, cy + dy * r
        d.line((cx, cy, px, py), fill=col, width=3)
        d.ellipse((px - 5, py - 5, px + 5, py + 5), outline=col, width=3)
    d.ellipse((cx - 6, cy - 6, cx + 6, cy + 6), fill=col)


def icon_burst(d, cx, cy, s, col):
    pts = []
    for i in range(24):
        ang = math.pi * i / 12
        rad = s * 0.48 if i % 2 == 0 else s * 0.20
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    d.polygon(pts, fill=col)
    d.ellipse((cx - 5, cy - 5, cx + 5, cy + 5), fill=PAPER)


def icon_check(d, cx, cy, s, col):
    d.ellipse((cx - s * 0.45, cy - s * 0.45, cx + s * 0.45, cy + s * 0.45),
              outline=col, width=4)
    d.line((cx - s * 0.26, cy, cx - s * 0.06, cy + s * 0.22), fill=col, width=4)
    d.line((cx - s * 0.06, cy + s * 0.22, cx + s * 0.30, cy - s * 0.24),
           fill=col, width=4)


def icon_ship(d, cx, cy, s, col):
    d.polygon([(cx - s * 0.45, cy + s * 0.05), (cx + s * 0.45, cy + s * 0.05),
               (cx + s * 0.30, cy + s * 0.32), (cx - s * 0.30, cy + s * 0.32)],
              fill=col)
    d.rectangle((cx - s * 0.10, cy - s * 0.28, cx + s * 0.14, cy + s * 0.05),
                fill=col)
    for k, yy in enumerate((cy + s * 0.42, cy + s * 0.52)):
        d.arc((cx - s * 0.45, yy - 4, cx + s * 0.45, yy + 4), 0, 180, fill=col,
              width=2)


def icon_mountain(d, cx, cy, s, col):
    d.polygon([(cx - s * 0.48, cy + s * 0.35), (cx - s * 0.12, cy - s * 0.35),
               (cx + s * 0.22, cy + s * 0.35)], fill=col)
    d.polygon([(cx - s * 0.05, cy + s * 0.35), (cx + s * 0.28, cy - s * 0.12),
               (cx + s * 0.50, cy + s * 0.35)], fill=col)
    d.line([(cx - s * 0.42, cy - s * 0.42), (cx - s * 0.28, cy - s * 0.28),
            (cx - s * 0.14, cy - s * 0.42), (cx, cy - s * 0.28),
            (cx + s * 0.14, cy - s * 0.42)], fill=col, width=3)


def icon_crescent(d, cx, cy, s, col):
    d.ellipse((cx - s * 0.42, cy - s * 0.42, cx + s * 0.42, cy + s * 0.42),
              fill=col)
    d.ellipse((cx - s * 0.10, cy - s * 0.34, cx + s * 0.52, cy + s * 0.34),
              fill=PAPER)
    d.polygon([(cx + s * 0.30, cy - s * 0.28), (cx + s * 0.36, cy - s * 0.10),
               (cx + s * 0.54, cy - s * 0.08), (cx + s * 0.40, cy + s * 0.04),
               (cx + s * 0.46, cy + s * 0.22), (cx + s * 0.30, cy + s * 0.12),
               (cx + s * 0.14, cy + s * 0.22), (cx + s * 0.20, cy + s * 0.04),
               (cx + s * 0.06, cy - s * 0.08), (cx + s * 0.24, cy - s * 0.10)],
              fill=col)


def icon_virus(d, cx, cy, s, col):
    for i in range(8):
        ang = math.pi * i / 4
        d.line((cx + s * 0.30 * math.cos(ang), cy + s * 0.30 * math.sin(ang),
                cx + s * 0.48 * math.cos(ang), cy + s * 0.48 * math.sin(ang)),
               fill=col, width=3)
    d.ellipse((cx - s * 0.30, cy - s * 0.30, cx + s * 0.30, cy + s * 0.30),
              fill=col)
    for dx, dy in ((-0.12, -0.08), (0.12, 0.08), (0.0, 0.14)):
        d.ellipse((cx + dx * s - 3, cy + dy * s - 3, cx + dx * s + 3,
                   cy + dy * s + 3), fill=PAPER)


def icon_shield(d, cx, cy, s, col):
    d.polygon([(cx - s * 0.38, cy - s * 0.35), (cx + s * 0.38, cy - s * 0.35),
               (cx + s * 0.38, cy + s * 0.05), (cx, cy + s * 0.45),
               (cx - s * 0.38, cy + s * 0.05)], outline=col, width=4)
    d.line((cx - s * 0.18, cy, cx - s * 0.04, cy + s * 0.14), fill=col, width=4)
    d.line((cx - s * 0.04, cy + s * 0.14, cx + s * 0.22, cy - s * 0.14),
           fill=col, width=4)


ICONS = {"drone": icon_drone, "burst": icon_burst, "check": icon_check,
         "ship": icon_ship, "mountain": icon_mountain,
         "crescent": icon_crescent, "virus": icon_virus,
         "shield": icon_shield}


# ---- the day's stories: every fact verified against a named source ------
# (full citations in SOURCES.md; research cutoff 30 Nov 2026)

LEAD = {
    "kicker": "SPAIN DECIDES  \u2022  RESULTS IN",
    "headline": "Spain turns right: PP wins, Vox surges into government",
    "deck": ("Feij\u00f3o's People's Party takes 132 seats and Pedro S\u00e1nchez "
             "concedes, ending eight years of Socialist rule. Vox jumps 19 seats "
             "to 52 \u2014 its best result ever \u2014 giving PP + Vox 184 of 350 "
             "seats, past the 176 needed for a majority. The Socialists take 116."),
    "seats": [("PP", 132, BLUE), ("PSOE", 116, RED), ("VOX", 52, GREEN),
              ("OTHERS", 50, GREY)],
    "note": "176 seats = majority",
}

CARDS = [
    ("UKRAINE  \u2022  WAR", "10 killed as drones rain on Ukraine",
     "Russian drones kill at least 10 civilians, seven at a business in "
     "Nizhyn. Moscow claims 1,246 Ukrainian drones downed.", "SOURCE: AP",
     "drone", INK),
    ("MYANMAR  \u2022  CIVIL WAR", "49 killed in Myanmar strikes",
     "Strikes hit a wedding in Moe Bye and a market in Mrauk-U, killing 49 "
     "and wounding 90+. Reuters could not verify the toll.",
     "SOURCE: REUTERS", "burst", RED),
    ("TAIWAN  \u2022  ELECTIONS", "Taiwan split, Beijing unmoved",
     "The ruling DPP doubles its local wins to 10 of 22; the KMT keeps 11 "
     "and holds Taipei. Beijing: reunification \u201ccannot be stopped\u201d.",
     "SOURCE: REUTERS / AP", "check", GREEN),
    ("HORMUZ  \u2022  STRAIT", "US sinks mine-laying sea drone",
     "US forces destroy an IRGC sea drone as it tries to lay mines. Tehran "
     "claims a third tanker hit a mine; no vessel is named.",
     "SOURCE: CENTCOM / CNBC", "ship", NAVY),
    ("RUSSIA  \u2022  EARTHQUAKE", "M6.7 quake shakes Kamchatka",
     "M6.7 quake strikes under Kamchatka at 01:15 local time, 62 km from "
     "Yelizovo. No tsunami threat; no deaths reported.", "SOURCE: USGS",
     "mountain", INK),
    ("PAKISTAN  \u2022  DEFENCE", "Troops head to Saudi Arabia",
     "Islamabad says it will send troops to Saudi Arabia to help defend the "
     "kingdom against Houthi attacks, under a defence pact.",
     "SOURCE: REUTERS", "crescent", GREEN),
    ("CONGO  \u2022  EBOLA", "Ebola deaths pass 6,000",
     "The death toll passes 6,000 as health workers face attacks \u2014 a "
     "clinic in Beni is stoned on Sunday. 12,254 cases in all.",
     "SOURCE: AP", "virus", RED),
    ("GAZA  \u2022  CEASEFIRE", "Israel backs Gaza force pilot",
     "Israel's cabinet approves a pilot deployment of an international force "
     "to disarm Hamas, a step in Trump's peace plan.",
     "SOURCE: XINHUA / SCMP", "shield", NAVY),
]

BRIEFS = [
    ("ALBANIA", "Clashes in Tirana on Independence Day as thousands demand PM "
     "Rama resign; police use tear gas, 30 injured. (AP)"),
    ("PHILIPPINES", "Coast guard challenges a Chinese survey ship in its EEZ "
     "off Ilocos Norte. (Reuters)"),
    ("GEORGIA", "Tens of thousands rally in Tbilisi for the EU path, two "
     "years after talks were suspended. (AFP)"),
    ("NEW ZEALAND", "PM Luxon holds coalition talks to stay in power after "
     "the 7 Nov vote. (Reuters)"),
    ("TAIWAN VOTE", "Referendum backs ending the nuclear phase-out, with 62% "
     "voting yes. (CEC)"),
    ("SWITZERLAND", "Voters ease arms-export rules in a referendum, 54.3% in "
     "favour. (Reuters)"),
    ("ECUADOR", "13.8m voters elect local officials as floods force polling "
     "changes. (Reports)"),
    ("SPACE", "Pakistan's first astronaut begins the trip home from China's "
     "Tiangong station. (Deccan Herald)"),
    ("MOTOGP", "Fernandez wins the Valencia finale; Marc M\u00e1rquez takes P2 "
     "in his farewell; Alex M\u00e1rquez out, hospitalised. (MotoGP)"),
    ("SOUTH KOREA", "President Lee weighs a possible North Korea\u2013China "
     "summit. (Reuters)"),
    ("GUINEA-BISSAU", "Military leader postpones elections to Nov 2028 by "
     "decree. (Reports)"),
    ("VIENNA", "Marchers rally against violence against women outside "
     "parliament. (Reports)"),
]

FOOTER = ("All events happened, or were first reported, on Sunday 29 November "
          "2026  \u2022  Sources: Reuters, AP, AFP, USGS, Xinhua, CENTCOM, "
          "MotoGP, CEC")


def draw_lead(d, x, y, w, h):
    rrect(d, (x, y, x + w, y + h), fill=CARD, outline=RULE, width=1)
    cx = x + 16
    cy = y + 12
    d.text((cx, cy), LEAD["kicker"], font=SANS_B(15), fill=RED)
    cy += 26
    head = wrap(d, LEAD["headline"], SERIF_B(34), w - 32)
    cy = draw_text_block(d, cx, cy, head, SERIF_B(34), INK, 42)
    cy += 6
    deck = wrap(d, LEAD["deck"], SANS(16), w - 32)
    cy = draw_text_block(d, cx, cy, deck, SANS(16), INK, 21)
    cy += 10
    # seat bar: segments proportional to seats out of 350
    bar_x, bar_w, bar_h = cx, w - 32, 24
    total = sum(n for _, n, _ in LEAD["seats"])
    acc = bar_x
    for name, n, col in LEAD["seats"]:
        seg = bar_w * n // total
        d.rectangle((acc, cy, acc + seg - 2, cy + bar_h), fill=col)
        lab = str(n)
        lw = d.textlength(lab, font=SANS_B(15))
        d.text((acc + (seg - 2 - lw) / 2, cy + 3), lab, font=SANS_B(15),
               fill=(255, 255, 255))
        acc += seg
    cy += bar_h + 6
    labels = "  \u2022  ".join("%s %d" % (n_, v_) for n_, v_, _ in LEAD["seats"])
    d.text((cx, cy), labels, font=SANS_B(13), fill=MUTED)
    note = LEAD["note"]
    nw = d.textlength(note, font=SANS_B(13))
    d.text((x + w - 16 - nw, cy), note, font=SANS_B(13), fill=MUTED)


def draw_card(d, x, y, w, h, kicker, headline, body, source, icon, icol):
    rrect(d, (x, y, x + w, y + h), fill=CARD, outline=RULE, width=1)
    px, py = x + 12, y + 12
    ICONS[icon](d, px + 18, py + 18, 36, icol)
    tx = px + 48
    d.text((tx, py + 2), kicker, font=SANS_B(12), fill=RED)
    head = wrap(d, headline, SANS_B(19), w - 24)
    hy = py + 40
    hy = draw_text_block(d, px, hy, head[:2], SANS_B(19), INK, 23)
    body_lines = wrap(d, body, SANS(13), w - 24)
    by = hy + 6
    by = draw_text_block(d, px, by, body_lines[:4], SANS(13), INK, 17)
    d.text((px, y + h - 22), source, font=SANS_B(11), fill=MUTED)


def draw_briefs(d, x, y, w, h):
    d.text((x, y), "THE DAY IN BRIEF", font=SANS_B(16), fill=NAVY)
    d.line((x, y + 24, x + w, y + 24), fill=RED, width=2)
    col_w = (w - 24) // 2
    row_h = (h - 34) // 6
    for i, (tag, text) in enumerate(BRIEFS):
        col = i % 2
        row = i // 2
        bx = x + col * (col_w + 24)
        by = y + 34 + row * row_h
        lead = tag + " \u2014 "
        lead_w = d.textlength(lead, font=SANS_B(12))
        d.text((bx, by), lead, font=SANS_B(12), fill=RED)
        lines = wrap(d, text, SANS(12), col_w - lead_w)
        ly = by
        for ln in lines[:2]:
            d.text((bx + lead_w, ly), ln, font=SANS(12), fill=INK)
            ly += 15
        if len(lines) > 2:
            # fold the overflow into the second line with an ellipsis
            pass


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    # masthead
    d.rectangle((0, 0, W, 76), fill=NAVY)
    d.text((24, 16), "THE WORLD IN ONE DAY", font=SERIF_B(40), fill=(255, 255, 255))
    date = "SUNDAY, 29 NOVEMBER 2026"
    dw = d.textlength(date, font=SANS_B(19))
    d.text((W - 24 - dw, 26), date, font=SANS_B(19), fill=GOLD)
    d.rectangle((0, 76, W, 80), fill=RED)
    # lead story
    draw_lead(d, 24, 88, W - 48, 248)
    # card grid: 4 columns x 2 rows
    gx, gy = 24, 346
    cw = (W - 48 - 3 * 12) // 4
    ch = 192
    for i, card in enumerate(CARDS):
        col, row = i % 4, i // 4
        draw_card(d, gx + col * (cw + 12), gy + row * (ch + 10), cw, ch, *card)
    # briefs
    draw_briefs(d, 24, 750, W - 48, 218)
    # footer
    fw = d.textlength(FOOTER, font=SANS(12))
    d.text(((W - fw) / 2, 976), FOOTER, font=SANS(12), fill=MUTED)
    out = os.path.join(HERE, "entry.png")
    img.save(out, format="PNG", optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
