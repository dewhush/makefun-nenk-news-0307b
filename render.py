#!/usr/bin/env python3
"""Front page renderer: 'The World in One Image' (v2, clean-room)."""
import os
from functools import lru_cache
from typing import Dict, List, Sequence, Tuple

from PIL import Image, ImageDraw, ImageFont

CANVAS = 1024
PNG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
FONT_ROOT = "/usr/share/fonts/truetype/dejavu/"
SERIF_B = "DejaVuSerif-Bold.ttf"
SANS_R = "DejaVuSans.ttf"
SANS_B = "DejaVuSans-Bold.ttf"

BG = (9, 9, 11)
PANEL = (19, 20, 24)
CARD = (23, 24, 28)
TEXT = (241, 237, 229)
MUTED = (163, 159, 151)
DIM = (106, 103, 98)
ACCENT = (207, 41, 45)
ACCENT_DARK = (112, 24, 28)
HAIRLINE = (55, 55, 59)
GRIDLINE = (49, 50, 55)
CHART_FILL = (40, 18, 21)
BODY = (198, 194, 187)

PAD = 34
EIGHT_MIB = 1024 * 1024


@lru_cache(maxsize=None)
def font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_ROOT + name, size)


def span(draw: ImageDraw.ImageDraw, s: str, f) -> float:
    return draw.textlength(s, font=f)


def wrap_lines(draw, s: str, f, limit: float) -> List[str]:
    out: List[str] = []
    for chunk in s.split("\n"):
        row = ""
        for token in chunk.split():
            joined = token if not row else f"{row} {token}"
            if span(draw, joined, f) <= limit:
                row = joined
                continue
            if row:
                out.append(row)
            if span(draw, token, f) > limit:
                raise ValueError(f"unbreakable token {token!r}")
            row = token
        if row:
            out.append(row)
    if len(out) >= 2 and span(draw, out[-1], f) < 0.3 * limit:
        out = balance_tail(draw, out, f, limit)
    return out


def balance_tail(draw, rows: List[str], f, limit: float) -> List[str]:
    """Nudge the last word pair apart so the final line is not a stub."""
    words = (rows[-2] + " " + rows[-1]).split()
    best, best_score = None, -1.0
    for cut in range(1, len(words)):
        one = " ".join(words[:cut])
        two = " ".join(words[cut:])
        w1, w2 = span(draw, one, f), span(draw, two, f)
        if w1 > limit or w2 > limit:
            continue
        score = min(w1, w2)
        if score > best_score:
            best, best_score = (one, two), score
    return rows[:-2] + list(best) if best else rows


def pick_text(draw, s: str, name: str, sizes: Sequence[int], limit: float,
              max_rows: int, leading: float):
    """Largest font in `sizes` whose wrapping uses at most `max_rows`."""
    for size in sizes:
        f = font(name, size)
        rows = wrap_lines(draw, s, f, limit)
        if len(rows) <= max_rows:
            return f, rows, int(size * leading)
    raise ValueError(f"no fit for {s[:48]!r} in {max_rows} rows")


def pick_one(draw, s: str, name: str, sizes: Sequence[int], limit: float):
    for size in sizes:
        f = font(name, size)
        if span(draw, s, f) <= limit:
            return f
    raise ValueError(f"no fit for line {s[:48]!r}")


def pick_common(draw, texts: Sequence[str], name: str, sizes: Sequence[int],
                limit: float, max_rows: int, leading: float):
    """One size that wraps every string within the row cap."""
    for size in sizes:
        f = font(name, size)
        if all(len(wrap_lines(draw, t, f, limit)) <= max_rows for t in texts):
            return f, int(size * leading)
    raise ValueError(f"no common fit for {len(texts)} strings")


def letters(draw, xy, s: str, f, color, gap: float) -> float:
    x, y = xy
    for glyph in s:
        draw.text((x, y), glyph, font=f, fill=color)
        x += span(draw, glyph, f) + gap
    return x


def letters_w(draw, s: str, f, gap: float) -> float:
    return sum(span(draw, g, f) for g in s) + gap * max(0, len(s) - 1)


def kicker(draw, x: float, y: float, s: str, f, color, gap: float = 1.9) -> None:
    letters(draw, (x, y), s, f, color, gap)


# ------------------------------------------------------------------ data
MAST = "THE WORLD IN ONE IMAGE"
DATE = "Sunday, 6 December 2026"

LEAD = {
    "kicker": "MARKETS",
    "badge": "LEAD STORY",
    "headline": "Bitcoin below $50,000 Sunday as AI-encryption fears grip markets",
    "blurb": ("Bitcoin held near $44,618 Sunday after a 10% Saturday fall, about half "
              "its value this year, on fears AI could break encryption. Strategy slid "
              "9.6% Friday; the iShares Bitcoin Trust ETF closed at its lowest since "
              "February 2024."),
    "credit": "Barron's / CoinDesk",
    "chart_caption": "BITCOIN DAILY CLOSE",
    "closes": [("Dec 2", 58935), ("Dec 3", 52853), ("Dec 4", 45500), ("Dec 5", 44618)],
    "ticks": [45000, 50000, 55000, 60000],
    "floor": 42000,
    "ceiling": 62000,
}

NEWS = [
    ("PAKISTAN",
     "Militants kill five, seize hostages at Reko Diq gold mine",
     "Barrick's copper-gold mine in Balochistan; about two dozen hostages held, "
     "hundreds rescued.",
     "Reuters"),
    ("CHINA",
     "Truck fire in Fujian highway tunnel kills 26",
     "State media report the toll; the driver was arrested after the expressway blaze.",
     "CCTV / Al Jazeera"),
    ("MIDDLE EAST",
     "US F-16 crashes near Strait of Hormuz; pilot rescued",
     "Iran says friendly fire downed the jet; two tankers caught fire off the UAE "
     "after attacks.",
     "ABC News"),
    ("UNITED STATES",
     "Army to execute Fort Hood gunman by firing squad",
     "Nidal Hasan is the first US military execution since 1945; the Supreme Court "
     "refused a delay.",
     "BBC"),
    ("CLIMATE",
     "UN: this El Niño is the strongest on record",
     "WMO: strongest since records began in 1950, driving floods and drought.",
     "WMO"),
    ("ECONOMY",
     "US employers cut 6,000 jobs in November",
     "Payrolls fell vs. 90,000 expected; AI worries hit stocks (S&P 500 -1.47%).",
     "US Labor Dept. via One Turn"),
]
STORY_CREDIT = "· 6 Dec 2026"


# ------------------------------------------------------------------ blocks
def draw_masthead(d: ImageDraw.ImageDraw) -> int:
    usable = CANVAS - 2 * PAD
    title = pick_one(d, MAST, SERIF_B, range(58, 39, -1), usable)
    asc, desc = title.getmetrics()
    d.text((CANVAS / 2, 30 + (asc - desc) / 2), MAST, font=title, fill=TEXT,
           anchor="mm")
    y = 30 + asc + desc // 2 + 6

    df = font(SANS_R, 17)
    dw = letters_w(d, DATE, df, 0.7)
    letters(d, ((CANVAS - dw) / 2, y + 8), DATE, df, MUTED, 0.7)
    y += 8 + 22 + 10

    d.rectangle([PAD, y, CANVAS - PAD, y + 4], fill=ACCENT)
    d.rectangle([PAD, y + 7, CANVAS - PAD, y + 8], fill=ACCENT_DARK)
    return y + 8 + 12


def draw_lead(d: ImageDraw.ImageDraw, top: int, height: int) -> None:
    left, right = PAD, CANVAS - PAD
    bottom = top + height
    d.rounded_rectangle([left, top, right, bottom], radius=12, fill=PANEL,
                        outline=HAIRLINE)
    d.rectangle([left + 1, top + 1, left + 7, bottom - 1], fill=ACCENT)

    x = left + 22
    y = top + 15

    kf = font(SANS_B, 16)
    kicker(d, x, y, LEAD["kicker"], kf, ACCENT, 2.2)
    kw = letters_w(d, LEAD["kicker"], kf, 2.2)
    bf = font(SANS_B, 12)
    bw = letters_w(d, LEAD["badge"], bf, 1.1) + 14
    bx = x + kw + 16
    d.rounded_rectangle([bx, y - 1, bx + bw, y + 19], radius=3,
                        outline=ACCENT_DARK)
    letters(d, (bx + 7, y + 3), LEAD["badge"], bf, TEXT, 1.1)
    y += 25

    head_font, head_rows, head_step = pick_text(
        d, LEAD["headline"], SERIF_B, range(42, 23, -1), right - 22 - x, 2, 1.12)
    for row in head_rows:
        d.text((x, y), row, font=head_font, fill=TEXT)
        y += head_step
    y += 6

    credit_font = font(SANS_R, 13)
    credit_y = bottom - 15 - 15
    d.line([x, credit_y - 8, right - 22, credit_y - 8], fill=HAIRLINE)
    d.text((x, credit_y), f"Source: {LEAD['credit']} · 6 Dec 2026",
           font=credit_font, fill=MUTED)

    gap = 20
    split = left + int((right - left) * 0.55)
    text_w = split - gap - x
    body_font, body_rows, body_step = pick_text(
        d, LEAD["blurb"], SANS_R, range(16, 12, -1), text_w, 4, 1.4)
    b = y
    for row in body_rows:
        d.text((x, b), row, font=body_font, fill=BODY)
        b += body_step
    if b > credit_y - 10:
        raise ValueError("lead summary collides with source")

    chart_box = (split + 6, y, right - 22, credit_y - 6)
    if chart_box[3] - chart_box[1] < 80:
        raise ValueError("lead chart too short")
    draw_chart(d, chart_box)


def draw_chart(d: ImageDraw.ImageDraw, box: Tuple[int, int, int, int]) -> None:
    x0, y0, x1, y1 = box
    d.text((x0, y0), LEAD["chart_caption"], font=font(SANS_B, 11), fill=MUTED)

    plot_l = x0 + 32
    plot_r = x1 - 2
    plot_t = y0 + 18
    plot_b = y1 - 26
    lo, hi = LEAD["floor"], LEAD["ceiling"]

    def project(v: float) -> float:
        return plot_b - (v - lo) / (hi - lo) * (plot_b - plot_t)

    axis_font = font(SANS_R, 9)
    for tick in LEAD["ticks"]:
        gy = round(project(tick))
        d.line([plot_l, gy, plot_r, gy], fill=GRIDLINE)
        d.text((plot_l - 4, gy), f"{tick // 1000}k", font=axis_font, fill=DIM,
               anchor="rm")

    closes = LEAD["closes"]
    last = len(closes) - 1
    xs = [plot_l + (plot_r - plot_l) * i / last for i in range(len(closes))]
    ys = [project(v) for _, v in closes]

    d.polygon(list(zip(xs, ys)) + [(plot_r, plot_b), (plot_l, plot_b)],
              fill=CHART_FILL)
    d.line(list(zip(xs, ys)), fill=ACCENT, width=3, joint="curve")
    d.line([plot_l, plot_b, plot_r, plot_b], fill=HAIRLINE)

    value_font = font(SANS_B, 10)
    day_font = font(SANS_R, 9)
    for i, ((day, value), px, py) in enumerate(zip(closes, xs, ys)):
        mark = TEXT if i == last else (222, 218, 211)
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=mark,
                  outline=ACCENT, width=2)
        anchor = "la" if i == 0 else "ra" if i == last else "ma"
        d.text((px, plot_b + 4), f"${value:,}", font=value_font, fill=mark,
               anchor=anchor)
        d.text((px, plot_b + 15), day, font=day_font, fill=MUTED, anchor=anchor)


def card_metrics(d: ImageDraw.ImageDraw, text_w: float) -> Dict[str, tuple]:
    return {
        "kicker": pick_one(d, "UNITED STATES", SANS_B, range(13, 9, -1), text_w),
        "headline": pick_common(d, [row[1] for row in NEWS], SERIF_B,
                                range(23, 15, -1), text_w, 2, 1.14),
        "blurb": pick_common(d, [row[2] for row in NEWS], SANS_R,
                             range(13, 11, -1), text_w, 2, 1.37),
    }


def draw_card(d: ImageDraw.ImageDraw, item: tuple, box: Tuple[int, int, int, int],
              metrics: Dict[str, tuple]) -> None:
    x0, y0, x1, y1 = box
    d.rounded_rectangle([x0, y0, x1, y1], radius=8, fill=CARD, outline=HAIRLINE)
    d.rectangle([x0, y0 + 6, x0 + 4, y1 - 6], fill=ACCENT)

    x = x0 + 13
    text_w = x1 - 12 - x
    y = y0 + 9

    kfont = metrics["kicker"]
    kicker(d, x, y, item[0], kfont, ACCENT, 1.7)
    y += 17

    hfont, hstep = metrics["headline"]
    for row in wrap_lines(d, item[1], hfont, text_w):
        d.text((x, y), row, font=hfont, fill=TEXT)
        y += hstep
    y += 3

    bfont, bstep = metrics["blurb"]
    for row in wrap_lines(d, item[2], bfont, text_w):
        d.text((x, y), row, font=bfont, fill=BODY)
        y += bstep

    src_y = y1 - 9 - 13
    if y > src_y - 6:
        raise ValueError(f"card overflow: {item[0]}")
    d.line([x, src_y - 6, x1 - 12, src_y - 6], fill=HAIRLINE)
    d.text((x, src_y), f"Source: {item[3]} {STORY_CREDIT}", font=font(SANS_R, 11),
           fill=DIM)


def draw_footer(d: ImageDraw.ImageDraw, top: int) -> None:
    d.line([PAD, top, CANVAS - PAD, top], fill=HAIRLINE)
    d.rectangle([PAD, top + 3, PAD + 64, top + 5], fill=ACCENT)
    f = font(SANS_R, 11)
    left = "SEVEN STORIES  ·  ALL 6 DEC 2026  ·  SOURCES AS CREDITED"
    right = "PAGE 1 OF 1"
    letters(d, (PAD, top + 14), left, f, DIM, 0.6)
    rw = letters_w(d, right, font(SANS_B, 11), 0.6)
    letters(d, (CANVAS - PAD - rw, top + 14), right, font(SANS_B, 11), MUTED, 0.6)


def build() -> None:
    canvas = Image.new("RGB", (CANVAS, CANVAS), BG)
    d = ImageDraw.Draw(canvas)

    mast_bottom = draw_masthead(d)
    footer_top = CANVAS - 58
    grid_bottom = footer_top - 16

    lead_top = mast_bottom + 12
    lead_h = 288
    draw_lead(d, lead_top, lead_h)

    grid_top = lead_top + lead_h + 12
    columns, rows = 2, 3
    gap_x, gap_y = 20, 12
    cw = (CANVAS - 2 * PAD - gap_x) // columns
    ch = (grid_bottom - grid_top - gap_y * (rows - 1)) // rows
    if ch < 140:
        raise ValueError(f"grid cell too short: {ch}px")

    metrics = card_metrics(d, cw - 25)
    for idx, item in enumerate(NEWS):
        col, row = idx % columns, idx // columns
        x0 = PAD + col * (cw + gap_x)
        y0 = grid_top + row * (ch + gap_y)
        draw_card(d, item, (x0, y0, x0 + cw, y0 + ch), metrics)

    draw_footer(d, footer_top)

    canvas.save(PNG_PATH, "PNG", optimize=True)
    size = os.path.getsize(PNG_PATH)
    with Image.open(PNG_PATH) as check:
        if check.size != (CANVAS, CANVAS):
            raise ValueError(f"unexpected dimensions {check.size}")
    if size > EIGHT_MIB:
        raise ValueError(f"PNG exceeds 1 MiB: {size}")

    print(f"entry.png OK: 1024x1024, {size} bytes, 7 stories, "
          f"cells {cw}x{ch}")


if __name__ == "__main__":
    build()
