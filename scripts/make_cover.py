"""Draw the textless cover: one laptop GPU, two driver cables, two identical pages. Usage: make_cover.py <out-dir>"""
import hashlib, io, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
W, H, S = 1376, 578, 3
PAPER, INK, STEEL, BLUE, ORANGE, GLOW, WHITE = "#f4efe4", "#22304f", "#8d97a8", "#2f6fd0", "#e0703a", "#8fe3f0", "#fffdf8"
im = Image.new("RGB", (W * S, H * S), PAPER)
s = lambda *p: [v * S for v in p]
def shadow(box, r=20, a=70):
    global im, d
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle(s(*box), r * S, fill=a)
    im.paste(Image.new("RGB", im.size, "#6b5f4a"), mask=m.filter(ImageFilter.GaussianBlur(12 * S))); d = ImageDraw.Draw(im)
def rr(box, r, c, **k): d.rounded_rectangle(s(*box), r * S, fill=c, **k)
def bez(p, c, w):
    for i in range(501):
        t = i / 500; u = 1 - t
        x, y = (u**3*p[0][k] + 3*u*u*t*p[1][k] + 3*u*t*t*p[2][k] + t**3*p[3][k] for k in (0, 1))
        d.ellipse(s(x - w/2, y - w/2, x + w/2, y + w/2), fill=c)
d = ImageDraw.Draw(im)
shadow((400, 470, 976, 500)); shadow((455, 110, 921, 440), a=40)
# cables from the left into the laptop, one per driver
bez(((0, 170), (190, 170), (230, 285), (420, 285)), BLUE, 20)
bez(((0, 455), (190, 455), (230, 350), (420, 350)), ORANGE, 20)
# laptop
rr((448, 92, 928, 432), 20, INK); rr((464, 108, 912, 416), 10, "#30436e")
d.polygon(s(424, 432, 952, 432, 1002, 488, 374, 488), fill="#c9cfd9"); rr((374, 484, 1002, 500), 8, STEEL)
for r in range(3):
    y, i = 440 + r * 11, r * 9
    for k in range(14):
        x0, x1 = 468 - i, 908 + i; w = (x1 - x0) / 14
        rr((x0 + k*w + 2, y, x0 + (k+1)*w - 2, y + 8), 2, INK)
rr((636, 475, 740, 484), 3, "#aab2bf")
for y, c in ((285, BLUE), (350, ORANGE)):
    rr((392, y - 21, 436, y + 21), 7, c); rr((436, y - 12, 458, y + 12), 3, STEEL)
    for k in range(3): d.line(s(402 + k*10, y - 11, 402 + k*10, y + 11), fill=PAPER, width=3 * S)
# traces, chip
for y, c in ((285, BLUE), (350, ORANGE)): d.line(s(464, y, 600, y), fill=c, width=8 * S)
for y in (185, 330): d.line(s(776, y, 912, y), fill=GLOW, width=8 * S)
for k in range(7):
    x = 608 + k * 26
    for a, b in ((142, 172), (352, 382)): rr((x - 5, a, x + 5, b), 3, STEEL)
rr((590, 164, 786, 360), 14, "#1a2542"); rr((622, 196, 754, 328), 10, STEEL)
m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle(s(640, 214, 736, 310), 8*S, fill=230)
im.paste(Image.new("RGB", im.size, GLOW), mask=m.filter(ImageFilter.GaussianBlur(14*S))); d = ImageDraw.Draw(im)
rr((646, 220, 730, 304), 8, GLOW); rr((660, 234, 716, 290), 5, WHITE)
# two pages with the same lines
for x, y, c in ((1030, 70, BLUE), (1030, 310, ORANGE)):
    shadow((x + 4, y + 10, x + 254, y + 206), 12, 60); rr((x, y, x + 250, y + 198), 12, WHITE)
    rr((x, y, x + 250, y + 26), 12, c); d.rectangle(s(x, y + 14, x + 250, y + 26), fill=c)
    for k, w in enumerate((200, 172, 208, 120, 190, 84)): rr((x + 22, y + 46 + k*24, x + 22 + w, y + 56 + k*24), 5, INK if k in (0, 3) else STEEL)
b = io.BytesIO(); im.resize((W, H), Image.LANCZOS).save(b, "JPEG", quality=92)
p = Path(sys.argv[1]) / f"devto-cover.{hashlib.sha256(b.getvalue()).hexdigest()[:8]}.jpg"; p.write_bytes(b.getvalue()); print(p)
