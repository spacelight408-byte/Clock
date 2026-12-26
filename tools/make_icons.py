#!/usr/bin/env python3
"""Generate the 블랙 시계 PWA icons (seven-segment "12:00" on pure black).

Outputs (written to the parent folder):
  icon.svg
  icon-192.png, icon-512.png                 (purpose: any)
  icon-maskable-192.png, icon-maskable-512.png  (purpose: maskable, content inside the 80% safe circle)

Requires Pillow (PIL). Usage: python3 tools/make_icons.py
"""
from pathlib import Path

from PIL import Image, ImageDraw

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)

# ---- Geometry in "digit-height = 100 units" space ----
H = 100.0
T = 14.0          # stroke thickness
W = 58.0          # digit box width (digits other than "1")
W1 = 28.0         # narrow box for "1"
COLON_W = 20.0    # colon column width
GAP = 13.0        # gap between characters
INSET = 0.70 * T  # diagonal cut at segment ends
R = T * 0.42      # segment corner radius
DOT_R = T * 0.49  # colon dot radius

SEGMENTS = {
    "0": "abcdef",
    "1": "bc",
    "2": "abged",
    "3": "abgcd",
    "4": "fgbc",
    "5": "afgcd",
    "6": "afgecd",
    "7": "abc",
    "8": "abcdefg",
    "9": "abfgcd",
}


def digit_shapes(x, w, ch):
    """Return rounded-rect shapes (x, y, w, h, r) for a digit placed at origin x."""
    shapes = []

    def rect(x0, y0, x1, y1):
        shapes.append((x0, y0, x1 - x0, y1 - y0, R))

    lit = SEGMENTS[ch]
    # horizontal: a (top), g (middle), d (bottom)
    if "a" in lit:
        rect(x + INSET, 0, x + w - INSET, T)
    if "g" in lit:
        rect(x + INSET, H / 2 - T / 2, x + w - INSET, H / 2 + T / 2)
    if "d" in lit:
        rect(x + INSET, H - T, x + w - INSET, H)
    # vertical: f, b (upper), e, c (lower)
    if "f" in lit:
        rect(x, INSET, x + T, H / 2 - INSET)
    if "b" in lit:
        rect(x + w - T, INSET, x + w, H / 2 - INSET)
    if "e" in lit:
        rect(x, H / 2 + INSET, x + T, H - INSET)
    if "c" in lit:
        rect(x + w - T, H / 2 + INSET, x + w, H - INSET)
    return shapes


def build_shapes(text="12:00"):
    """Return (rects, circles, total_width) in unit space."""
    rects = []
    circles = []
    x = 0.0
    for i, ch in enumerate(text):
        if i > 0:
            x += GAP
        if ch == ":":
            cx = x + COLON_W / 2
            circles.append((cx, H * 0.31, DOT_R))
            circles.append((cx, H * 0.69, DOT_R))
            x += COLON_W
        else:
            w = W1 if ch == "1" else W
            rects.extend(digit_shapes(x, w, ch))
            x += w
    return rects, circles, x


def render_png(size, content_ratio):
    rects, circles, unit_w = build_shapes()
    ss = 4
    big = size * ss
    k = (size * content_ratio) / unit_w
    tx = (size - unit_w * k) / 2
    ty = (size - H * k) / 2

    img = Image.new("RGB", (big, big), BLACK)
    draw = ImageDraw.Draw(img)

    def sc(v):
        return v * k * ss

    for (x, y, w, h, r) in rects:
        x0 = (tx + x * k) * ss
        y0 = (ty + y * k) * ss
        x1 = x0 + sc(w)
        y1 = y0 + sc(h)
        draw.rounded_rectangle([x0, y0, x1, y1], radius=max(1, sc(r)), fill=WHITE)

    for (cx, cy, r) in circles:
        px = (tx + cx * k) * ss
        py = (ty + cy * k) * ss
        rr = sc(r)
        draw.ellipse([px - rr, py - rr, px + rr, py + rr], fill=WHITE)

    return img.resize((size, size), Image.LANCZOS)


def render_svg():
    rects, circles, unit_w = build_shapes()
    size = 512
    content_ratio = 0.86
    k = (size * content_ratio) / unit_w
    tx = (size - unit_w * k) / 2
    ty = (size - H * k) / 2

    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512" role="img" aria-label="블랙 시계">',
        '  <rect width="512" height="512" fill="#000000"/>',
        f'  <g fill="#ffffff" transform="translate({tx:.2f} {ty:.2f}) scale({k:.4f})">',
    ]
    for (x, y, w, h, r) in rects:
        lines.append(f'    <rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{r:.2f}"/>')
    for (cx, cy, r) in circles:
        lines.append(f'    <circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}"/>')
    lines.append("  </g>")
    lines.append("</svg>")
    return "\n".join(lines) + "\n"


def main():
    out = Path(__file__).resolve().parent.parent
    (out / "icon.svg").write_text(render_svg(), encoding="utf-8")

    jobs = [
        ("icon-192.png", 192, 0.86),
        ("icon-512.png", 512, 0.86),
        # Maskable: keep the artwork inside the central 80% safe circle
        ("icon-maskable-192.png", 192, 0.70),
        ("icon-maskable-512.png", 512, 0.70),
    ]
    for name, size, ratio in jobs:
        img = render_png(size, ratio)
        img.save(out / name, "PNG", optimize=True)
        print(f"wrote {out / name} ({size}x{size})")


if __name__ == "__main__":
    main()
