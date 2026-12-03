#!/usr/bin/env python3
"""Render the Cutest Kitten entry image (build-time only).

Draws a warm storybook illustration of a tiny ginger kitten sitting in an
open cardboard box, one paw resting on a red ball of yarn, gazing at the
viewer with big hopeful eyes. Rendered at 2x and downscaled to 1024x1024
for smooth edges. Fully deterministic: fixed seed, no network, no time.
"""
import math
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

SS = 2                      # supersample factor
W = H = 1024 * SS           # working canvas
OUT = "entry.png"
SEED = 20261203

# ---- palette (warm storybook) ----
BG_TOP = (255, 237, 214)
BG_BOT = (255, 214, 168)
RUG = (242, 200, 155)
BOX = (201, 143, 78)
BOX_DARK = (169, 111, 51)
BOX_TAPE = (232, 200, 138)
BOX_IN = (140, 88, 38)
FUR = (246, 168, 96)
FUR_DARK = (224, 138, 60)
FUR_LIGHT = (255, 205, 150)
CREAM = (255, 243, 224)
CREAM_SOFT = (255, 233, 201)
EAR_PINK = (245, 168, 160)
NOSE_PINK = (232, 122, 122)
BLUSH = (244, 150, 140)
EYE_IRIS = (216, 122, 30)
EYE_RIM = (150, 82, 16)
PUPIL = (43, 27, 18)
YARN = (217, 79, 61)
YARN_DARK = (178, 58, 44)
INK = (122, 74, 33)         # text / line brown
WHISKER = (120, 84, 52)

rng = random.Random(SEED)


def layer():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def paste(base, lay):
    base.alpha_composite(lay)


def vgrad(img):
    """Warm vertical gradient background."""
    top = Image.new("RGB", (1, H))
    px = top.load()
    for y in range(H):
        t = y / (H - 1)
        px[0, y] = tuple(int(BG_TOP[i] + (BG_BOT[i] - BG_TOP[i]) * t)
                         for i in range(3))
    img.paste(top.resize((W, H)))


def soft_ellipse(d, box, fill):
    d.ellipse(box, fill=fill)


def main():
    img = Image.new("RGBA", (W, H), (255, 255, 255, 255))
    vgrad(img)

    # ---- soft bokeh circles in the background ----
    bok = layer()
    bd = ImageDraw.Draw(bok)
    for _ in range(26):
        x = rng.randint(60, W - 60)
        y = rng.randint(60, 1150)
        r = rng.randint(40, 170)
        a = rng.randint(18, 55)
        col = (255, 250, 235, a) if rng.random() < 0.6 else (255, 205, 140, a)
        bd.ellipse([x - r, y - r, x + r, y + r], fill=col)
    paste(img, bok)

    # ---- rug under the box ----
    rug = layer()
    rd = ImageDraw.Draw(rug)
    rd.ellipse([224, 1620, 1824, 1980], fill=RUG + (255,))
    rd.ellipse([300, 1660, 1748, 1940], fill=(248, 214, 172, 255))
    paste(img, rug)

    # ---- soft shadow under the box ----
    sh = layer()
    sd = ImageDraw.Draw(sh)
    sd.ellipse([420, 1680, 1628, 1840], fill=(120, 70, 30, 70))
    paste(img, sh.filter(ImageFilter.GaussianBlur(28)))

    # ---- box: back interior + open side flaps ----
    bx = layer()
    xd = ImageDraw.Draw(bx)
    # interior back panel (dark, behind the kitten)
    xd.rectangle([600, 1180, 1448, 1440], fill=BOX_IN + (255,))
    # left flap, open outward
    xd.polygon([(600, 1240), (300, 1120), (300, 1500), (600, 1560)],
               fill=BOX_DARK + (255,))
    xd.polygon([(600, 1240), (300, 1120), (300, 1200), (600, 1320)],
               fill=BOX_TAPE + (255,))
    # right flap, open outward
    xd.polygon([(1448, 1240), (1748, 1120), (1748, 1500), (1448, 1560)],
               fill=BOX_DARK + (255,))
    xd.polygon([(1448, 1240), (1748, 1120), (1748, 1200), (1448, 1320)],
               fill=BOX_TAPE + (255,))
    paste(img, bx)

    # (no tail: the box + yarn ball already carry the scene; a tail here
    #  read as a stray blob in QC)

    # ---- kitten chest (cream) behind the box front ----
    ch = layer()
    cd = ImageDraw.Draw(ch)
    cd.ellipse([724, 1180, 1324, 1620], fill=CREAM + (255,))
    # faint tabby stripes on the chest
    for i, yy in enumerate((1290, 1360, 1430)):
        cd.arc([820, yy - 40, 1228, yy + 90], 20, 160,
               fill=FUR_DARK + (110,), width=14)
    paste(img, ch)

    # ---- ears: soft rotated ellipses, tucked behind the head ----
    def ear(cx, cy, angle, bbox, fill):
        lay = layer()
        d = ImageDraw.Draw(lay)
        d.ellipse(bbox, fill=fill)
        return lay.rotate(angle, resample=Image.BICUBIC, center=(cx, cy))

    # left ear + inner ear (tall narrow ovals, splayed outward, sunk into head)
    paste(img, ear(790, 375, 32, [660, 150, 920, 600], FUR + (255,)))
    paste(img, ear(790, 380, 32, [720, 240, 860, 520], EAR_PINK + (255,)))
    # right ear + inner ear
    paste(img, ear(1258, 375, -32, [1128, 150, 1388, 600], FUR + (255,)))
    paste(img, ear(1258, 380, -32, [1188, 240, 1328, 520], EAR_PINK + (255,)))

    # ---- head ----
    hd = layer()
    dd = ImageDraw.Draw(hd)
    # soft shadow under the chin
    dd.ellipse([800, 1150, 1248, 1420], fill=(150, 90, 40, 60))
    dd.ellipse([564, 400, 1484, 1320], fill=FUR + (255,))
    # forehead tabby stripes
    for x0, x1, y0, y1 in ((880, 960, 470, 640), (990, 1060, 440, 620),
                           (1090, 1170, 470, 640)):
        dd.line([(x0, y0), (x1, y1)], fill=FUR_DARK + (200,), width=26)
    # cheek stripes
    for (x0, y0, x1, y1) in ((640, 900, 760, 940), (660, 980, 770, 1000),
                             (1408, 900, 1288, 940), (1388, 980, 1278, 1000)):
        dd.line([(x0, y0), (x1, y1)], fill=FUR_DARK + (150,), width=18)
    # cream muzzle + chin patch
    dd.ellipse([764, 880, 1284, 1230], fill=CREAM + (255,))
    paste(img, hd)

    # ---- fur stipple: deterministic texture near the head rim ----
    st = layer()
    sd = ImageDraw.Draw(st)
    cx, cy, r = 1024, 860, 460
    for _ in range(1600):
        ang = rng.uniform(0, 2 * math.pi)
        rr = r - rng.uniform(0, 90)
        x = cx + rr * math.cos(ang)
        y = cy + rr * math.sin(ang) * 0.98
        if y < 430:  # keep the forehead stripes clean
            continue
        c = FUR_DARK if rng.random() < 0.55 else FUR_LIGHT
        a = rng.randint(25, 70)
        s = rng.randint(2, 5)
        sd.ellipse([x - s, y - s, x + s, y + s], fill=c + (a,))
    paste(img, st)

    # ---- eyes: big, round, amber with double catchlights ----
    ey = layer()
    yd = ImageDraw.Draw(ey)
    for ex in (830, 1218):
        # eye white halo (cartoon softness)
        yd.ellipse([ex - 128, 702, ex + 128, 958], fill=(255, 250, 240, 255))
        # iris
        yd.ellipse([ex - 112, 718, ex + 112, 942], fill=EYE_IRIS + (255,))
        yd.ellipse([ex - 112, 718, ex + 112, 942], outline=EYE_RIM + (255,), width=8)
        # pupil
        yd.ellipse([ex - 62, 768, ex + 62, 892], fill=PUPIL + (255,))
        # catchlights: one big, one small
        yd.ellipse([ex - 58, 736, ex + 6, 800], fill=(255, 255, 255, 255))
        yd.ellipse([ex + 28, 850, ex + 60, 882], fill=(255, 255, 255, 230))
    paste(img, ey)

    # ---- nose, mouth, blush, whiskers ----
    fc = layer()
    fd = ImageDraw.Draw(fc)
    # blush cheeks
    fd.ellipse([648, 980, 828, 1060], fill=BLUSH + (95,))
    fd.ellipse([1220, 980, 1400, 1060], fill=BLUSH + (95,))
    # nose: small pink triangle
    fd.polygon([(972, 990), (1076, 990), (1024, 1052)], fill=NOSE_PINK + (255,))
    fd.polygon([(972, 990), (1076, 990), (1024, 1052)],
               outline=(190, 90, 90, 255), width=6)
    # mouth: two small curves
    fd.arc([962, 1040, 1024, 1120], 10, 170, fill=INK + (255,), width=8)
    fd.arc([1024, 1040, 1086, 1120], 10, 170, fill=INK + (255,), width=8)
    # whiskers
    for (x0, y0, x1, y1) in ((800, 1010, 600, 970), (810, 1060, 620, 1070),
                             (820, 1100, 640, 1160),
                             (1248, 1010, 1448, 970), (1238, 1060, 1428, 1070),
                             (1228, 1100, 1408, 1160)):
        fd.line([(x0, y0), (x1, y1)], fill=WHISKER + (200,), width=5)
    paste(img, fc)

    # ---- box front face (kitten sits behind it) ----
    bf = layer()
    bd = ImageDraw.Draw(bf)
    bd.rectangle([560, 1300, 1488, 1760], fill=BOX + (255,))
    bd.rectangle([560, 1300, 1488, 1336], fill=BOX_DARK + (255,))
    # tape strip down the middle
    bd.rectangle([990, 1336, 1058, 1760], fill=BOX_TAPE + (255,))
    bd.line([(560, 1300), (1488, 1300)], fill=(120, 76, 32, 255), width=6)
    # little "fragile" heart doodle on the box, bottom left
    hx, hy = 720, 1620
    bd.ellipse([hx - 26, hy - 14, hx + 2, hy + 14], fill=(255, 255, 255, 220))
    bd.ellipse([hx - 2, hy - 14, hx + 26, hy + 14], fill=(255, 255, 255, 220))
    bd.polygon([(hx - 26, hy), (hx + 26, hy), (hx, hy + 34)],
               fill=(255, 255, 255, 220))
    paste(img, bf)

    # ---- front paws draped over the box rim ----
    pw = layer()
    pd = ImageDraw.Draw(pw)
    for px in (880, 1168):
        pd.ellipse([px - 95, 1270, px + 95, 1410], fill=CREAM + (255,))
        pd.ellipse([px - 95, 1270, px + 95, 1410], outline=FUR_DARK + (120,), width=5)
        for dx in (-32, 0, 32):
            pd.line([(px + dx, 1360), (px + dx, 1400)], fill=FUR_DARK + (140,), width=6)
    paste(img, pw)

    # ---- red yarn ball on the floor, right of the box ----
    yb = layer()
    yd = ImageDraw.Draw(yb)
    # loose yarn tail curling on the floor
    yd.arc([1420, 1740, 1700, 1920], 300, 30, fill=YARN_DARK + (255,), width=16)
    yd.ellipse([1408, 1548, 1708, 1848], fill=YARN + (255,))
    yd.ellipse([1408, 1548, 1708, 1848], outline=YARN_DARK + (255,), width=8)
    # curved yarn wraps
    for bbox, a0, a1 in (([1420, 1560, 1696, 1780], 200, 340),
                         ([1420, 1620, 1696, 1840], 20, 160),
                         ([1430, 1680, 1686, 1840], 140, 300),
                         ([1440, 1550, 1700, 1720], 300, 60)):
        yd.arc(bbox, a0, a1, fill=YARN_DARK + (220,), width=12)
    paste(img, yb)

    # ---- kitten's paw resting on top of the yarn ball ----
    # foreleg reaching from the box edge to the ball
    pl = layer()
    pd = ImageDraw.Draw(pl)
    # foreleg: a clear bend from the box edge down to the ball
    pd.line([(1390, 1330), (1500, 1420), (1545, 1530)],
            fill=FUR + (255,), width=84, joint="curve")
    pd.ellipse([1470, 1470, 1660, 1620], fill=CREAM + (255,))
    pd.ellipse([1470, 1470, 1660, 1620], outline=FUR_DARK + (120,), width=5)
    for dx in (-36, 0, 36):
        pd.line([(1565 + dx, 1560), (1565 + dx, 1600)],
                fill=FUR_DARK + (140,), width=6)
    paste(img, pl)

    # ---- caption: one small line, low and clear of the kitten ----
    font = ImageFont.truetype("fonts/DejaVuSans-Bold.ttf", 92)
    tx = layer()
    td = ImageDraw.Draw(tx)
    msg = "adopt me?"
    tw = td.textlength(msg, font=font)
    td.text(((W - tw) / 2, 1880), msg, font=font, fill=INK + (255,))
    paste(img, tx)

    # ---- gentle vignette ----
    vg = Image.new("L", (W, H), 0)
    vd = ImageDraw.Draw(vg)
    vd.rectangle([0, 0, W, H], fill=58)
    vd.ellipse([140, 140, W - 140, H - 140], fill=0)
    vg = vg.filter(ImageFilter.GaussianBlur(180))
    img.paste(Image.new("RGBA", (W, H), (90, 50, 20, 255)), (0, 0), vg)

    out = img.convert("RGB").resize((1024, 1024), Image.LANCZOS)
    out.save(OUT, format="PNG", optimize=True)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
