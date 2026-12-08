"""Pixel-art profile header for github.com/mehmetalikaner.

Scene: PR "packets" travel along a dotted track into the VEFK seal. Each arrival
lights the seal up and pops a "+1". A shine sweeps the seal, stars twinkle.
Renders indexed frames on a small logical canvas, upscales with nearest neighbour,
and writes one GIF per GitHub theme (header-dark.gif, header-light.gif).

Run:  python pixel.py      (needs numpy and pillow)
"""
import math
import re

import numpy as np
from PIL import Image, ImageDraw

W, H, SCALE = 280, 64, 3          # logical canvas -> 840 x 192
FRAMES, DELAY = 120, 50           # 6 s loop

NAME = "MEHMET ALI KANER"
SUB = "OPEN SOURCE CONTRIBUTOR"
TAG = "@VEFKHQ"

# palette indices
T, TEXT, MUTED, SEAL, SHINE, GREEN, BLUE, AMBER, TRACK, FLASH = range(10)
THEMES = {
    "dark": {TEXT: "E6EDF3", MUTED: "8B949E", SEAL: "D9D7D0", SHINE: "FFFFFF", GREEN: "3FB950",
             BLUE: "58A6FF", AMBER: "E3B341", TRACK: "3D444D", FLASH: "FFFFFF"},
    "light": {TEXT: "1F2328", MUTED: "59636E", SEAL: "2D333B", SHINE: "8C959F", GREEN: "1A7F37",
              BLUE: "0969DA", AMBER: "9A6700", TRACK: "D1D9E0", FLASH: "000000"},
}

# ------------------------------------------------------------------ font (5 x 7)
GLYPHS = {
    "A": "01110 10001 10001 11111 10001 10001 10001",
    "B": "11110 10001 10001 11110 10001 10001 11110",
    "C": "01111 10000 10000 10000 10000 10000 01111",
    "D": "11110 10001 10001 10001 10001 10001 11110",
    "E": "11111 10000 10000 11110 10000 10000 11111",
    "F": "11111 10000 10000 11110 10000 10000 10000",
    "H": "10001 10001 10001 11111 10001 10001 10001",
    "I": "11111 00100 00100 00100 00100 00100 11111",
    "K": "10001 10010 10100 11000 10100 10010 10001",
    "L": "10000 10000 10000 10000 10000 10000 11111",
    "M": "10001 11011 10101 10101 10001 10001 10001",
    "N": "10001 11001 10101 10011 10001 10001 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110",
    "P": "11110 10001 10001 11110 10000 10000 10000",
    "Q": "01110 10001 10001 10001 10101 10010 01101",
    "R": "11110 10001 10001 11110 10100 10010 10001",
    "S": "01111 10000 10000 01110 00001 00001 11110",
    "T": "11111 00100 00100 00100 00100 00100 00100",
    "U": "10001 10001 10001 10001 10001 10001 01110",
    "V": "10001 10001 10001 10001 01010 01010 00100",
    "1": "00100 01100 00100 00100 00100 00100 01110",
    "+": "00000 00100 00100 11111 00100 00100 00000",
    "@": "01110 10001 10111 10101 10111 10000 01110",
    " ": "00000 00000 00000 00000 00000 00000 00000",
}
GLYPHS = {k: [row for row in v.split()] for k, v in GLYPHS.items()}


def text(buf, s, x, y, col, sc=1):
    for ch in s:
        for r, row in enumerate(GLYPHS[ch]):
            for c, bit in enumerate(row):
                if bit == "1":
                    buf[y + r * sc:y + (r + 1) * sc, x + c * sc:x + (c + 1) * sc] = col
        x += 6 * sc


def text_width(s, sc=1):
    return (len(s) * 6 - 1) * sc


# ------------------------------------------------------------------ VEFK seal
SEAL_PATH = (
    "M18.5 39.5A151.311 151.311 0 0 0 0 112A151.311 151.311 0 0 0 18.5 184.5L35 193.5L35 224L57 224L57 180.5L35 168.5"
    "A129.279 129.279 0 0 1 22 112A129.279 129.279 0 0 1 35 55.5L70 36.5L70 51.5L47.5 63.5A100.34 100.34 0 0 0 35 112"
    "A100.34 100.34 0 0 0 47.5 160.5L70 172.5L70 224L92 224L92 159.5L64 144.5A78.9464 78.9464 0 0 1 57 112"
    "A78.9464 78.9464 0 0 1 64 79.5L92 64.5L92 0Z"
    "M189.5 39.5A151.311 151.311 0 0 1 208 112A151.311 151.311 0 0 1 189.5 184.5L173 193.5L173 224L151 224L151 180.5"
    "L173 168.5A129.279 129.279 0 0 0 186 112A129.279 129.279 0 0 0 173 55.5L138 36.5L138 51.5L160.5 63.5"
    "A100.34 100.34 0 0 1 173 112A100.34 100.34 0 0 1 160.5 160.5L138 172.5L138 224L116 224L116 159.5L144 144.5"
    "A78.9464 78.9464 0 0 0 151 112A78.9464 78.9464 0 0 0 144 79.5L116 64.5L116 0Z"
    "M123 112A19 19 0 1 0 85 112A19 19 0 1 0 123 112Z"
)


def arc(p0, p1, r, large, sweep, steps=32):
    """Points on a circular SVG arc from p0 to p1 (end-point parameterisation)."""
    (x0, y0), (x1, y1) = p0, p1
    mx, my = (x0 - x1) / 2, (y0 - y1) / 2
    d2 = mx * mx + my * my
    r = max(r, math.sqrt(d2))
    f = math.sqrt(max(0.0, r * r / d2 - 1)) if d2 else 0.0
    if large == sweep:
        f = -f
    cx, cy = (x0 + x1) / 2 + f * my, (y0 + y1) / 2 - f * mx
    a0, a1 = math.atan2(y0 - cy, x0 - cx), math.atan2(y1 - cy, x1 - cx)
    da = a1 - a0
    if sweep and da < 0:
        da += 2 * math.pi
    if not sweep and da > 0:
        da -= 2 * math.pi
    return [(cx + r * math.cos(a0 + da * i / steps), cy + r * math.sin(a0 + da * i / steps))
            for i in range(1, steps + 1)]


def seal_polygons():
    toks = re.findall(r"[MLAZ]|-?\d*\.?\d+", SEAL_PATH)
    polys, cur, i, cmd = [], [], 0, None
    while i < len(toks):
        if toks[i] in "MLAZ":
            cmd = toks[i]
            i += 1
            if cmd == "Z":
                polys.append(cur)
                cur = []
                continue
        if cmd in "ML":
            p = (float(toks[i]), float(toks[i + 1]))
            i += 2
            cur = [p] if cmd == "M" else cur + [p]
        elif cmd == "A":
            r, large, sweep = float(toks[i]), int(toks[i + 3]), int(toks[i + 4])
            p = (float(toks[i + 5]), float(toks[i + 6]))
            i += 7
            cur += arc(cur[-1], p, r, large, sweep)
    return polys


def seal_mask(height):
    s = height / 224
    w, h, ss = round(208 * s), height, 8
    im = Image.new("L", (w * ss, h * ss), 0)
    d = ImageDraw.Draw(im)
    for poly in seal_polygons():
        d.polygon([(x * s * ss, y * s * ss) for x, y in poly], fill=255)
    return np.asarray(im.resize((w, h), Image.BOX)) > 110


# ------------------------------------------------------------------ layout
MASK = seal_mask(50)
MH, MW = MASK.shape
SX, SY = 6, (H - MH) // 2
TX = SX + MW + 14
TRACK_Y = 54
TRACK_X0, TRACK_X1 = SX + MW + 3, W - 4

STARS = [(W - 16, 5), (W - 5, 15), (W - 11, 26), (TX + 54, 45), (TX + 124, 47), (W - 38, 44)]
PACKETS = [(0, GREEN), (40, BLUE), (80, AMBER)]   # (spawn frame, colour)
TRAVEL = 52                                        # frames from right end to the seal


def packet_x(t, spawn):
    p = ((t - spawn) % FRAMES) / TRAVEL
    return None if p > 1 else TRACK_X1 - 3 - p * (TRACK_X1 - 3 - TRACK_X0)


def arrivals(t):
    """Frames since the latest packet reached the seal (or None)."""
    ages = [((t - spawn - TRAVEL) % FRAMES) for spawn, _ in PACKETS]
    age = min(ages)
    return age if age < 10 else None


def render(t):
    buf = np.zeros((H, W), np.uint8)

    # stars
    for i, (x, y) in enumerate(STARS):
        phase = (t / FRAMES * 2 * math.pi * 2 + i * 1.7) % (2 * math.pi)
        if math.sin(phase) > 0.2:
            buf[y, x] = MUTED
            if math.sin(phase) > 0.85:
                buf[y - 1, x] = buf[y + 1, x] = buf[y, x - 1] = buf[y, x + 1] = MUTED

    # seal with a diagonal shine and a flash on arrival
    ys, xs = np.nonzero(MASK)
    age = arrivals(t)
    band = (t * 3) % (MW + MH + 60) - 30
    for y, x in zip(ys, xs):
        col = SEAL
        if band <= x + y <= band + 5:
            col = SHINE
        if age is not None and age < 4:
            col = FLASH
        buf[SY + y, SX + x] = col

    # "+1" pop above the seal
    if age is not None:
        text(buf, "+1", SX + MW - 4, max(0, SY - 2 - age), GREEN)

    # name, subtitle, tag with blinking cursor
    text(buf, NAME, TX, 8, TEXT, sc=2)
    text(buf, SUB, TX, 31, MUTED)
    tx = TX + text_width(SUB) + 6
    text(buf, TAG, tx, 31, GREEN)
    if (t // 10) % 2 == 0:
        cx = tx + text_width(TAG) + 3
        buf[31:38, cx:cx + 4] = GREEN

    # dotted track
    buf[TRACK_Y, TRACK_X0:TRACK_X1:3] = TRACK

    # packets (3 x 3 blocks with a short trail)
    for spawn, col in PACKETS:
        x = packet_x(t, spawn)
        if x is None:
            continue
        x = int(round(x))
        buf[TRACK_Y - 1:TRACK_Y + 2, x:x + 3] = col
        for k, gap in enumerate((5, 8)):
            if x + gap < TRACK_X1:
                buf[TRACK_Y, x + gap + k] = col
    return buf


def save(frames, mode):
    pal = [255, 0, 255]                       # index 0: transparent key
    for idx in range(1, 10):
        h = THEMES[mode][idx]
        pal += [int(h[i:i + 2], 16) for i in (0, 2, 4)]
    pal += [0, 0, 0] * (256 - len(pal) // 3)
    ims = []
    for f in frames:
        im = Image.fromarray(f)
        im = im.convert("P") if im.mode != "P" else im
        im.putpalette(pal)
        ims.append(im.resize((W * SCALE, H * SCALE), Image.NEAREST))
    ims[0].save(f"header-{mode}.gif", save_all=True, append_images=ims[1:], duration=DELAY,
                loop=0, optimize=False, disposal=2, transparency=0)


if __name__ == "__main__":
    frames = [render(t) for t in range(FRAMES)]
    for mode in THEMES:
        save(frames, mode)
    print(f"{FRAMES} frames, {FRAMES * DELAY / 1000:.1f}s, {W * SCALE}x{H * SCALE}")
