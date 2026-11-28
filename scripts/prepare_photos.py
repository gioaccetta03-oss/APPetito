# -*- coding: utf-8 -*-
"""Turn the original dish photos into small web versions in assets/photos/.

    python scripts/prepare_photos.py <folder with the originals>

The originals are not kept in the repository. Each output is cropped (to drop
readable product packaging and a camera date stamp), at most 1200 px wide,
saved as JPEG quality 80 without any metadata (so no location is published).
"""
import sys
from pathlib import Path

from PIL import Image, ImageFilter, ImageOps

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "assets" / "photos"
MAX_WIDTH = 1200
QUALITY = 80

# output name -> (original file name, crop box or None, boxes to blur) in the
# original's pixels
PHOTOS = {
    "tomatoes.jpg": ("2.jpg", (200, 180, 1500, 1067), []),
    "arancini_1.jpg": ("3.jpg", (665, 335, 1500, 880), []),
    "arancini_2.jpg": ("4.jpg", None, []),
    "bigne_1.jpg": ("5.jpg", None, []),
    "bigne_2.jpg": ("6.jpg", (130, 0, 1520, 1085), []),
    "bigne_3.jpg": ("6.jpg", (130, 485, 830, 1085), []),
    "pasta_forno_1.jpg": ("8.jpg", None, []),
    "pasta_forno_2.jpg": ("7.jpg", (60, 392, 1600, 1195), [(1180, 392, 1600, 505)]),
}


def prepare(source, crop, blurs, target):
    with Image.open(source) as original:
        image = ImageOps.exif_transpose(original).convert("RGB")
    for box in blurs:
        image.paste(image.crop(box).filter(ImageFilter.GaussianBlur(14)), box)
    if crop:
        image = image.crop(crop)
    if image.width > MAX_WIDTH:
        height = round(image.height * MAX_WIDTH / image.width)
        image = image.resize((MAX_WIDTH, height), Image.LANCZOS)
    image.save(target, "JPEG", quality=QUALITY, optimize=True)


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    source_dir = Path(sys.argv[1])
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for name, (source_name, crop, blurs) in PHOTOS.items():
        source = source_dir / source_name
        if not source.is_file():
            sys.exit(f"Missing original: {source}")
        prepare(source, crop, blurs, OUT_DIR / name)
        print(f"{name}: {(OUT_DIR / name).stat().st_size // 1024} kB")


if __name__ == "__main__":
    main()
