#!/usr/bin/env python3
"""Entry point for make.fun bounty news-image-20261204.

"Sum up 4 December's world news in one image."

This program draws the entry image itself with PIL: a dark-navy
front-page card, six numbered story panels (Russia, Europe, Ukraine,
Middle East, Venezuela, United States), a briefs strip and a footer.
No network, no randomness, no clock: run it twice, get identical bytes.

Output: $MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png),
1024x1024 PNG.
"""

import os
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
BG = (10, 25, 47)
CARD = (23, 50, 82)
BAR = (8, 20, 38)
GOLD = (217, 164, 65)
WHITE = (240, 244, 250)
BODY = (178, 198, 224)
FOOTER = (120, 140, 168)
INK = (10, 25, 47)

FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans{}.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-{}.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans{}.ttf",
]


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    style = "-Bold" if bold else ""
    for pat in FONT_CANDIDATES:
        p = pat.format(style)
        if Path(p).is_file():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default(size)


def wrap(draw: ImageDraw.ImageDraw, text: str, fnt, max_w: int) -> list[str]:
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        trial = f"{cur} {w_}".strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


STORIES = [
    ("RUSSIA", "Blast kills 5 at nuclear arms centre",
     "An explosion at the Sarov nuclear research centre kills five "
     "staff. Officials say radiation levels are normal."),
    ("EUROPE", "Fake Macron\u2013Burnham transcript",
     "Russia reads out a bogus call transcript to attack Britain and "
     "France. London and Paris denounce it as fake."),
    ("UKRAINE", "Deadly strikes rock Kyiv",
     "Fresh strikes hit the capital as peace efforts stall. Rubio "
     "tells NATO allies Russia is \u201cnot serious\u201d about a deal."),
    ("MIDDLE EAST", "Houthi strike kills Syria\u2019s navy chief",
     "A strike on a Saudi base kills Syria's navy commander and "
     "three officers, officials tell AP."),
    ("VENEZUELA", "Gonz\u00e1lez returns after two years in exile",
     "Opposition leader Edmundo Gonz\u00e1lez lands in Caracas, "
     "months after Maduro\u2019s capture by the US."),
    ("UNITED STATES", "Trump hails Nobel chief\u2019s ouster",
     "Norway rejects the Nobel panel chief's new term \u2014 a first "
     "in 125 years \u2014 as senators grill Nvidia's Jensen Huang."),
]

BRIEFS = [
    "Also today:   France returns 'human zoo' remains after 134 years",
    "Record El Ni\u00f1o to persist into next year   \u00b7   "
    "Billionaires top 3,000",
]
FOOTER_LINE = ("Six stories that defined the day  \u2014  summarised "
               "from 4 December 2026 reporting.")


def draw_card(d: ImageDraw.ImageDraw, x: int, y: int, w: int, h: int,
              num: int, region: str, headline: str, body: str) -> None:
    d.rounded_rectangle([x, y, x + w, y + h], radius=18, fill=CARD)
    cx, cy, r = x + 52, y + 44, 26
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GOLD)
    nf = font(30, bold=True)
    d.text((cx, cy), str(num), font=nf, fill=INK, anchor="mm")
    d.text((x + 94, cy), region, font=font(23, bold=True), fill=GOLD,
           anchor="lm")
    hf = font(31, bold=True)
    ty = y + 76
    for line in wrap(d, headline, hf, w - 56):
        d.text((x + 28, ty), line, font=hf, fill=WHITE)
        ty += 38
    bf = font(19)
    ty += 6
    for line in wrap(d, body, bf, w - 56):
        d.text((x + 28, ty), line, font=bf, fill=BODY)
        ty += 25


def render() -> Image.Image:
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.text((48, 50), "THE WORLD IN ONE IMAGE", font=font(50, bold=True),
           fill=WHITE)
    d.text((48, 124), "FRIDAY  \u00b7  4 DECEMBER 2026",
           font=font(29, bold=True), fill=GOLD)
    d.line([48, 170, 976, 170], fill=GOLD, width=3)
    # crosshair motif, top right
    cx, cy = 928, 84
    d.ellipse([cx - 48, cy - 48, cx + 48, cy + 48], outline=GOLD, width=3)
    d.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], outline=GOLD, width=3)
    d.line([cx - 48, cy, cx + 48, cy], fill=GOLD, width=3)
    d.line([cx, cy - 48, cx, cy + 48], fill=GOLD, width=3)
    # six story cards, two columns
    card_w, card_h, gap_x, gap_y = 452, 235, 24, 12
    for i, (region, headline, body) in enumerate(STORIES):
        x = 48 + (i % 2) * (card_w + gap_x)
        y = 188 + (i // 2) * (card_h + gap_y)
        draw_card(d, x, y, card_w, card_h, i + 1, region, headline, body)
    # briefs strip
    by = 188 + 3 * card_h + 2 * gap_y + 14
    d.rounded_rectangle([48, by, 976, by + 58], radius=12, fill=BAR)
    bf = font(18)
    d.text((72, by + 10), BRIEFS[0], font=bf, fill=BODY)
    d.text((72, by + 34), BRIEFS[1], font=bf, fill=BODY)
    d.text((48, by + 72), FOOTER_LINE, font=font(17), fill=FOOTER)
    return img


def main() -> int:
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / "entry.png"
    render().save(out, format="PNG")
    print(f"wrote {out} ({out.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
