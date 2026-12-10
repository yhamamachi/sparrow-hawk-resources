#!/usr/bin/env python3
"""Animation frames of the sparrow (pixel art by Yuya Hamamachi, CC BY 4.0, yhamamachi/sparrow-hawk-resources/pixel_art).

Base: SHv31.gif (64x64 shown at 4x). The pitchfork is taken out of the hand (the wing is rebuilt) and carried on the
back; the free wings hold the props. Output: <state>_<n>.png (64x64 RGBA) and preview.png.
Run: python3 -I make_sprites.py"""
import os
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "SHv31.gif")   # the original pixel art
SP = HERE                                     # output here
T = (0, 0, 0, 0)
BLK, WHT = (0, 0, 0, 255), (255, 255, 255, 255)
GRY, DGR = (194, 194, 209, 255), (126, 126, 143, 255)
ORG, RED, PCH = (242, 166, 94, 255), (186, 97, 86, 255), (255, 145, 102, 255)
GLS, SKY, GRN, SUN = (190, 225, 255, 255), (110, 170, 230, 255), (90, 160, 90, 255), (255, 220, 80, 255)
YEL, MTH, HND, MRD = (255, 220, 80, 255), (120, 40, 50, 255), (150, 100, 60, 255), (227, 105, 86, 255)


def px(im, x, y, c):
    if 0 <= x < 64 and 0 <= y < 64:
        im.putpixel((x, y), c)


def rect(im, x0, y0, x1, y1, c):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px(im, x, y, c)


def disc(im, cx, cy, r, c):
    for y in range(int(cy - r - 1), int(cy + r + 2)):
        for x in range(int(cx - r - 1), int(cx + r + 2)):
            if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                px(im, x, y, c)


def glyph(im, x, y, rows, c, shadow=True):
    if shadow:
        glyph(im, x + 1, y + 1, rows, BLK, False)
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch == "#":
                px(im, x + i, y + j, c)


def remove_fork(src):
    """the fork is in the left hand of the original: delete it and close the wing (outline rebuilt)"""
    im = src.copy()
    for y in range(64):
        for x in range(22):
            c = im.getpixel((x, y))
            if y < 27 or y >= 53 or c in (GRY, DGR) or (c == BLK and x < 19):
                im.putpixel((x, y), T)
    for y in range(29, 46):                      # only the centre lines were the shadow of the fork; the brown rim stays
        for x in tuple(range(9, 12)) + tuple(range(15, 18)):
            if im.getpixel((x, y)) == RED:
                im.putpixel((x, y), ORG)
    for y in range(27, 53):
        xs = [x for x in range(24) if im.getpixel((x, y)) in (ORG, RED)]
        if len(xs) >= 2:
            for x in range(min(xs), max(xs) + 1):
                if im.getpixel((x, y))[3] == 0:
                    im.putpixel((x, y), ORG)
    add = []
    for y in range(26, 56):
        for x in range(26):
            if im.getpixel((x, y))[3] == 0 and any(
                    0 <= x + dx < 64 and im.getpixel((x + dx, y + dy)) in (ORG, RED)
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                add.append((x, y))
    for p in add:
        im.putpixel(p, BLK)
    return im


def fork_on_back(w=64):
    """pitchfork behind the bird, tines above the right shoulder"""
    big = Image.new("RGBA", (w * 8, w * 8), T)
    d = ImageDraw.Draw(big)
    S = 8
    def L(p, q, wd, c):
        d.line([(p[0] * S, p[1] * S), (q[0] * S, q[1] * S)], fill=c, width=int(wd * S))
    a, b = (33, 48), (12, 13)          # shaft: hidden behind the body .. top
    n = (0.87, -0.49); u = (-0.49, -0.87)
    L(a, b, 4.2, BLK); L(a, b, 2.2, GRY)
    cb = [(b[0] + n[0] * k, b[1] + n[1] * k) for k in (-5, 5)]
    L(cb[0], cb[1], 3.6, BLK)
    tips = []
    for k in (-5, 0, 5):
        s = (b[0] + n[0] * k, b[1] + n[1] * k)
        e = (s[0] + u[0] * 11, s[1] + u[1] * 11)
        tips.append((s, e))
        L(s, e, 3.0, BLK)
    L(cb[0], cb[1], 1.6, GRY)
    for s, e in tips:
        L(s, e, 1.2, GRY)
    big = big.transpose(Image.FLIP_LEFT_RIGHT)   # tines above the right shoulder
    sm = big.resize((w, w), Image.NEAREST)
    # hard alpha, no blending
    out = Image.new("RGBA", (w, w), T)
    for y in range(w):
        for x in range(w):
            c = sm.getpixel((x, y))
            if c[3] >= 128:
                out.putpixel((x, y), (c[0], c[1], c[2], 255))
    return out


def base_bird():
    g = Image.open(SRC)
    g.seek(0)
    bird = remove_fork(g.convert("RGBA").resize((64, 64), Image.NEAREST))
    canvas = fork_on_back()
    canvas.alpha_composite(bird)
    return canvas


def bob(im, up):
    """breathing: whole sprite 1 px up, feet stay"""
    if not up:
        return im.copy()
    o = Image.new("RGBA", (64, 64), T)
    o.paste(im.crop((0, 1, 64, 56)), (0, 0))
    o.paste(im.crop((0, 55, 64, 64)), (0, 55))
    return o


def blink(im):
    f = im.copy()
    for ex in (28, 42):
        rect(f, ex, 16, ex + 4, 19, PCH)
        rect(f, ex, 18, ex + 4, 18, BLK)
    return f


QMARK = [".###.", "#...#", "....#", "..##.", "..#..", ".....", "..#.."]
QSMALL = ["###", "..#", ".##", "...", ".#."]
NOTE = ["...##.", "...#.#", "...#..", "...#..", "...#..", ".###..", "####..", ".##..."]


def mic(im, wave):
    """microphone held in the raised left wing, its head turned to the viewer; sound waves go out of it"""
    rect(im, 10, 28, 14, 41, BLK); rect(im, 11, 28, 13, 40, DGR); rect(im, 11, 29, 11, 39, GRY)   # handle on the wing
    disc(im, 12, 23, 7.2, BLK); disc(im, 12, 23, 5.8, GRY)
    disc(im, 12, 23, 3.6, DGR); disc(im, 12, 23, 2.6, GRY)                  # head seen from the front
    for y in range(17, 30):
        for x in range(6, 19):
            dd = (x - 12) ** 2 + (y - 23) ** 2
            if 12 < dd <= 33 and (x + y) % 2 == 0:
                px(im, x, y, DGR)
    px(im, 7, 20, WHT); px(im, 8, 19, WHT); px(im, 7, 21, WHT)
    import math
    for k in range(wave):                                                   # arcs grow out of the head
        r = 10 + 2.5 * k
        for deg in range(200, 341, 4):
            x, y = int(round(12 + r * math.cos(math.radians(deg)))), int(round(23 + r * math.sin(math.radians(deg))))
            if 0 <= x < 64 and 0 <= y < 64 and im.getpixel((x, y))[3] == 0:
                px(im, x, y, YEL)


def magnifier(im, k):
    """magnifier in the raised left wing, centred on the left eye (x28-32, y16-19), which shows large inside the lens"""
    cx, cy = 30, 18
    for i in range(16):                                                     # handle from the lens to the wing tip
        x, y = cx - 5 - int(i * 0.8), cy + 6 + i
        rect(im, x - 1, y - 1, x + 2, y + 2, BLK)
    for i in range(16):
        x, y = cx - 5 - int(i * 0.8), cy + 6 + i
        rect(im, x, y, x + 1, y + 1, HND)
    lens = Image.new("RGBA", im.size, T)
    disc(lens, cx, cy, 7.4, BLK); disc(lens, cx, cy, 5.9, (190, 225, 255, 120))
    im.alpha_composite(lens)
    ey = cy + (1 if k % 2 else 0)
    rect(im, cx - 3, ey - 3, cx + 3, ey + 3, BLK)                           # the eye, magnified
    rect(im, cx - 1, ey - 2, cx, ey - 1, WHT)
    for p in ((cx - 5, cy - 3), (cx - 4, cy - 4), (cx - 5, cy - 2)):
        px(im, p[0], p[1], WHT)


def pencil(im, k):
    """pencil in the raised left wing writing on a small floating note; k = 0..3 lines (text) appear, pencil wiggles"""
    PEN, WOOD, PNK = (255, 200, 60, 255), (240, 205, 160, 255), (240, 130, 140, 255)
    rect(im, 2, 3, 21, 17, BLK); rect(im, 3, 4, 20, 16, WHT)               # note
    for i in range(min(k + 1, 3)):
        rect(im, 5, 6 + i * 4, 5 + (10 if i < k or k == 3 else 5 + (k % 2) * 4), 6 + i * 4, DGR)
    wig = 1 if k % 2 else 0
    pts = [(9 + wig + int(i * 0.5), 42 - i) for i in range(27)]            # bottom (hand) -> tip
    for x, y in pts:
        rect(im, x - 1, y - 1, x + 3, y + 1, BLK)
    for n, (x, y) in enumerate(pts):
        c = PNK if n < 3 else PEN if n < 21 else WOOD
        rect(im, x, y, x + 2, y, c)
    x, y = pts[-1]
    rect(im, x, y - 1, x + 1, y - 1, BLK)


def beak(im, openness):
    """0 closed, 1 half, 2 wide open (beak is x34-41, y22-25; the chin below it is free)"""
    if openness == 0:
        return
    if openness == 1:
        rect(im, 35, 24, 40, 24, BLK)
        rect(im, 35, 25, 40, 26, BLK); rect(im, 36, 25, 39, 26, MTH)
        rect(im, 36, 27, 39, 27, ORG); rect(im, 36, 28, 39, 28, BLK)
        return
    rect(im, 35, 24, 40, 24, BLK)
    rect(im, 34, 25, 41, 29, BLK); rect(im, 35, 25, 40, 28, MTH); rect(im, 36, 27, 39, 28, MRD)
    rect(im, 35, 29, 40, 29, ORG); rect(im, 36, 30, 39, 30, BLK)


def original_frames():
    g = Image.open(SRC)
    fr = []
    for i in range(g.n_frames):
        g.seek(i)
        fr.append(g.convert("RGBA").resize((64, 64), Image.NEAREST))
    return fr


def build():
    orig = original_frames()                   # fork in the hand, as drawn
    base = base_bird()                         # fork on the back, free wings
    out = {"idle": [orig[0], orig[1]]}
    out["listen"] = []
    for k in range(4):
        f = bob(base, k % 2 == 1)
        mic(f, k)
        out["listen"].append(f)
    out["think"] = []
    for k in range(4):
        f = bob(base, False)
        magnifier(f, k)
        glyph(f, 33, 1 + (k % 2) * 2, QMARK, YEL)
        glyph(f, 41, 3 + ((k + 1) % 2) * 2, QSMALL, YEL)
        out["think"].append(f)
    out["write"] = []
    for k in range(4):
        f = bob(base, k % 2 == 1)
        pencil(f, k)
        out["write"].append(f)
    out["speak"] = []
    for k, o in enumerate([0, 1, 2, 1, 2, 0]):
        f = orig[k % 2].copy()
        beak(f, o)
        if o == 2:
            glyph(f, 49 + (k % 2) * 6, 9 - (k % 2) * 5, NOTE, YEL)
        out["speak"].append(f)
    return out


if __name__ == "__main__":
    for fn in os.listdir(SP):
        if fn.endswith(".png") and fn[:fn.rfind("_")] in ("idle", "listen", "think", "write", "speak"):
            os.remove(os.path.join(SP, fn))
    st = build()
    for name, frames in st.items():
        for i, f in enumerate(frames):
            f.save(os.path.join(SP, f"{name}_{i}.png"))
    cols = max(len(v) for v in st.values())
    S = 4
    sheet = Image.new("RGBA", (cols * 64 * S, len(st) * 64 * S), (40, 40, 60, 255))
    for r, (name, frames) in enumerate(st.items()):
        for c, f in enumerate(frames):
            b = f.resize((64 * S, 64 * S), Image.NEAREST)
            sheet.paste(b, (c * 64 * S, r * 64 * S), b)
    sheet.save(os.path.join(SP, "preview.png"))
    ms = {"idle": 400, "listen": 220, "think": 260, "write": 240, "speak": 140}   # frame times as in the demo
    for name, frames in st.items():                                              # animated previews <state>.gif (4x)
        big = [f.resize((64 * S, 64 * S), Image.NEAREST) for f in frames]
        big[0].save(os.path.join(SP, f"{name}.gif"), save_all=True, append_images=big[1:], duration=ms[name], loop=0,
                    disposal=2, transparency=0)
    print({k: len(v) for k, v in st.items()})
