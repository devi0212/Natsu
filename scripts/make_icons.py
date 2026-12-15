"""Draw Natsu's app icons (home screen, install, iOS) into web/public/icons/.

    python scripts/make_icons.py [path/to/font.ttc]

Default font: UD Digi Kyokasho Bold (ships with Windows). Any font with 夏 works.
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "web" / "public" / "icons"
ROSE, INK, PAPER, GOLD, PINK = "#C2255C", "#3B1F3A", "#FFF7FA", "#F5B700", "#F6B3C9"
FONT = sys.argv[1] if len(sys.argv) > 1 else "C:/Windows/Fonts/UDDigiKyokashoN-B.ttc"
S = 1024  # draw large, scale down


def sparkle(d: ImageDraw.ImageDraw, cx: float, cy: float, r: float, fill: str) -> None:
    pts = []
    import math
    for i in range(16):
        ang = math.pi / 8 * i - math.pi / 2
        rad = r if i % 4 == 0 else r * (0.42 if i % 2 == 0 else 0.18)
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    d.polygon(pts, fill=fill, outline=INK, width=max(2, int(r / 9)))


def draw(maskable: bool) -> Image.Image:
    img = Image.new("RGBA", (S, S), PAPER if maskable else (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if maskable:
        # full-bleed background; the OS crops to a circle/squircle, so keep art in the middle 80%
        d.rectangle([0, 0, S, S], fill=ROSE)
        for y in range(0, S, 36):
            for x in range(0, S, 36):
                d.ellipse([x + 14, y + 14, x + 22, y + 22], fill="#D2477A")
        box = (S * 0.5, S * 0.52, S * 0.30)
    else:
        m = S * 0.06
        d.rounded_rectangle([m + 28, m + 28, S - m + 28 - 30, S - m + 28 - 30], radius=S * 0.22, fill=INK)
        d.rounded_rectangle([m, m, S - m - 30, S - m - 30], radius=S * 0.22, fill=ROSE, outline=INK, width=26)
        for y in range(int(m) + 40, int(S - m) - 60, 36):
            for x in range(int(m) + 40, int(S - m) - 60, 36):
                if (x - S * 0.47) ** 2 + (y - S * 0.47) ** 2 > (S * 0.33) ** 2:
                    d.ellipse([x, y, x + 8, y + 8], fill="#D2477A")
        box = (S * 0.47, S * 0.49, S * 0.36)
    cx, cy, size = box
    font = ImageFont.truetype(FONT, int(size * 1.75))
    d.text((cx, cy), "夏", font=font, fill="#FFFFFF", anchor="mm", stroke_width=int(size * 0.05), stroke_fill=INK)
    sparkle(d, cx + size * 0.98, cy - size * 0.95, size * 0.30, GOLD)
    sparkle(d, cx - size * 1.0, cy + size * 0.92, size * 0.18, PINK)
    return img


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    plain, mask = draw(False), draw(True)
    for size in (192, 512):
        plain.resize((size, size), Image.LANCZOS).save(OUT / f"icon-{size}.png", optimize=True)
        mask.resize((size, size), Image.LANCZOS).save(OUT / f"icon-maskable-{size}.png", optimize=True)
    # iOS ignores transparency and rounds the corners itself: use the full-bleed art
    mask.convert("RGB").resize((180, 180), Image.LANCZOS).save(OUT / "apple-touch-icon.png", optimize=True)
    print("wrote", sorted(p.name for p in OUT.iterdir()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
