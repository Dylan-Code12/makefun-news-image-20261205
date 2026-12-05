#!/usr/bin/env python3
"""Render the newspaper front page for Saturday 5 December 2026.

Draws a 1024x1024 newspaper front page with PIL: masthead + date, a
four-box flash ticker, a hero lead (Sarov blast) beside the Beirut lead,
a central world map with 17 numbered pins linked by thin lines to 7
regional anchor cards, six continent columns holding the remaining
21 stories, and a sources footer. Every fact comes from the verified
story list in the build brief (Reuters/AP/BBC/Al Jazeera/WSJ/UN wires,
5 Dec 2026). No network, no randomness, no timestamps: running this
script twice writes byte-identical PNGs.

Layout ("Tethered World-Map Hub"):
  masthead 12-118 | ticker 126-162 | hero 170-270
  map + anchors 278-566 | continent columns 574-958 | footer 964-996

Usage: python3 render.py [output.png]   (default: entry.png next to it)
"""
import hashlib
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- palette
PAPER = (247, 243, 234)
INK = (26, 26, 46)
RED = (185, 28, 28)
NAVY = (30, 58, 95)
CARD = (255, 255, 255)
BORDER = (216, 210, 196)
SEA = (217, 228, 236)
LAND = (46, 74, 99)
MUTED = (90, 86, 76)
LINE = (150, 152, 148)

# ---------------------------------------------------------------- fonts
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


F_TITLE = font(SERIF_B, 46)        # masthead
F_DATE = font(SANS_B, 26)          # date line
F_COUNT = font(SANS_B, 15)         # story-count line
F_TICKER = font(SANS_B, 13)        # flash ticker boxes
F_KICKER = font(SANS_B, 14)        # hero kickers
F_HERO_HEAD = font(SERIF_B, 25)    # Sarov headline
F_HERO_BODY = font(SANS, 15)       # Sarov body
F_BEIRUT_HEAD = font(SANS_B, 19)   # Beirut headline
F_BEIRUT_BODY = font(SANS, 14)     # Beirut body
F_ANCHOR_KICKER = font(SANS_B, 13)
F_ANCHOR_HEAD = font(SANS_B, 16)
F_ANCHOR_BODY = font(SANS, 13)
F_MAP_LABEL = font(SANS_B, 13)
F_PIN = font(SANS_B, 13)
F_COL_HEAD = font(SANS_B, 14)
F_STORY_HEAD = font(SANS_B, 16)
F_STORY_BODY = font(SANS, 13)
F_FOOTER = font(SANS, 14)

MIN_FONT_PX = 13  # smallest text anywhere in the image

# ---------------------------------------------------------------- content
TITLE = "THE WORLD IN ONE DAY"
DATE_LINE = "SATURDAY,  5  DECEMBER  2026"
COUNT_LINE = "30 VERIFIED STORIES  \u00b7  ALL 6 CONTINENTS  \u00b7  EVERY STORY WITH A NUMBER"

TICKER = [
    ("BTC $45,600 \u00b7 \u221219% IN 2 DAYS", RED, (255, 255, 255)),
    ("UN APPEAL $2.8BN \u00b7 AFRICA", NAVY, (255, 255, 255)),
    ("BOLTON: 6 MONTHS IN PRISON", INK, (255, 255, 255)),
    ("BEIRUT: 3 SOLDIERS HIT", CARD, RED),
]

HERO_KICKER = "RUSSIA  \u00b7  THE LEAD"
HERO_HEADLINE = "Blast kills 5 at Russia's nuclear arms centre"
HERO_BODY = (
    "Powder charge self-detonated at a conventional-munitions shop in "
    "Sarov; officials say no radiation, no public threat. "
    "2nd loss of 5 staff in 7 years."
)

BEIRUT_KICKER = "LEBANON"
BEIRUT_HEADLINE = "Grenade wounds 3 soldiers on Beirut airport road"
BEIRUT_BODY = "13 arrested overnight; Hezbollah \u2018Friday of Rage\u2019 after prayers."

# (number, kicker, headline, body, pin lon/lat or None, side)
# Left column cards are taller (3 cards); right column cards shorter (4).
ANCHORS_LEFT = [
    (3, "3 \u00b7 MARKETS", "Bitcoin crashes below $48,000",
     "\u221219% in 2 days to $45,600", None),
    (4, "4 \u00b7 USA", "First Army execution in 65 years",
     "Hasan killed 13 in 2009", (-97.8, 31.1)),
    (5, "5 \u00b7 MIDEAST", "Gaza camps flood; UN seeks $2.8bn",
     "Rains flood camps; famine aid", (34.5, 31.5)),
]
ANCHORS_RIGHT = [
    (6, "Kyiv missiles kill 2, injure 17", "Dniprovskyi homes hit", (30.5, 50.5)),
    (7, "Bolton jailed: 6 months", "Ex-Trump adviser, 78", (-77.0, 38.9)),
    (8, "TSMC bets $365bn on Arizona", "Chip investment soars", (-112.1, 33.4)),
    (9, "Russia lost record 68,104", "in Nov; gains under 20 sq km", (48.0, 47.0)),
]

# (number, headline, body) — the story number prefixes the headline so it
# matches the numbered map pins. Headline (with its "N. " prefix) wraps to
# at most 2 lines at 16px bold in the full column width; body is a single
# line of at most ~21 chars at 13px. Strings were sized against measured
# DejaVu widths so the renderer never truncates.
COLUMNS = [
    ("N. AMERICA", [
        (10, "US jobs fall 6,000", "Jobless 4.0%"),
        (11, "Huang faces House Dec 10", "Classified hearing"),
        (12, "Trump pardons Holiday", "1947 drug case"),
        (13, "F-16 downed", "Hormuz; pilot saved"),
    ]),
    ("S. AMERICA", [
        (14, "Gonz\u00e1lez back in Caracas", "2+ years in exile"),
        (15, "Brazil shrinks 0.4%", "Rate 13.75%"),
        (16, "Mercosur ends Dec 4", "Argentina chairs"),
    ]),
    ("EUROPE", [
        (17, "Germany summons envoy", "Drone hit embassy"),
        (18, "2 envoys summoned", "Moscow; fake row"),
        (19, "Ukraine drone week", "1,960; 33 killed"),
    ]),
    ("MIDEAST & AFRICA", [
        (20, "3 tankers hit by mines", "US struck sea drone"),
        (21, "Iraq: crowds fill Tahrir Sq", "Tens of thousands"),
        (22, "Israel kills 6 near Syria zone", "Fired at drone first"),
        (23, "Tunisia: 23 migrants drown", "Boat sinks"),
    ]),
    ("ASIA", [
        (24, "Kim returns from China", "Beijing + Tianjin"),
        (25, "Hong Kong: 3 jailed for life", "Choi murder case"),
        (26, "Yoon cut to 23 years", "Drone case"),
        (27, "India: 33% women's quota", "Women's reservation"),
        (28, "Chess: 41-move draw", "Sindarov leads by 2"),
    ]),
    ("OCEANIA", [
        (29, "Papua riots kill 64", "Thousands displaced"),
        (30, "NZ seizes $31.6M cocaine", "11 arrested"),
    ]),
]

FOOTER = (
    "Sources: AP \u00b7 Reuters \u00b7 BBC \u00b7 Al Jazeera \u00b7 WSJ \u00b7 UN"
    " \u2014 Saturday 5 December 2026"
)

# Simplified world map as (lon_min, lon_max, lat_min, lat_max) blocks.
LAND_BLOCKS = [
    (-168, -95, 60, 70), (-125, -66, 49, 60), (-125, -66, 25, 49),
    (-117, -87, 15, 32), (-92, -77, 8, 15),
    (-80, -35, 0, 12), (-75, -35, -25, 0), (-73, -53, -55, -25),
    (-10, 40, 36, 60), (5, 30, 60, 71), (-5, 2, 50, 59),
    (-17, 35, 15, 32), (-17, 42, 0, 15), (42, 51, 0, 12), (12, 35, -35, 0),
    (40, 90, 60, 70), (100, 180, 60, 70), (40, 135, 50, 60),
    (35, 60, 12, 42),
    (68, 89, 20, 35), (72, 89, 8, 28), (95, 105, 5, 28),
    (75, 135, 20, 53), (95, 141, -11, 6), (129, 145, 31, 45),
    (113, 153, -39, -11), (166, 178, -47, -34),
]

# Numbered pins on the map: (story number, lon, lat) plus, for the dense
# Europe / Middle East clusters, a display position (dlon, dlat) the pin
# is drawn at, with a thin leader to its true spot, so no two pins
# overlap. Display positions were checked pairwise: every pair of pin
# centres is at least 22px apart (pin radius 11).
PINS = [
    (1, 43.3, 54.9, None, None),    # Sarov
    (2, 35.5, 33.9, 34.0, 40.0),    # Beirut
    (4, -97.8, 31.1, None, None),   # Fort Hood, Texas
    (5, 34.5, 31.5, 30.0, 26.0),    # Gaza
    (6, 30.5, 50.5, 24.0, 53.0),    # Kyiv
    (7, -77.0, 38.9, None, None),   # Washington DC
    (8, -112.1, 33.4, -118.0, 36.0),  # Arizona
    (9, 48.0, 47.0, 56.0, 46.0),    # eastern front
    (14, -66.9, 10.5, None, None),  # Caracas
    (15, -47.9, -15.8, None, None), # Brasilia
    (20, 56.3, 26.6, 60.0, 23.0),   # Strait of Hormuz
    (21, 44.4, 33.3, 49.0, 34.0),   # Baghdad
    (23, 10.2, 36.8, None, None),   # Tunis
    (24, 116.4, 39.9, None, None),  # Beijing
    (25, 114.2, 22.3, None, None),  # Hong Kong
    (27, 77.2, 28.6, None, None),   # Delhi
    (29, 138.9, -4.1, None, None),  # Wamena, Papua
    (30, 174.8, -36.9, None, None), # Auckland
]

# ---------------------------------------------------------------- layout
W, H = 1024, 1024
M = 24                       # outer margin
CW = W - 2 * M               # 976 content width

TICKER_Y, TICKER_H = 126, 36
HERO_Y, HERO_H = 170, 100
MAP_Y, MAP_H = 278, 288
COLS_Y, COLS_H = 574, 384
FOOTER_Y = 970

MAP_X0, MAP_X1 = 258, 766    # central map panel
MAP_LABEL_Y = 284
MAP_AX0, MAP_AY0 = 262, 298  # map drawing area
MAP_AX1, MAP_AY1 = 762, 560
CARD_L_X0, CARD_L_X1 = M, 250
CARD_R_X0, CARD_R_X1 = 774, W - M
CARD_L_H, CARD_L_GAP = 90, 9
CARD_R_H, CARD_R_GAP = 66, 8

COL_GAP = 8
COL_W = (CW - 5 * COL_GAP) // 6   # 156
COL_HEAD_H = 26
ROW_H, ROW_GAP = 67, 3
ROWS_Y0 = COLS_Y + COL_HEAD_H + 6

WARNINGS = []


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_lines(draw, text, fnt, max_w, max_lines, where):
    """Wrap text to at most max_lines; truncate the last line with an
    ellipsis and record a warning if anything had to be cut."""
    lines = wrap(draw, text, fnt, max_w)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        last = lines[-1]
        while last and draw.textlength(last + "\u2026", font=fnt) > max_w:
            last = last[:-1]
        lines[-1] = last + "\u2026"
        WARNINGS.append("%s truncated: %r" % (where, text))
    return lines


def text_center(draw, cx, y, text, fnt, fill):
    draw.text((cx, y), text, font=fnt, fill=fill, anchor="ma")


def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead ----
    text_center(d, W // 2, 12, TITLE, F_TITLE, INK)
    d.line([(M, 66), (W - M, 66)], fill=RED, width=4)
    text_center(d, W // 2, 74, DATE_LINE, F_DATE, RED)
    text_center(d, W // 2, 104, COUNT_LINE, F_COUNT, NAVY)

    # ---- flash ticker: four boxes ----
    box_w = (CW - 3 * 8) // 4
    for i, (text, bg, fg) in enumerate(TICKER):
        x0 = M + i * (box_w + 8)
        d.rectangle([x0, TICKER_Y, x0 + box_w, TICKER_Y + TICKER_H],
                    fill=bg, outline=RED if bg == CARD else bg, width=1)
        if d.textlength(text, font=F_TICKER) > box_w - 8:
            WARNINGS.append("ticker too wide: %r" % text)
        text_center(d, x0 + box_w // 2, TICKER_Y + 10, text, F_TICKER, fg)

    # ---- hero: Sarov (left, biggest) + Beirut (right) ----
    hero_x1 = 648
    d.text((M, HERO_Y + 2), HERO_KICKER, font=F_KICKER, fill=RED)
    head_lines = fit_lines(d, HERO_HEADLINE, F_HERO_HEAD, hero_x1 - M, 1,
                           "hero headline")
    d.text((M, HERO_Y + 20), head_lines[0], font=F_HERO_HEAD, fill=INK)
    body_lines = fit_lines(d, HERO_BODY, F_HERO_BODY, hero_x1 - M, 2,
                           "hero body")
    y = HERO_Y + 54
    for ln in body_lines:
        d.text((M, y), ln, font=F_HERO_BODY, fill=INK)
        y += 18
    d.line([(660, HERO_Y + 4), (660, HERO_Y + HERO_H - 4)], fill=BORDER,
           width=1)
    bx = 672
    bw = W - M - bx
    d.text((bx, HERO_Y + 2), BEIRUT_KICKER, font=F_KICKER, fill=RED)
    b_head = fit_lines(d, BEIRUT_HEADLINE, F_BEIRUT_HEAD, bw, 2,
                       "beirut headline")
    y = HERO_Y + 20
    for ln in b_head:
        d.text((bx, y), ln, font=F_BEIRUT_HEAD, fill=INK)
        y += 22
    b_body = fit_lines(d, BEIRUT_BODY, F_BEIRUT_BODY, bw, 2, "beirut body")
    for ln in b_body:
        d.text((bx, y), ln, font=F_BEIRUT_BODY, fill=INK)
        y += 17

    # ---- map panel + anchor cards ----
    d.rectangle([MAP_X0, MAP_Y, MAP_X1, MAP_Y + MAP_H],
                fill=SEA, outline=BORDER, width=1)
    d.text((MAP_X0 + 8, MAP_LABEL_Y), "WHERE THE DAY HAPPENED",
           font=F_MAP_LABEL, fill=NAVY)

    def project(lon, lat):
        x = MAP_AX0 + (lon + 180.0) / 360.0 * (MAP_AX1 - MAP_AX0)
        yy = MAP_AY0 + (85.0 - lat) / 145.0 * (MAP_AY1 - MAP_AY0)
        return x, yy

    for lon0, lon1, lat0, lat1 in LAND_BLOCKS:
        x0, y0 = project(lon0, lat1)
        x1, y1 = project(lon1, lat0)
        d.rectangle([x0, y0, x1, y1], fill=LAND)

    # thin tether lines from anchor cards to their pins (drawn first so
    # the pins sit on top of them)
    pin_by_num = {}
    for num, lon, lat, dlon, dlat in PINS:
        pin_by_num[num] = project(dlon if dlon is not None else lon,
                                  dlat if dlat is not None else lat)
    for num, _k, _h, _b, pin in ANCHORS_LEFT:
        if pin is None:
            continue
        idx = [a[0] for a in ANCHORS_LEFT].index(num)
        cy = MAP_Y + idx * (CARD_L_H + CARD_L_GAP) + CARD_L_H // 2
        px, py = pin_by_num[num]
        d.line([(CARD_L_X1, cy), (px, py)], fill=LINE, width=1)
    for num, _h, _b, pin in ANCHORS_RIGHT:
        idx = [a[0] for a in ANCHORS_RIGHT].index(num)
        cy = MAP_Y + idx * (CARD_R_H + CARD_R_GAP) + CARD_R_H // 2
        px, py = pin_by_num[num]
        d.line([(CARD_R_X0, cy), (px, py)], fill=LINE, width=1)

    # numbered pins (with a leader line + dot to the true spot where the
    # pin was offset to avoid overlap)
    for num, lon, lat, dlon, dlat in PINS:
        x, y = pin_by_num[num]
        if dlon is not None:
            tx, ty = project(lon, lat)
            d.line([(x, y), (tx, ty)], fill=LINE, width=1)
            d.ellipse([tx - 3, ty - 3, tx + 3, ty + 3], fill=RED)
        d.ellipse([x - 11, y - 11, x + 11, y + 11], fill=RED,
                  outline=(255, 255, 255), width=2)
        d.text((x, y), str(num), font=F_PIN, fill=(255, 255, 255),
               anchor="mm")
    d.text((MAP_X1 - 8, MAP_AY1 - 16), "Pins numbered by story",
           font=F_MAP_LABEL, fill=NAVY, anchor="ra")

    # left anchor cards (taller, with kicker)
    for i, (num, kicker, head, body, _pin) in enumerate(ANCHORS_LEFT):
        y0 = MAP_Y + i * (CARD_L_H + CARD_L_GAP)
        d.rectangle([CARD_L_X0, y0, CARD_L_X1, y0 + CARD_L_H],
                    fill=CARD, outline=BORDER, width=1)
        d.rectangle([CARD_L_X0, y0, CARD_L_X0 + 5, y0 + CARD_L_H], fill=RED)
        tx = CARD_L_X0 + 14
        tw = CARD_L_X1 - tx - 8
        d.text((tx, y0 + 5), kicker, font=F_ANCHOR_KICKER, fill=RED)
        head_lines = fit_lines(d, head, F_ANCHOR_HEAD, tw, 2,
                               "anchor %d head" % num)
        ly = y0 + 22
        for ln in head_lines:
            d.text((tx, ly), ln, font=F_ANCHOR_HEAD, fill=INK)
            ly += 19
        body_lines = fit_lines(d, body, F_ANCHOR_BODY, tw, 1,
                               "anchor %d body" % num)
        d.text((tx, y0 + 62), body_lines[0], font=F_ANCHOR_BODY, fill=MUTED)

    # right anchor cards (shorter, headline + one body line)
    for i, (num, head, body, _pin) in enumerate(ANCHORS_RIGHT):
        y0 = MAP_Y + i * (CARD_R_H + CARD_R_GAP)
        d.rectangle([CARD_R_X0, y0, CARD_R_X1, y0 + CARD_R_H],
                    fill=CARD, outline=BORDER, width=1)
        d.rectangle([CARD_R_X0, y0, CARD_R_X0 + 5, y0 + CARD_R_H], fill=NAVY)
        tx = CARD_R_X0 + 14
        tw = CARD_R_X1 - tx - 8
        head_lines = fit_lines(d, head, F_ANCHOR_HEAD, tw, 2,
                               "anchor %d head" % num)
        ly = y0 + 6
        for ln in head_lines:
            d.text((tx, ly), ln, font=F_ANCHOR_HEAD, fill=INK)
            ly += 19
        body_lines = fit_lines(d, body, F_ANCHOR_BODY, tw, 1,
                               "anchor %d body" % num)
        d.text((tx, y0 + 46), body_lines[0], font=F_ANCHOR_BODY, fill=MUTED)

    # ---- continent columns ----
    for ci, (name, stories) in enumerate(COLUMNS):
        x0 = M + ci * (COL_W + COL_GAP)
        d.rectangle([x0, COLS_Y, x0 + COL_W, COLS_Y + COL_HEAD_H], fill=NAVY)
        d.text((x0 + 8, COLS_Y + 5), name, font=F_COL_HEAD,
               fill=(255, 255, 255))
        for ri, (num, head, body) in enumerate(stories):
            y0 = ROWS_Y0 + ri * (ROW_H + ROW_GAP)
            tx = x0 + 4
            tw = COL_W - 8
            head_lines = fit_lines(d, "%d. %s" % (num, head), F_STORY_HEAD,
                                   tw, 2, "story %d head" % num)
            ly = y0 + 2
            for ln in head_lines:
                d.text((tx, ly), ln, font=F_STORY_HEAD, fill=INK)
                ly += 19
            body_lines = fit_lines(d, body, F_STORY_BODY, tw, 1,
                                   "story %d body" % num)
            d.text((tx, ly), body_lines[0], font=F_STORY_BODY, fill=MUTED)

    # ---- footer ----
    d.line([(M, 964), (W - M, 964)], fill=BORDER, width=1)
    if d.textlength(FOOTER, font=F_FOOTER) > CW:
        WARNINGS.append("footer too wide: %r" % FOOTER)
    text_center(d, W // 2, FOOTER_Y, FOOTER, F_FOOTER, MUTED)

    # ---- single-line width guards ----
    if d.textlength(TITLE, font=F_TITLE) > CW:
        WARNINGS.append("masthead title too wide")
    if d.textlength(DATE_LINE, font=F_DATE) > CW:
        WARNINGS.append("date line too wide")
    if d.textlength(COUNT_LINE, font=F_COUNT) > CW:
        WARNINGS.append("count line too wide")

    return img


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "entry.png")
    img = render()
    img.save(out, format="PNG")
    size = os.path.getsize(out)
    digest = hashlib.sha256(open(out, "rb").read()).hexdigest()
    n_stories = 2 + len(ANCHORS_LEFT) + len(ANCHORS_RIGHT) + sum(
        len(s) for _n, s in COLUMNS)
    print("wrote %s  %d bytes  sha256 %s" % (out, size, digest))
    print("stories: hero 2 + anchors %d + columns %d = %d"
          % (len(ANCHORS_LEFT) + len(ANCHORS_RIGHT),
             sum(len(s) for _n, s in COLUMNS), n_stories))
    print("continents: %d" % len(COLUMNS))
    print("min font size: %d px" % MIN_FONT_PX)
    if WARNINGS:
        print("WARNINGS (%d):" % len(WARNINGS))
        for w in WARNINGS:
            print("  TRUNCATED " + w)
        sys.exit(2)
    if size > 1_048_576:
        print("ERROR: over the 1 MiB limit")
        sys.exit(3)
    print("no truncation warnings; size OK")


if __name__ == "__main__":
    main()
