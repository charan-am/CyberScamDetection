"""Generate the original CG Smart Shield raster assets.

Run from the repository root:

    .\\.venv\\Scripts\\python.exe scripts\\make_brand_assets.py

The vector source of truth is ``app/assets/cg-shield.svg``. This script draws
the same mark with Pillow so the website favicon, extension icons, Android
launcher icons and Android splash share one brand. It never downloads art.
"""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
SCALE = 8

NAVY_TOP = (17, 38, 72)
NAVY_BOTTOM = (2, 8, 18)
BLUE = (59, 130, 246)
CYAN = (34, 211, 238)
LIGHT = (125, 211, 252)
SHIELD = [(32, 3.2), (58, 13.6), (58, 33.5), (49.5, 50.2), (32, 61.5), (14.5, 50.2), (6, 33.5), (6, 13.6)]
INNER = [(32, 8.4), (52.8, 16.6), (52.8, 33.2), (45.6, 47.4), (32, 56.8), (18.4, 47.4), (11.2, 33.2), (11.2, 16.6)]


def _polygon(draw: ImageDraw.ImageDraw, points, fill=None, outline=None, width=1):
    scaled = [(x * SCALE, y * SCALE) for x, y in points]
    draw.polygon(scaled, fill=fill)
    if outline:
        closed = scaled + [scaled[0]]
        draw.line(closed, fill=outline, width=width * SCALE, joint="curve")


def _vertical_gradient(size: int, top, bottom) -> Image.Image:
    image = Image.new("RGBA", (size, size))
    pixels = image.load()
    for y in range(size):
        ratio = y / max(size - 1, 1)
        color = tuple(round(top[i] + (bottom[i] - top[i]) * ratio) for i in range(3))
        for x in range(size):
            pixels[x, y] = (*color, 255)
    return image


def draw_mark(size: int = 512, round_icon: bool = False) -> Image.Image:
    canvas = Image.new("RGBA", (size * SCALE, size * SCALE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)
    unit = size * SCALE / 64

    if round_icon:
        draw.ellipse((0, 0, size * SCALE - 1, size * SCALE - 1), fill=(4, 12, 24, 255))

    gradient = _vertical_gradient(size * SCALE, NAVY_TOP, NAVY_BOTTOM)
    mask = Image.new("L", (size * SCALE, size * SCALE), 0)
    mask_draw = ImageDraw.Draw(mask)
    mask_draw.polygon([(x * unit, y * unit) for x, y in SHIELD], fill=255)
    canvas.alpha_composite(Image.composite(gradient, Image.new("RGBA", canvas.size, (0, 0, 0, 0)), mask))

    _polygon(draw, SHIELD, outline=(14, 116, 144), width=3)
    _polygon(draw, SHIELD, outline=(59, 130, 246), width=2)
    _polygon(draw, INNER, fill=(20, 47, 92, 90), outline=(125, 211, 252, 110), width=1)

    def arc(cx: float, cy: float, r: float, start: int, end: int, color, width: int = 3):
        box = ((cx - r) * unit, (cy - r) * unit, (cx + r) * unit, (cy + r) * unit)
        draw.arc(box, start=start, end=end, fill=color, width=round(width * unit))

    # C and G are drawn as strokes, matching the vector monogram.
    arc(27, 32.6, 8.6, 60, 300, LIGHT, 3)
    arc(48.2, 32.6, 8.6, 60, 300, LIGHT, 3)
    draw.line(
        [(48.2 * unit, 41.2 * unit), (48.2 * unit, 32.6 * unit), (41.2 * unit, 32.6 * unit)],
        fill=LIGHT,
        width=round(3 * unit),
        joint="curve",
    )
    # A soft cyan rim keeps the mark readable on dark and light surfaces.
    draw.arc((6 * unit, 3.2 * unit, 58 * unit, 61.5 * unit), 20, 160, fill=CYAN, width=round(0.5 * unit))

    return canvas.resize((size, size), Image.LANCZOS)


def save(image: Image.Image, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, "PNG", optimize=True)
    print(f"wrote {path.relative_to(ROOT)} ({path.stat().st_size:,} bytes)")


def main() -> None:
    save(draw_mark(512), ROOT / "app" / "assets" / "cg-shield.png")
    save(draw_mark(64), ROOT / "app" / "assets" / "favicon.png")

    icons = ROOT / "browser-extension" / "icons"
    for size in (16, 32, 48, 128):
        save(draw_mark(size), icons / f"icon{size}.png")

    res = ROOT / "android" / "app" / "src" / "main" / "res"
    densities = {"mdpi": 48, "hdpi": 72, "xhdpi": 96, "xxhdpi": 144, "xxxhdpi": 192}
    for name, size in densities.items():
        save(draw_mark(size), res / f"mipmap-{name}" / "ic_launcher.png")
        save(draw_mark(size, round_icon=True), res / f"mipmap-{name}" / "ic_launcher_round.png")
    save(draw_mark(192), res / "drawable-nodpi" / "cg_splash.png")


if __name__ == "__main__":
    main()
