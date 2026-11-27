# -*- coding: utf-8 -*-
"""Generates placeholder illustrations for the demo seed data: initials
avatars for users, coloured emoji cards for food/meal posts. These are
locally generated illustrations, not photos of real people -- swap them
for real designs any time by replacing the files at the same paths.

Run once (from the repo root):
    python scripts/generate_placeholder_images.py
"""
import colorsys
import csv
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
AVATARS_DIR = ROOT / "assets" / "avatars"
POSTS_DIR = ROOT / "assets" / "posts"

SIZE = 256
FOOD_EMOJI = "\U0001f371"  # bento box
MEAL_EMOJI = "\U0001f37d"  # fork and plate


def _color_for(seed_text):
    hue = (hash(seed_text) % 360) / 360
    r, g, b = colorsys.hls_to_rgb(hue, 0.6, 0.55)
    return int(r * 255), int(g * 255), int(b * 255)


def _font(size):
    for name in ("seguiemj.ttf", "arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def _centered_text(draw, text, font, fill="white"):
    left, top, right, bottom = draw.textbbox((0, 0), text, font=font)
    width, height = right - left, bottom - top
    draw.text(((SIZE - width) / 2 - left, (SIZE - height) / 2 - top), text, font=font, fill=fill)


def _save_card(seed_text, big_text, font_size, out_path):
    image = Image.new("RGB", (SIZE, SIZE), _color_for(seed_text))
    draw = ImageDraw.Draw(image)
    _centered_text(draw, big_text, _font(font_size))
    image.save(out_path)


def make_avatar(name, out_path):
    initials = "".join(part[0].upper() for part in name.split()[:2]) or "?"
    _save_card(name, initials, 96, out_path)


def make_post_card(title, kind, out_path):
    emoji = FOOD_EMOJI if kind == "food" else MEAL_EMOJI
    _save_card(title, emoji, 120, out_path)


def main():
    AVATARS_DIR.mkdir(parents=True, exist_ok=True)
    POSTS_DIR.mkdir(parents=True, exist_ok=True)

    with open(DATA_DIR / "users.csv", newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            make_avatar(row["name"], AVATARS_DIR / f"user_{row['id']}.png")
    make_avatar("New Student", AVATARS_DIR / "_fallback.png")

    with open(DATA_DIR / "posts.csv", newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            make_post_card(row["title"], row["kind"], POSTS_DIR / f"post_{row['id']}.png")
    make_post_card("generic item", "food", POSTS_DIR / "_fallback.png")

    print(f"Generated avatars in {AVATARS_DIR} and post cards in {POSTS_DIR}.")


if __name__ == "__main__":
    main()
