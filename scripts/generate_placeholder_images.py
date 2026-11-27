# -*- coding: utf-8 -*-
"""Generates the placeholder tiles used by the demo data: pale squares with a
photo icon and the word "Photo", in the three tints of the mockups. These are
not photos -- swap them for real ones any time by replacing the files at the
same paths (keep the names).

Run once (from the repo root):
    python scripts/generate_placeholder_images.py
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "assets" / "placeholders"

SIZE = 480
# (background, ink): peach/red, pale green/green, pale yellow/ochre
TINTS = [
    ((247, 217, 201), (217, 71, 61)),
    ((230, 240, 224), (79, 138, 62)),
    ((242, 230, 201), (154, 116, 22)),
]


def _font(size):
    for name in ("segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def make_tile(tint, out_path):
    background, ink = tint
    image = Image.new("RGB", (SIZE, SIZE), background)
    draw = ImageDraw.Draw(image)
    # picture-frame icon: rounded square, a sun and a hill
    draw.rounded_rectangle((180, 150, 300, 270), radius=18, outline=ink, width=11)
    draw.ellipse((206, 176, 232, 202), outline=ink, width=9)
    draw.line((196, 264, 262, 204, 296, 236), fill=ink, width=11, joint="curve")
    font = _font(44)
    left, _top, right, _bottom = draw.textbbox((0, 0), "Photo", font=font)
    draw.text(((SIZE - (right - left)) / 2, 296), "Photo", font=font, fill=ink)
    image.save(out_path)


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for index in range(6):   # a student's posts (profile photo grid)
        make_tile(TINTS[index % 3], OUT_DIR / f"tile_{index + 1}.png")
    for index in range(3):   # the three photos of a Moment
        make_tile(TINTS[index % 3], OUT_DIR / f"moment_{index + 1}.png")
    print(f"Generated placeholder tiles in {OUT_DIR}.")


if __name__ == "__main__":
    main()
