#!/usr/bin/env python3
"""Generate responsive AVIF images (q95, 4:4:4) + JPG fallbacks from images/originals/.

Usage: python3 scripts/optimize-images.py   (requires Pillow >= 11.3)
"""
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "images" / "originals"
OUT = ROOT / "images"

AVIF_QUALITY = 95
JPG_QUALITY = 85

# name: (source file, avif widths, fallback jpg width)
IMAGES = {
    "profileimg": ("profileimg.jpg", [640, 1024], 1024),
    "aboutme": ("aboutme.jpg", [640, 1000, 1400], 1000),
    "footerfine": ("footerfine.jpg", [800, 1200, 1536], 1200),
    "quote-bg": ("quote-bg.jpg", [1000, 2000], 2000),
    "lifeline": ("lifeline.png", [640, 1024, 1600], 1024),
    "weather": ("weather.png", [640, 1024, 1600], 1024),
    "salon": ("salon.png", [640, 1024, 1600], 1024),
}


def load(path):
    im = ImageOps.exif_transpose(Image.open(path))
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        bg = Image.new("RGB", im.size, (255, 255, 255))
        bg.paste(im, mask=im.getchannel("A"))
        im = bg
    else:
        im = im.convert("RGB")
    im.info = {}
    return im


def resized(im, width):
    if im.width <= width:
        return im
    return im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)


def main():
    for name, (src, widths, fallback_w) in IMAGES.items():
        im = load(SRC / src)
        print(f"{name}: source {im.width}x{im.height}")
        for w in widths:
            out = resized(im, w)
            p = OUT / f"{name}-{w}.avif"
            out.save(p, quality=AVIF_QUALITY, subsampling="4:4:4", speed=4)
            print(f"  {p.name} {out.width}x{out.height} {p.stat().st_size // 1024}KB")
        out = resized(im, fallback_w)
        p = OUT / f"{name}.jpg"
        out.save(p, quality=JPG_QUALITY, optimize=True, progressive=True)
        print(f"  {p.name} {out.width}x{out.height} {p.stat().st_size // 1024}KB")

    og = load(SRC / "profileimg.jpg").resize((1200, 1200), Image.LANCZOS).crop((0, 200, 1200, 830))
    og.save(OUT / "og-image.jpg", quality=JPG_QUALITY, optimize=True, progressive=True)
    print(f"  og-image.jpg 1200x630 {(OUT / 'og-image.jpg').stat().st_size // 1024}KB")

    fav = Image.open(SRC / "favicon.png").convert("RGBA")
    for size, fname in ((32, "favicon-32.png"), (180, "apple-touch-icon.png")):
        fav.resize((size, size), Image.LANCZOS).save(OUT / fname, optimize=True)
        print(f"  {fname} {(OUT / fname).stat().st_size // 1024}KB")


if __name__ == "__main__":
    main()
