#!/usr/bin/env python3
"""Render the 1024x1024 newspaper front page entry.png."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE / "entry.png"
FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")

W = H = 1024
MARGIN = 36
BG = (13, 13, 15)
PANEL = (22, 22, 26)
PANEL_LEAD = (24, 20, 22)
BORDER = (43, 43, 50)
TEXT = (236, 236, 234)
MUTED = (178, 178, 186)
ACCENT = (226, 84, 76)
GOLD = (201, 166, 92)

SERIF_BOLD = str(FONT_DIR / "DejaVuSerif-Bold.ttf")
SANS = str(FONT_DIR / "DejaVuSans.ttf")
SANS_BOLD = str(FONT_DIR / "DejaVuSans-Bold.ttf")
SANS_OBLIQUE = SANS  # oblique cut not installed

_font_cache: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}


def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    key = (path, size)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(path, size)
    return _font_cache[key]


def wrap(draw: ImageDraw.ImageDraw, text: str, fnt, max_width: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if draw.textlength(candidate, font=fnt) <= max_width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
            if draw.textlength(current, font=fnt) > max_width:
                raise ValueError(f"word does not fit: {word!r} in {text!r}")
    if current:
        lines.append(current)
    return lines


def fit_lines(
    draw: ImageDraw.ImageDraw,
    text: str,
    path: str,
    sizes: list[int],
    max_width: int,
    max_lines: int,
) -> tuple[ImageFont.FreeTypeFont, list[str]]:
    for size in sizes:
        fnt = font(path, size)
        lines = wrap(draw, text, fnt, max_width)
        if len(lines) <= max_lines:
            return fnt, lines
    raise ValueError(f"text needs more than {max_lines} lines even at {sizes[-1]}px: {text!r}")


def draw_tracked(
    draw: ImageDraw.ImageDraw,
    xy: tuple[int, int],
    text: str,
    fnt,
    fill,
    tracking: float = 1.4,
) -> None:
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += draw.textlength(ch, font=fnt) + tracking


def tracked_width(draw: ImageDraw.ImageDraw, text: str, fnt, tracking: float = 1.4) -> float:
    return sum(draw.textlength(ch, font=fnt) + tracking for ch in text) - tracking


def dashed_line(draw: ImageDraw.ImageDraw, xy, fill, dash: int = 5, gap: int = 5, width: int = 1) -> None:
    x1, y1, x2, y2 = xy
    x = x1
    while x < x2:
        draw.line((x, y1, min(x + dash, x2), y2), fill=fill, width=width)
        x += dash + gap


def card_panel(draw: ImageDraw.ImageDraw, box, fill, outline, accent, bar_width: int = 3) -> None:
    x0, y0, x1, y1 = box
    draw.rounded_rectangle(box, radius=7, fill=fill, outline=outline, width=1)
    draw.rounded_rectangle((x0, y0, x0 + bar_width + 3, y1), radius=3, fill=accent)
    draw.rectangle((x0 + bar_width, y0, x0 + bar_width + 3, y1), fill=fill)


STORIES = [
    {
        "kicker": "PAKISTAN",
        "headline": "Militants kill five, seize hostages at Reko Diq gold mine",
        "summary": "Barrick's copper-gold mine in Balochistan; about two dozen hostages held, hundreds rescued.",
        "source": "Reuters",
    },
    {
        "kicker": "CHINA",
        "headline": "Truck fire in Fujian highway tunnel kills 26",
        "summary": "State media report the toll; the driver was arrested after the expressway blaze.",
        "source": "CCTV / Al Jazeera",
    },
    {
        "kicker": "MIDDLE EAST",
        "headline": "US F-16 crashes near Strait of Hormuz; pilot rescued",
        "summary": "Iran says friendly fire downed the jet; two tankers caught fire off the UAE after attacks.",
        "source": "ABC News",
    },
    {
        "kicker": "UNITED STATES",
        "headline": "Army to execute Fort Hood gunman by firing squad",
        "summary": "Nidal Hasan is the first US military execution since 1945; the Supreme Court refused a delay.",
        "source": "BBC",
    },
    {
        "kicker": "CLIMATE",
        "headline": "UN: this El Niño is the strongest on record",
        "summary": "WMO: strongest since records began in 1950, driving floods and drought.",
        "source": "WMO",
    },
    {
        "kicker": "ECONOMY",
        "headline": "US employers cut 6,000 jobs in November",
        "summary": "Payrolls fell vs. 90,000 expected; AI worries hit stocks (S&P 500 -1.47%).",
        "source": "US Labor Dept. via One Turn",
    },
]

LEAD = {
    "kicker": "MARKETS",
    "headline": "Bitcoin below $50,000 Sunday as AI-encryption fears grip markets",
    "summary": (
        "Bitcoin held near $44,618 Sunday after a 10% Saturday fall, about half its value this year, on fears AI could break "
        "encryption. Strategy slid 9.6% Friday; the iShares Bitcoin Trust ETF closed at its lowest "
        "since February 2024."
    ),
    "source": "Barron's / CoinDesk",
    "series": [
        ("Dec 2", 58935),
        ("Dec 3", 52853),
        ("Dec 4", 45500),
        ("Dec 5", 44618),
    ],
}


def render() -> None:
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)

    inner_w = W - 2 * MARGIN

    # ---- Masthead -------------------------------------------------------
    title = "THE WORLD IN ONE IMAGE"
    title_size = 56
    while draw.textlength(title, font=font(SERIF_BOLD, title_size)) > inner_w:
        title_size -= 1
    title_font = font(SERIF_BOLD, title_size)
    title_w = draw.textlength(title, font=title_font)
    draw.text(((W - title_w) / 2, 38), title, font=title_font, fill=TEXT)

    date_text = "Sunday, 6 December 2026"
    date_font = font(SANS, 24)
    date_w = draw.textlength(date_text, font=date_font)
    draw.text(((W - date_w) / 2, 106), date_text, font=date_font, fill=(178, 178, 184))

    draw.rectangle((MARGIN, 146, W - MARGIN, 149), fill=ACCENT)
    draw.rectangle((MARGIN, 152, W - MARGIN, 153), fill=BORDER)

    # ---- Lead story -----------------------------------------------------
    lx0, ly0, lx1, ly1 = MARGIN, 164, W - MARGIN, 164 + 326
    card_panel(draw, (lx0, ly0, lx1, ly1), PANEL_LEAD, (58, 44, 48), ACCENT, bar_width=5)

    pad = 22
    cx = lx0 + pad
    content_w = (lx1 - pad) - cx

    kicker_font = font(SANS_BOLD, 18)
    draw_tracked(draw, (cx, ly0 + 13), f"{LEAD['kicker']}  ·  LEAD STORY", kicker_font, ACCENT, 1.8)

    hl_font, hl_lines = fit_lines(
        draw, LEAD["headline"], SERIF_BOLD, [38, 36, 34], content_w, 2
    )
    hl_lh = int(hl_font.size * 1.16)
    y = ly0 + 39
    for line in hl_lines:
        draw.text((cx, y), line, font=hl_font, fill=TEXT)
        y += hl_lh

    left_w = 470
    body_font, body_lines = fit_lines(draw, LEAD["summary"], SANS, [18], left_w, 5)
    body_lh = int(body_font.size * 1.33)
    y = ly0 + 142
    for line in body_lines:
        draw.text((cx, y), line, font=body_font, fill=(206, 206, 208))
        y += body_lh

    source_font = font(SANS_OBLIQUE, 17)
    draw.text((cx, ly1 - 31), f"Source: {LEAD['source']} · 6 Dec 2026", font=source_font, fill=MUTED)

    # ---- Sparkline ------------------------------------------------------
    chart_x, chart_right = 561, 938
    chart_title = "BITCOIN DAILY CLOSE"
    draw_tracked(draw, (chart_x, ly0 + 142), chart_title, font(SANS_BOLD, 17), MUTED, 1.2)

    series = LEAD["series"]
    vmin, vmax = 42000, 62000
    py0, py1 = ly0 + 178, ly0 + 274
    px0, px1 = chart_x + 39, chart_right
    points = []
    for i, (_, value) in enumerate(series):
        x = px0 + i * (px1 - px0) / (len(series) - 1)
        yy = py1 - (value - vmin) / (vmax - vmin) * (py1 - py0)
        points.append((x, yy))

    for level in (45000, 50000, 55000, 60000):
        gy = py1 - (level - vmin) / (vmax - vmin) * (py1 - py0)
        dashed_line(draw, (px0, int(gy), px1, int(gy)), (46, 46, 54), dash=4, gap=6)
    draw.line((px0, py1, px1, py1), fill=(72, 72, 80), width=1)

    draw.line(points, fill=ACCENT, width=3, joint="curve")
    for (px, py), (label, value) in zip(points, series):
        draw.ellipse((px - 4, py - 4, px + 4, py + 4), fill=(250, 234, 232), outline=ACCENT, width=2)
        draw.text(
            (px, py1 + 8),
            f"${value:,}",
            font=font(SANS_BOLD, 17),
            fill=(224, 224, 226),
            anchor="ma",
        )
        draw.text(
            (px, py1 + 29),
            label,
            font=font(SANS, 17),
            fill=MUTED,
            anchor="ma",
        )

    # ---- Six-story grid -------------------------------------------------
    gap_x, gap_y = 16, 14
    card_w = (inner_w - gap_x) // 2  # 468
    card_h = 148
    grid_top = 502
    kicker_font = font(SANS_BOLD, 17)
    headline_sizes = [21, 20, 19]
    summary_font = font(SANS, 17)
    small_source_font = font(SANS_OBLIQUE, 17)

    for idx, story in enumerate(STORIES):
        col = idx % 2
        row = idx // 2
        x0 = MARGIN + col * (card_w + gap_x)
        y0 = grid_top + row * (card_h + gap_y)
        x1, y1 = x0 + card_w, y0 + card_h
        card_panel(draw, (x0, y0, x1, y1), PANEL, BORDER, ACCENT, bar_width=3)

        tx = x0 + 14
        tw = card_w - 26

        draw_tracked(draw, (tx, y0 + 8), story["kicker"], kicker_font, ACCENT, 1.5)

        hf, hlines = fit_lines(draw, story["headline"], SERIF_BOLD, headline_sizes, tw, 2)
        hl_lh = int(hf.size * 1.14)
        y = y0 + 32
        for line in hlines:
            draw.text((tx, y), line, font=hf, fill=TEXT)
            y += hl_lh

        slines = wrap(draw, story["summary"], summary_font, tw)
        if len(slines) > 2:
            raise ValueError(f"summary overflows card ({len(slines)} lines): {story['summary']!r}")
        y = y0 + 80
        for line in slines:
            draw.text((tx, y), line, font=summary_font, fill=(196, 196, 200))
            y += 19

        draw.text((tx, y1 - 25), f"Source: {story['source']} · 6 Dec 2026", font=small_source_font, fill=MUTED)

    # ---- Footer ---------------------------------------------------------
    draw.line((MARGIN, 982, W - MARGIN, 982), fill=BORDER, width=1)
    footer_font = font(SANS, 17)
    draw.text((MARGIN, 990), "SEVEN STORIES  ·  ALL 6 DEC 2026  ·  SOURCES AS CREDITED", font=footer_font, fill=MUTED)
    right = "PAGE 1 OF 1"
    draw.text(
        (W - MARGIN - draw.textlength(right, font=footer_font), 990),
        right,
        font=footer_font,
        fill=MUTED,
    )

    img.save(OUT, optimize=True)
    size = OUT.stat().st_size
    if img.size != (1024, 1024):
        raise SystemExit(f"bad dimensions: {img.size}")
    if size > 1024 * 1024:
        raise SystemExit(f"entry.png too large: {size} bytes")
    print(f"wrote {OUT} ({img.size[0]}x{img.size[1]}, {size / 1024:.1f} KiB)")


if __name__ == "__main__":
    render()
