"""Pixel-art GitHub profile (adapted from github.com/bycorekci/Bycorekci by Tunahan Corekci): header.gif + footer.gif + link buttons (monochrome, VEFK neutrals).
Renders at a low logical resolution, upscales with nearest-neighbour -> crisp pixels.
Run:  python banner.py
"""
import math, re
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

# ---------------------------------------------------------------- config
W, SCALE = 414, 2                    # logical width, output width 828
PAD = 2                               # header content inset (aligns with README text column)
DELAY = 40                            # ms per frame
TITLES = ["AI-ASSISTED DEVELOPER", "OPEN SOURCE · VEFKHQ"]

def hx(h): h = h.lstrip("#"); return np.array([int(h[i:i+2], 16) for i in (0, 2, 4)], float)
INK, COAL, ASH = hx("000000"), hx("141414"), hx("2E2E2E")
BONE, PAPER, FOG, SMOKE = hx("F2F1ED"), hx("E7E5E0"), hx("B9B7B2"), hx("888888")
DIM = hx("1C1C1C")

# VEFK Seal C (sunum/logo/anton/vefk-seal-c.svg), 208 x 224
SEAL = ("M18.5 39.5A151.311 151.311 0 0 0 0 112A151.311 151.311 0 0 0 18.5 184.5L35 193.5L35 224L57 224L57 180.5L35 168.5A129.279 129.279 0 0 1 22 112A129.279 129.279 0 0 1 35 55.5L70 36.5L70 51.5L47.5 63.5A100.34 100.34 0 0 0 35 112A100.34 100.34 0 0 0 47.5 160.5L70 172.5L70 224L92 224L92 159.5L64 144.5A78.9464 78.9464 0 0 1 57 112A78.9464 78.9464 0 0 1 64 79.5L92 64.5L92 0Z"
        "M189.5 39.5A151.311 151.311 0 0 1 208 112A151.311 151.311 0 0 1 189.5 184.5L173 193.5L173 224L151 224L151 180.5L173 168.5A129.279 129.279 0 0 0 186 112A129.279 129.279 0 0 0 173 55.5L138 36.5L138 51.5L160.5 63.5A100.34 100.34 0 0 1 173 112A100.34 100.34 0 0 1 160.5 160.5L138 172.5L138 224L116 224L116 159.5L144 144.5A78.9464 78.9464 0 0 0 151 112A78.9464 78.9464 0 0 0 144 79.5L116 64.5L116 0Z"
        "M123 112A19 19 0 1 0 85 112A19 19 0 1 0 123 112Z")

# ---------------------------------------------------------------- 5x7 bitmap font
F = {
 "A": ["01110","10001","10001","11111","10001","10001","10001"],
 "B": ["11110","10001","10001","11110","10001","10001","11110"],
 "C": ["01110","10001","10000","10000","10000","10001","01110"],
 "D": ["11110","10001","10001","10001","10001","10001","11110"],
 "E": ["11111","10000","10000","11110","10000","10000","11111"],
 "F": ["11111","10000","10000","11110","10000","10000","10000"],
 "G": ["01110","10001","10000","10111","10001","10001","01111"],
 "H": ["10001","10001","10001","11111","10001","10001","10001"],
 "I": ["01110","00100","00100","00100","00100","00100","01110"],
 "J": ["00111","00010","00010","00010","00010","10010","01100"],
 "K": ["10001","10010","10100","11000","10100","10010","10001"],
 "L": ["10000","10000","10000","10000","10000","10000","11111"],
 "M": ["10001","11011","10101","10101","10001","10001","10001"],
 "N": ["10001","11001","10101","10011","10001","10001","10001"],
 "O": ["01110","10001","10001","10001","10001","10001","01110"],
 "P": ["11110","10001","10001","11110","10000","10000","10000"],
 "Q": ["01110","10001","10001","10001","10101","10010","01101"],
 "R": ["11110","10001","10001","11110","10100","10010","10001"],
 "S": ["01111","10000","10000","01110","00001","00001","11110"],
 "T": ["11111","00100","00100","00100","00100","00100","00100"],
 "U": ["10001","10001","10001","10001","10001","10001","01110"],
 "V": ["10001","10001","10001","10001","10001","01010","00100"],
 "W": ["10001","10001","10001","10101","10101","10101","01010"],
 "X": ["10001","10001","01010","00100","01010","10001","10001"],
 "Y": ["10001","10001","01010","00100","00100","00100","00100"],
 "Z": ["11111","00001","00010","00100","01000","10000","11111"],
 "0": ["01110","10011","10101","10101","11001","10001","01110"],
 "1": ["00100","01100","00100","00100","00100","00100","01110"],
 " ": ["00000"]*7,
 ">": ["01000","00100","00010","00001","00010","00100","01000"],
 ",": ["00000","00000","00000","00000","00110","00100","01000"],
 "'": ["00100","00100","01000","00000","00000","00000","00000"],
 ".": ["00000","00000","00000","00000","00000","01100","01100"],
 "·": ["00000","00000","00000","01100","01100","00000","00000"],
 "-": ["00000","00000","00000","11111","00000","00000","00000"],
 "/": ["00001","00001","00010","00100","01000","10000","10000"],
 "~": ["00000","00000","01000","10101","00010","00000","00000"],
 "@": ["01110","10001","10111","10101","10111","10000","01111"],
 "_": ["00000","00000","00000","00000","00000","00000","11111"],
 "↗": ["00000","01111","00011","00101","01001","10000","00000"],
}
# glyphs with marks above / below the 7-row body: (rows, y offset)
FX = {
 "Ç": (["01110","10001","10000","10000","10000","10001","01110","00100","01100"], 0),
 "İ": (["00100","00000","01110","00100","00100","00100","00100","00100","01110"], -2),
}

def glyph(ch):
    if ch in FX: return FX[ch]
    return F.get(ch, F[" "]), 0

def text_w(s, sc=1): return (len(s) * 6 - 1) * sc

def draw_text(buf, s, x, y, col, sc=1, glow=None, g=0.0):
    for ch in s:
        rows, yo = glyph(ch)
        for r, row in enumerate(rows):
            for c, b in enumerate(row):
                if b == "1":
                    px, py = x + c * sc, y + (r + yo) * sc
                    buf[py:py+sc, px:px+sc] = col
                    if glow is not None: glow[py:py+sc, px:px+sc] += col * g
        x += 6 * sc

# ---------------------------------------------------------------- seal rasterizer
def arc_pts(p0, p1, r, large, sweep, n=48):
    (x1, y1), (x2, y2) = p0, p1
    dx, dy = (x1 - x2) / 2, (y1 - y2) / 2
    d2 = dx*dx + dy*dy
    r = max(r, math.sqrt(d2))
    k = math.sqrt(max(0.0, (r*r - d2) / d2)) if d2 else 0
    if large == sweep: k = -k
    cx, cy = (x1 + x2) / 2 + k * dy, (y1 + y2) / 2 - k * dx
    a1 = math.atan2(y1 - cy, x1 - cx); a2 = math.atan2(y2 - cy, x2 - cx)
    da = a2 - a1
    if sweep and da < 0: da += 2 * math.pi
    if not sweep and da > 0: da -= 2 * math.pi
    return [(cx + r * math.cos(a1 + da * i / n), cy + r * math.sin(a1 + da * i / n)) for i in range(1, n + 1)]

def parse_path(d):
    toks = re.findall(r"[MLAZ]|-?\d*\.?\d+", d)
    polys, cur, anchors, i, cmd = [], [], [], 0, None
    while i < len(toks):
        t = toks[i]
        if t in "MLAZ": cmd = t; i += 1
        if cmd == "Z":
            polys.append(cur); cur = []; continue
        if cmd in "ML":
            p = (float(toks[i]), float(toks[i+1])); i += 2
            if cmd == "M": cur = [p]
            else: cur.append(p)
            anchors.append(p)
        elif cmd == "A":
            r = float(toks[i]); large, sweep = int(toks[i+3]), int(toks[i+4])
            p = (float(toks[i+5]), float(toks[i+6])); i += 7
            cur += arc_pts(cur[-1], p, r, large, sweep); anchors.append(p)
    return polys, anchors

def seal_mask(scale):
    polys, anchors = parse_path(SEAL)
    ss = 8
    w, h = round(208 * scale), round(224 * scale)
    im = Image.new("L", (w * ss, h * ss), 0); d = ImageDraw.Draw(im)
    for p in polys: d.polygon([(x * scale * ss, y * scale * ss) for x, y in p], fill=255)
    m = np.asarray(im.resize((w, h), Image.BOX), float) / 255 > 0.45
    anc = sorted({(min(w-1, round(x * scale)), min(h-1, round(y * scale))) for x, y in anchors})
    return m, anc

# ---------------------------------------------------------------- helpers
def blur(a, r):
    out = np.empty_like(a)
    for c in range(3):
        ch = Image.fromarray(np.clip(a[..., c], 0, 255).astype(np.uint8))
        out[..., c] = np.asarray(ch.filter(ImageFilter.GaussianBlur(r)), float)
    return out

def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def seg(t, a, b): return ease((t - a) / (b - a))
BAYER = np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]]) / 16 + 1/32

def hash01(x, y): return ((x * 73856093) ^ (y * 19349663)) % 997 / 997

# ---------------------------------------------------------------- shared
def put(buf, glow, x, y, col, g=0.0, top=1):
    x, y = math.floor(x + 0.5), math.floor(y + 0.5)
    h, w = buf.shape[:2]
    if top < y < h - 1 and 0 < x < w - 1:
        buf[y, x] = col
        if g: glow[y, x] += col * g

def finish(buf, glow, r1=1.6, r2=4.5):
    g = blur(glow, r1) * 0.8 + blur(glow, r2) * 0.3
    img = buf + np.floor(g / 10) * 10
    return np.clip(img, 0, 255).astype(np.uint8)

# Everything renders as light-on-black intensity, then maps onto GitHub's two page backgrounds.
THEMES = {
    "dark":  (np.array([13, 17, 23], float),   np.array([242, 241, 237], float)),   # bg #0d1117 -> bone
    "light": (np.array([255, 255, 255], float), np.array([31, 35, 40], float)),     # bg #ffffff -> #1f2328
}
def themed(arr, mode):
    bg, fg = THEMES[mode]
    i = arr.astype(float) / 255
    return np.clip(bg + i * (fg - bg), 0, 255).astype(np.uint8)

def save_gif(frames, base, h, scale=SCALE):
    """Transparent background: pixels with (almost) no light become GIF-transparent,
    the rest is coloured for the theme. Works on GitHub dark, dark dimmed, light, high contrast."""
    for mode in THEMES:
        fr = [themed(f, mode) for f in frames]
        masks = [f.max(axis=2) < 14 for f in frames]               # no content here -> transparent
        fw = fr[0].shape[1]
        sample = Image.new("RGB", (fw, h * 8))
        for i, f in enumerate(fr[:: max(1, len(fr) // 8)][:8]): sample.paste(Image.fromarray(f), (0, h * i))
        pal = sample.quantize(47, method=Image.Quantize.MEDIANCUT)
        p = pal.getpalette()[:47 * 3] + [255, 0, 255] * (256 - 47)   # index 47 = transparent key
        pal.putpalette(p)
        out = []
        for f, m in zip(fr, masks):
            q = np.array(Image.fromarray(f).quantize(palette=pal, dither=Image.Dither.NONE))
            q[m] = 47
            im = Image.fromarray(q.astype(np.uint8), "P"); im.putpalette(p)
            out.append(im.resize((fw * scale, h * scale), Image.NEAREST))
        out[0].save(f"{base}-{mode}.gif", save_all=True, append_images=out[1:], duration=DELAY,
                    loop=0, optimize=False, disposal=2, transparency=47)

# ================================================================= HEADER
events = []   # per frame: (text, cursor_on)
for title in TITLES:
    events += [("", (k // 7) % 2 == 0) for k in range(14)]
    for i in range(1, len(title) + 1):
        events += [(title[:i], True)] * (2 if title[i-1] == " " else 1)
    events += [(title, (k // 8) % 2 == 0) for k in range(64)]
    for i in range(len(title) - 1, -1, -1):
        events += [(title[:i], True)]
N = len(events)

HS = SCALE                                 # header renders at screen resolution
HH, BAR = 34 * HS, -1
MSC = 0.125 * HS                           # 16-unit grid -> 4 screen px, 1-px detail
MASK, ANCH = seal_mask(MSC)
MH, MW = MASK.shape
TX, TY = PAD * HS, ((HH // HS - 7) // 2) * HS
MX, MY = W * HS - PAD * HS - MW, TY + 7 * HS // 2 - round(112 * MSC)      # seal dot centred on the title's middle row
DCX, DCY = 104 * MSC, 112 * MSC
GX, GY = MX + DCX, MY + DCY
YS, XS = np.nonzero(MASK)
DIST = np.hypot(XS + 0.5 - DCX, YS + 0.5 - DCY)
NOISE = np.array([hash01(x, y) for x, y in zip(XS, YS)])
IS_DOT = DIST <= 19 * MSC + 0.6

def header_bg():
    return np.zeros((HH, W * HS, 3))                # no frame, no bar: sits on the page background
HBG = header_bg()

def ring(buf, glow, r, col, g, frac=1.0):
    steps = max(8, int(r * 7))
    for i in range(int(steps * frac)):
        a = -math.pi / 2 + 2 * math.pi * i / steps
        put(buf, glow, GX + r * math.cos(a) - 0.5, GY + r * math.sin(a) - 0.5, col, g, top=BAR)

def draw_seal(buf, glow, t):
    u = t / N
    P = lambda x, y, c, g=0.0: put(buf, glow, x, y, c, g, top=BAR)
    # 1) an eye opens around the dot, looks around, blinks, closes back into the dot
    if u < 0.30:
        open_ = seg(u, 0.00, 0.05) * (1 - seg(u, 0.25, 0.30))
        blink = 1 - (seg(u, 0.175, 0.19) - seg(u, 0.19, 0.205))
        h = 4 * HS * open_ * blink
        a = 8 * HS * (0.35 + 0.65 * seg(u, 0.0, 0.05)) * (1 - 0.6 * seg(u, 0.27, 0.30))
        look = 1.6 * HS * (seg(u, 0.07, 0.10) - 2 * seg(u, 0.12, 0.15) + seg(u, 0.20, 0.23))
        lid = lambda xi: round(h * (1 - (xi / a) ** 2)) if abs(xi) <= a else 0
        for xi in range(-int(a), int(a) + 1):
            y0, y1 = sorted((lid(xi), lid(xi - 1 if xi > 0 else xi + 1)))
            for yy in range(y0, max(y0, y1 - 1) + 1):          # continuous lid line
                for sgn in (-1, 1): P(GX - 0.5 + xi, GY - 0.5 + sgn * yy, BONE, 0.25)
        for x, y, dot in zip(XS, YS, IS_DOT):
            if dot and (abs(MY + y + 0.5 - GY) <= h - 0.6 or h < 1):
                P(MX + x + look, MY + y, BONE if h >= 1 else FOG, 0.35)
        if h >= 2 * HS: P(GX + look - 1.5 * HS, GY - 1.5 * HS, BONE, 0.9); P(GX + look - 1.5 * HS + 1, GY - 1.5 * HS, BONE, 0.9)
        return
    # 2) ripples + axes, 3) seal grows outward, 4) hold + glint, 5) dissolves back to the dot
    rip = seg(u, 0.30, 0.46); fade = 1 - seg(u, 0.62, 0.72)
    if rip > 0 and fade > 0:
        for r_u, delay in [(40, 0.0), (104, 0.25)]:
            p = max(0.0, min(1.0, (rip - delay) / (1 - delay)))
            if p > 0: ring(buf, glow, r_u * MSC * (0.4 + 0.6 * p), SMOKE * fade + INK * (1 - fade), 0.2 * fade, frac=p)
        ax = int((MW / 2 + 5 * HS) * seg(u, 0.32, 0.44)); col = ASH * fade + INK * (1 - fade)
        for d in range(-ax, ax + 1, 2 * HS):
            P(GX - 0.5 + d, GY - 0.5, col); P(GX - 0.5, GY - 0.5 + d, col)
    an = seg(u, 0.38, 0.46) * fade
    for i, (x, y) in enumerate(ANCH):
        if hash01(i, 7) < an: P(MX + x, MY + y, FOG, 0.2)
    rmax = DIST.max()
    grow = seg(u, 0.40, 0.66) * (rmax + 3 * HS); out = seg(u, 0.84, 0.98) * (rmax + 3 * HS)
    pulse = math.sin(math.pi * seg(u, 0.70, 0.82))
    for x, y, d, n, dot in zip(XS, YS, DIST, NOISE, IS_DOT):
        if dot: P(MX + x, MY + y, BONE, 0.3 + 0.9 * pulse); continue
        r = d + 2.5 * HS * n
        if r > grow: continue
        if (rmax + 2.5 * HS - r) < out * (0.6 + 0.4 * BAYER[(y // HS) % 4, (x // HS) % 4]): continue
        edge = grow - r < 2.2 * HS and u < 0.68
        P(MX + x, MY + y, BONE if edge else PAPER, 0.8 if edge else 0.05)

def render_header(t):
    buf = HBG.copy(); glow = np.zeros_like(buf)
    txt, cur = events[t]
    draw_text(buf, ">", TX, TY, SMOKE, sc=HS)
    draw_text(buf, txt, TX + 10 * HS, TY, BONE, sc=HS, glow=glow, g=0.15)
    if cur:
        cx = TX + (10 + len(txt) * 6) * HS
        buf[TY:TY + 7 * HS, cx:cx + 4 * HS] = BONE; glow[TY:TY + 7 * HS, cx:cx + 4 * HS] += BONE * 0.5
    draw_seal(buf, glow, t)
    return finish(buf, glow, 1.6 * HS, 4.5 * HS)

# ================================================================= FOOTER
FH, FN = 48, 200                           # height, frames (8 s)
CELLS = [(x + (2 if (y // 3) % 2 else 0), y) for y in range(2, FH - 1, 3) for x in range(2, W - 2, 4)]
JIT = [hash01(x, y) for x, y in CELLS]

FX_ = np.arange(W)[None, :].repeat(FH, 0)
FY_ = np.arange(FH)[:, None].repeat(W, 1)
FBAYER = BAYER[FY_ % 4, (FX_ // 2) % 4]          # 2-px wide cells -> woven, thread-like texture

def render_footer(t):
    """1-bit footer: every pixel is either full ink (fg) or transparent. Tone comes from dither density."""
    ph = 2 * math.pi * t / FN
    s = 52 * math.sin(ph)                  # the surface sways right, then left, then right...
    lam, amp, mid = 150, 8, 17
    x = np.arange(W, dtype=float)
    curves = []
    for k, (off, a_) in enumerate([(0.0, 1.0), (2.1, 0.8), (4.2, 0.6)]):
        curves.append(mid + amp * a_ * np.sin(2 * np.pi * (x - s) / lam + off + 0.5 * math.sin(ph + k)))
    surface = np.minimum.reduce(curves)[None, :]
    depth = np.clip((FY_ - surface) / (FH - surface), 0, 1)
    below = FY_ >= surface - 0.5
    density = np.where(below, 0.10 + 0.40 * depth ** 1.3, 0.0)    # filled underneath, denser toward the bottom
    on = density > FBAYER
    d = np.minimum.reduce([np.abs(FY_ - c[None, :]) for c in curves])
    on &= d > 2.0                                                  # a clear channel around the threads
    on |= d < 0.75                                                 # the three surface threads stay solid
    out = np.zeros((FH, W, 3), np.uint8); out[on] = 255
    return out

# ================================================================= link buttons (clickable in README)
BEHANCE_ICON = ["1110001111",
                "1001000000",
                "1110001110",
                "1001010001",
                "1001011111",
                "1001010000",
                "1110001111"]

CONTRA_TOP = ["....#.#....",
              "....#.#....",
              "...##.##...",
              ".####.####.",
              "#####.#####"]
def contra_icon():
    """Contra's four-point star: concave sides, split by a 1-px cross (11 x 11)."""
    return CONTRA_TOP + ["..........."] + CONTRA_TOP[::-1]

def icon_mask(kind):
    """Icon at screen resolution: pixel-art icons as 2x2 blocks, the VEFK seal with 1-px detail."""
    if kind == "behance": m = np.array([[ch == "1" for ch in r] for r in BEHANCE_ICON])
    elif kind == "contra": m = np.array([[ch == "#" for ch in r] for r in contra_icon()])
    else: return seal_mask(0.09375)[0]                            # VEFK Seal C, 20 x 21 screen px
    return np.kron(m, np.ones((SCALE, SCALE), bool))

BUTTONS = [("vefkhq", "VEFKHQ"), ("vefk", "VEFKMEDIA.COM")]

def make_button(kind, label):
    """Returns (intensity, alpha) at screen resolution. Transparent fill, thin outline, icon + label."""
    S = SCALE
    ic = icon_mask(kind)
    h = 18 * S; iw = ic.shape[1]
    w = 7 * S + iw + 5 * S + text_w(label + " ↗", S) + 7 * S
    b = np.zeros((h, w, 3)); a = np.zeros((h, w), bool)
    edge = np.zeros((h, w), bool); edge[:S, :] = edge[-S:, :] = edge[:, :S] = edge[:, -S:] = True
    b[edge] = 80; a |= edge                                        # outline in a mid tone
    ys, xs = np.nonzero(ic); oy = (h - ic.shape[0]) // 2
    b[oy + ys, 7 * S + xs] = 255; a[oy + ys, 7 * S + xs] = True
    t = np.zeros((h, w, 3)); x = 7 * S + iw + 5 * S
    draw_text(t, label, x, 6 * S, np.array([255., 255, 255]), sc=S)
    draw_text(t, "↗", x + text_w(label + " ", S) + S, 6 * S, np.array([150., 150, 150]), sc=S)
    m = t.max(axis=2) > 0; b[m] = t[m]; a |= m
    return b.astype(np.uint8), a

# One asset for every theme: a single mid grey that reads on white and on #0d1117,
# tone carried by 1-bit ordered dither, everything else GIF/PNG-transparent.
INKN = (120, 126, 135)        # ~4.3:1 on white, ~4.4:1 on GitHub dark

def save_gif_neutral(frames, base, h, scale=SCALE):
    pal = list(INKN) + [255, 0, 255] * 255                       # 0 = ink, 1 = transparent
    out = []
    for f in frames:
        i = f.max(axis=2).astype(float) / 255
        H_, W_ = i.shape
        thr = BAYER[np.arange(H_)[:, None] % 4, np.arange(W_)[None, :] % 4]
        on = (i > 0.4) | ((i > thr) & (i > 0.05))
        q = np.where(on, 0, 1).astype(np.uint8)
        im = Image.fromarray(q, "P"); im.putpalette(pal)
        out.append(im.resize((W_ * scale, H_ * scale), Image.NEAREST))
    out[0].save(f"{base}.gif", save_all=True, append_images=out[1:], duration=DELAY,
                loop=0, optimize=False, disposal=2, transparency=1)

if __name__ == "__main__":
    for kind, label in BUTTONS:
        arr, alpha = make_button(kind, label)
        rgba = np.zeros(alpha.shape + (4,), np.uint8); rgba[alpha] = INKN + (255,)
        Image.fromarray(rgba, "RGBA").save(f"b-{kind}.png")
    save_gif_neutral([render_header(t) for t in range(N)], "head", HH, scale=1)
    save_gif_neutral([render_footer(t) for t in range(FN)], "foot", FH)
    print(f"header {N} frames {N*DELAY/1000:.1f}s, footer {FN} frames {FN*DELAY/1000:.1f}s")
