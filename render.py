#!/usr/bin/env python3
"""Build-time renderer for the fridge-at-3am entry image.

One frame, one joke: someone shook the soda. A big red cola can stands
on the middle shelf of a dark fridge at 3:00 AM, fizz bursting out of
its tab, shaking so hard the other food is ducking for cover -- an egg
in a tiny helmet crouched behind the milk carton, a yogurt cup leaning
away with wide eyes, pickles peeking out of their jar, a cheese wedge
cowering on the shelf below. Fridge bulb glow from above, dark edges.

Renders entry.png (1024x1024, <=1 MiB) with PIL. Run at build time
only; the graded entrypoint main.py only copies this file to the
grader's output directory, so both grader runs see identical bytes.
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFont, ImageFilter

random.seed(7)

S = 2  # supersample factor; final image is 1024x1024
W = H = 1024 * S
HERE = os.path.dirname(os.path.abspath(__file__))

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(size, bold=True):
    return ImageFont.truetype(FONT_BOLD if bold else FONT, size)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vertical_gradient(top, bottom):
    grad = Image.new("RGB", (1, H))
    px = grad.load()
    for y in range(H):
        px[0, y] = lerp(top, bottom, y / (H - 1))
    return grad.resize((W, H))


def rr(d, box, rad, **kw):
    d.rounded_rectangle(box, radius=rad, **kw)


img = vertical_gradient((16, 42, 66), (7, 18, 30))
d = ImageDraw.Draw(img, "RGBA")

# --- fridge side walls: darker edges, lighter middle -------------------
d.rectangle([0, 0, 90 * S, H], fill=(5, 13, 22, 255))
d.rectangle([W - 90 * S, 0, W, H], fill=(5, 13, 22, 255))
d.rectangle([0, 0, W, 46 * S], fill=(6, 15, 25, 255))

# --- back-wall glow pool under the bulb ---------------------------------
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
gd = ImageDraw.Draw(glow)
gd.ellipse([512 * S - 560 * S, -260 * S, 512 * S + 560 * S, 620 * S],
           fill=(255, 214, 110, 60))
glow = glow.filter(ImageFilter.GaussianBlur(120))
img.paste(Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB"), (0, 0))
d = ImageDraw.Draw(img, "RGBA")

# --- light cone from the bulb -------------------------------------------
cone = Image.new("RGBA", (W, H), (0, 0, 0, 0))
cd = ImageDraw.Draw(cone)
cd.polygon([(512 * S - 40 * S, 96 * S), (512 * S + 40 * S, 96 * S),
            (512 * S + 330 * S, 780 * S), (512 * S - 330 * S, 780 * S)],
           fill=(255, 222, 130, 26))
cone = cone.filter(ImageFilter.GaussianBlur(18))
img.paste(Image.alpha_composite(img.convert("RGBA"), cone).convert("RGB"), (0, 0))
d = ImageDraw.Draw(img, "RGBA")

# --- shelves --------------------------------------------------------------
SHELF = (29, 66, 88)
SHELF_TOP = (58, 110, 138)
for y in (352 * S, 696 * S):
    rr(d, [70 * S, y, W - 70 * S, y + 26 * S], 10 * S, fill=SHELF)
    d.rectangle([70 * S, y, W - 70 * S, y + 6 * S], fill=SHELF_TOP)

# --- fridge bulb, top centre ----------------------------------------------
bx, by = 512 * S, 78 * S
halo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
hd = ImageDraw.Draw(halo)
hd.ellipse([bx - 150 * S, by - 120 * S, bx + 150 * S, by + 150 * S],
           fill=(255, 226, 140, 90))
halo = halo.filter(ImageFilter.GaussianBlur(60))
img.paste(Image.alpha_composite(img.convert("RGBA"), halo).convert("RGB"), (0, 0))
d = ImageDraw.Draw(img, "RGBA")
d.ellipse([bx - 46 * S, by - 40 * S, bx + 46 * S, by + 40 * S], fill=(255, 244, 200))
d.ellipse([bx - 28 * S, by - 26 * S, bx + 28 * S, by + 26 * S], fill=(255, 252, 230))
d.rectangle([bx - 12 * S, by - 62 * S, bx + 12 * S, by - 38 * S], fill=(120, 120, 120))

# --- clock: 3:00 AM, top-left ----------------------------------------------
rr(d, [52 * S, 52 * S, 300 * S, 148 * S], 16 * S, fill=(4, 16, 10, 235),
   outline=(40, 90, 60), width=3 * S)
f_clock = font(56 * S)
d.text((70 * S, 62 * S), "3:00", font=f_clock, fill=(110, 255, 150))
f_am = font(30 * S)
d.text((228 * S, 92 * S), "AM", font=f_am, fill=(110, 255, 150))

# --- helpers for worried food faces ---------------------------------------


def worried_eyes(dd, cx, cy, dx, r, pupil_r, brow=True):
    for sgn in (-1, 1):
        ex = cx + sgn * dx
        dd.ellipse([ex - r, cy - r, ex + r, cy + r], fill=(255, 255, 255),
                   outline=(30, 30, 30), width=2 * S)
        dd.ellipse([ex - pupil_r, cy - pupil_r, ex + pupil_r, cy + pupil_r],
                   fill=(20, 20, 20))
        dd.ellipse([ex - pupil_r // 2, cy - pupil_r, ex + pupil_r // 2,
                    cy - pupil_r // 3], fill=(255, 255, 255))
    if brow:
        for sgn in (-1, 1):
            ex = cx + sgn * dx
            dd.line([ex - r, cy - r - 12 * S, ex + r, cy - r - 20 * S],
                    fill=(30, 30, 30), width=4 * S)


def sweat(dd, x, y):
    dd.ellipse([x - 7 * S, y - 12 * S, x + 7 * S, y + 6 * S],
               fill=(170, 220, 255))
    dd.polygon([(x - 7 * S, y - 8 * S), (x + 7 * S, y - 8 * S), (x, y - 22 * S)],
               fill=(170, 220, 255))

# --- milk carton, left of the can (egg hides behind it) --------------------
mx0, mx1 = 150 * S, 300 * S
my0, my1 = 470 * S, 696 * S
# carton body
rr(d, [mx0, my0 + 60 * S, mx1, my1], 12 * S, fill=(235, 244, 250),
   outline=(160, 190, 205), width=3 * S)
# gable top
d.polygon([(mx0, my0 + 62 * S), (mx0 + 22 * S, my0), (mx1 - 22 * S, my0),
           (mx1, my0 + 62 * S)], fill=(215, 232, 242),
          outline=(160, 190, 205))
d.polygon([(mx0 + 22 * S, my0), (mx1 - 22 * S, my0), (mx1 - 40 * S, my0 + 26 * S),
           (mx0 + 40 * S, my0 + 26 * S)], fill=(200, 220, 235))
# blue label band + MILK
d.rectangle([mx0, my0 + 130 * S, mx1, my0 + 210 * S], fill=(43, 108, 196))
f_milk = font(44 * S)
d.text((mx0 + 18 * S, my0 + 138 * S), "MILK", font=f_milk, fill=(255, 255, 255))
# cow spots
d.ellipse([mx0 + 18 * S, my0 + 240 * S, mx0 + 55 * S, my0 + 272 * S], fill=(40, 40, 40))
d.ellipse([mx1 - 58 * S, my0 + 248 * S, mx1 - 20 * S, my0 + 278 * S], fill=(40, 40, 40))
# milk's worried eyes (it is hiding too)
worried_eyes(d, (mx0 + mx1) // 2, my0 + 92 * S, 26 * S, 13 * S, 6 * S)

# --- egg in a tiny helmet, peeking over the milk carton ---------------------
ex, ey = 225 * S, 452 * S
d.ellipse([ex - 52 * S, ey - 58 * S, ex + 52 * S, ey + 58 * S], fill=(250, 246, 232),
          outline=(200, 190, 165), width=3 * S)
worried_eyes(d, ex, ey + 10 * S, 22 * S, 12 * S, 5 * S)
# little yellow helmet (sits above the eyes, brim clear of them)
d.pieslice([ex - 56 * S, ey - 82 * S, ex + 56 * S, ey - 10 * S], 180, 360,
           fill=(255, 205, 40), outline=(180, 130, 0), width=3 * S)
d.rectangle([ex - 62 * S, ey - 18 * S, ex + 62 * S, ey - 8 * S], fill=(255, 205, 40))
sweat(d, ex + 58 * S, ey - 30 * S)

# --- THE SODA CAN, hero, centre of the middle shelf -------------------------
cx0, cx1 = 420 * S, 604 * S
cy0, cy1 = 448 * S, 696 * S
# shaking motion lines
for side in (-1, 1):
    for i, (yy, ln) in enumerate(((500, 46), (560, 60), (620, 50))):
        x = cx0 - 26 * S - i * 16 * S if side < 0 else cx1 + 26 * S + i * 16 * S
        d.line([x, yy * S, x + side * ln * S, yy * S],
               fill=(255, 240, 170, 220), width=7 * S)
# can body
rr(d, [cx0, cy0 + 26 * S, cx1, cy1], 18 * S, fill=(214, 38, 61),
   outline=(120, 10, 25), width=3 * S)
# silver top
d.ellipse([cx0, cy0, cx1, cy0 + 52 * S], fill=(205, 208, 212),
          outline=(140, 142, 148), width=3 * S)
d.ellipse([cx0 + 14 * S, cy0 + 8 * S, cx1 - 14 * S, cy0 + 44 * S],
          fill=(225, 228, 232))
# bent tab, about to pop
d.rounded_rectangle([cx0 + 66 * S, cy0 + 12 * S, cx0 + 118 * S, cy0 + 40 * S],
                    radius=10 * S, fill=(160, 164, 170),
                    outline=(110, 112, 118), width=2 * S)
# white wave band + COLA
d.rectangle([cx0, cy0 + 128 * S, cx1, cy0 + 208 * S], fill=(255, 255, 255))
d.polygon([(cx0, cy0 + 128 * S), (cx1, cy0 + 128 * S), (cx1, cy0 + 168 * S),
           (cx0, cy0 + 208 * S)], fill=(255, 255, 255))
f_cola = font(64 * S)
d.text((cx0 + 26 * S, cy0 + 138 * S), "COLA", font=f_cola, fill=(214, 38, 61))
# highlight stripe
d.rectangle([cx0 + 16 * S, cy0 + 40 * S, cx0 + 34 * S, cy1 - 12 * S],
            fill=(255, 255, 255, 70))
# fizz bursting out of the tab
for (fx, fy, fr) in ((512, 428, 26), (486, 408, 18), (540, 404, 20),
                     (462, 436, 12), (566, 432, 13), (512, 384, 14),
                     (440, 470, 9), (588, 468, 9)):
    d.ellipse([(fx - fr) * S, (fy - fr) * S, (fx + fr) * S, (fy + fr) * S],
              fill=(255, 255, 255, 235), outline=(200, 220, 235), width=2 * S)
# can's own scared face: eyes squeezed shut in the red zone above the
# band, small "o" mouth below them -- never touching the COLA band
for sgn in (-1, 1):
    exx = 512 * S + sgn * 34 * S
    d.arc([exx - 16 * S, cy0 + 76 * S, exx + 16 * S, cy0 + 108 * S], 200, 340,
          fill=(90, 0, 10), width=6 * S)
d.ellipse([512 * S - 8 * S, cy0 + 112 * S, 512 * S + 8 * S, cy0 + 126 * S],
          outline=(90, 0, 10), width=4 * S)

# --- yogurt cup, right, leaning away ---------------------------------------
yx0, yx1 = 700 * S, 850 * S
yy0, yy1 = 520 * S, 696 * S
# cup body, tilted a touch
d.polygon([(yx0 + 8 * S, yy0 + 30 * S), (yx1 - 8 * S, yy0 + 30 * S),
           (yx1 - 26 * S, yy1), (yx0 + 26 * S, yy1)], fill=(255, 245, 250),
          outline=(220, 170, 195), width=3 * S)
rr(d, [yx0, yy0, yx1, yy0 + 34 * S], 12 * S, fill=(255, 120, 170),
   outline=(200, 70, 120), width=3 * S)
f_yog = font(30 * S)
d.text((yx0 + 34 * S, yy0 + 96 * S), "YOGURT", font=f_yog, fill=(190, 60, 110))
worried_eyes(d, (yx0 + yx1) // 2, yy0 + 58 * S, 30 * S, 14 * S, 6 * S)
# little "o" mouth, clear of the YOGURT label above it
d.ellipse([775 * S - 8 * S, 662 * S, 775 * S + 8 * S, 678 * S],
          outline=(120, 40, 70), width=4 * S)
sweat(d, yx1 + 6 * S, yy0 + 70 * S)

# --- bottom shelf: pickle jar + cheese wedge --------------------------------
# pickle jar
jx0, jx1 = 250 * S, 430 * S
jy0, jy1 = 780 * S, 1000 * S
rr(d, [jx0, jy0, jx1, jy1], 18 * S, fill=(190, 220, 150, 200),
   outline=(120, 150, 90), width=3 * S)
rr(d, [jx0 - 8 * S, jy0 - 26 * S, jx1 + 8 * S, jy0 + 8 * S], 10 * S,
   fill=(90, 140, 60))
# two pickles peeking out of the jar, overlapping the lid
for px, tilt in ((300, -8), (380, 10)):
    d.rounded_rectangle([px * S - 30 * S, 756 * S, px * S + 30 * S, 820 * S],
                        radius=28 * S, fill=(110, 170, 60),
                        outline=(60, 110, 30), width=3 * S)
    worried_eyes(d, px * S, 780 * S, 12 * S, 7 * S, 3 * S, brow=False)
# faint pickle silhouettes inside the brine, for depth
d.rounded_rectangle([290 * S, 860 * S, 330 * S, 960 * S], radius=18 * S,
                    fill=(140, 180, 105, 120))
d.rounded_rectangle([360 * S, 880 * S, 400 * S, 980 * S], radius=18 * S,
                    fill=(140, 180, 105, 120))
# brine bubbles
for (bx2, by2, br) in ((290, 850, 10), (350, 900, 8), (400, 830, 12), (320, 950, 7)):
    d.ellipse([(bx2 - br) * S, (by2 - br) * S, (bx2 + br) * S, (by2 + br) * S],
              outline=(240, 250, 220, 180), width=3 * S)
# cheese wedge cowering (eyes sit ON the wedge face, under its slope)
wx0, wy0 = 600 * S, 880 * S
d.polygon([(wx0, wy0 + 120 * S), (wx0 + 220 * S, wy0 + 120 * S),
           (wx0 + 220 * S, wy0 + 20 * S)], fill=(255, 205, 60),
          outline=(200, 140, 0), width=3 * S)
for (hx, hy, hr) in ((680, 950, 12), (740, 925, 9), (780, 970, 13)):
    d.ellipse([(hx - hr) * S, (hy - hr) * S, (hx + hr) * S, (hy + hr) * S],
              fill=(230, 170, 30))
worried_eyes(d, 730 * S, 958 * S, 22 * S, 10 * S, 5 * S, brow=False)
# a scared little carrot lying flat behind the cheese
d.rounded_rectangle([845 * S, 962 * S, 960 * S, 988 * S], radius=12 * S,
                    fill=(255, 140, 40), outline=(200, 90, 0), width=3 * S)
d.polygon([(845 * S, 962 * S), (818 * S, 940 * S), (820 * S, 972 * S),
           (849 * S, 984 * S)], fill=(255, 140, 40))
for lx in (865, 895, 925):
    d.line([lx * S, 962 * S, lx * S, 988 * S], fill=(200, 90, 0), width=3 * S)
d.ellipse([948 * S, 966 * S, 962 * S, 980 * S], fill=(255, 255, 255),
          outline=(30, 30, 30), width=2 * S)
d.ellipse([953 * S, 970 * S, 961 * S, 978 * S], fill=(20, 20, 20))

# --- rising fizz bubbles across the frame -----------------------------------
for (bx3, by3, br) in ((660, 420, 8), (700, 360, 6), (380, 380, 7),
                       (640, 760, 9), (880, 480, 7), (180, 700, 8)):
    d.ellipse([(bx3 - br) * S, (by3 - br) * S, (bx3 + br) * S, (by3 + br) * S],
              outline=(255, 255, 255, 200), width=3 * S)

# --- vignette: darken the corners -------------------------------------------
vig = Image.new("L", (W, H), 0)
vd = ImageDraw.Draw(vig)
vd.ellipse([-260 * S, -260 * S, W + 260 * S, H + 260 * S], fill=255)
vig = vig.filter(ImageFilter.GaussianBlur(180))
dark = Image.new("RGBA", (W, H), (0, 0, 0, 255))
img = Image.composite(img.convert("RGBA"), dark,
                      vig.point(lambda p: 255 - int((255 - p) * 0.55)))
img = img.convert("RGB")

# --- downscale to the gate size and save -------------------------------------
small = img.resize((1024, 1024), Image.LANCZOS)
out = os.path.join(HERE, "entry.png")
small.save(out, "PNG", optimize=True)
print("wrote", out, small.size, os.path.getsize(out), "bytes")
