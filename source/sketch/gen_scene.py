#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0
"""app/sprites.h: BOOMROX's street, drawn here and nowhere else: the bench, the four, the boombox, the bomb, the boards, the drums.
A sprite is up to 15 colours and runs: a byte is the colour (0: see through) and how many, less one. usage: gen_scene.py OUT.h [SHEET.png] (needs Pillow)"""
import sys, random
from PIL import Image, ImageDraw
h = lambda s: tuple(int(s[i:i+2], 16) for i in (0, 2, 4))
mix = lambda a, b, t: tuple(int(x+(y-x)*t) for x, y in zip(a, b))
FAR, NEAR, GR, WOOD, INK, AC, PINK, TEAL, PAN, LINE = map(h, "6a2f5e 3a1a48 1d0f2b 8a4a3a fff1d6 ff8a3d ff4f79 38c6b4 2a1538 7a3d66".split())
YEL = h("ffc56b"); O = GR; KEY = (1, 2, 3)
SKIN = [h("8a5a3c"), h("e8b48c"), h("5b3a2a"), h("c98a5e")]
out, sheet = [], []
def new(w, hh): im = Image.new("RGB", (w, hh), KEY); return im, ImageDraw.Draw(im)
def put(name, im):
    w, hh = im.size; px = im.load(); pal = []; D = []
    for y in range(hh):
        x = 0
        while x < w:
            c = px[x, y]; n = 1
            while x+n < w and n < 16 and px[x+n, y] == c: n += 1
            if c == KEY: i = 0
            else:
                if c not in pal: pal.append(c)
                i = pal.index(c)+1
            D.append(i << 4 | n-1); x += n
    assert len(pal) <= 15, (name, len(pal))
    out.append("static const uint8_t %s_D[%d] = {%s};" % (name, len(D), ",".join(map(str, D))))
    out.append("static const uint16_t %s_P[%d] = {%s};" % (name, len(pal), ",".join("RAW(%d, %d, %d)" % c for c in pal)))
    out.append("static const sprite_t %s = {%s_D, %s_P, %d, %d, %d};" % (name, name, name, w, hh, len(pal))); sheet.append(im)
    return len(D)
# ---- the street, 240 x 83, the sky left open; the ground begins at 64
G, H = 64, 83
im, d = new(240, H); rnd = random.Random(4)
x = -4
while x < 240:
    w = rnd.randint(14, 26); t = rnd.randint(30, 46) if x > 92 else rnd.randint(45, 54); d.rectangle((x, t, x+w, G), fill=FAR); x += w+rnd.randint(0, 3)
x = 88
while x < 244:
    w = rnd.randint(18, 30); t = rnd.randint(36, 52); d.rectangle((x, t, x+w, G), fill=NEAR)
    for wy in range(t+4, G-4, 6):
        for wx in range(x+3, x+w-3, 5):
            if rnd.random() < .36: d.rectangle((wx, wy, wx+1, wy+2), fill=AC if rnd.random() < .6 else PINK)
    x += w+rnd.randint(-2, 5)
d.rectangle((0, G, 240, H), fill=GR); d.line((0, G, 240, G), fill=mix(GR, AC, .45))
for i in range(0, 240, 24): d.line((i+8, H, i+14-(i-120)//10, G+1), fill=mix(GR, LINE, .45))
d.rectangle((226, 8, 227, 70), fill=GR); d.rectangle((212, 6, 227, 8), fill=GR); d.rectangle((210, 8, 218, 10), fill=INK)      # a lamp
d.rectangle((62, 43, 188, 46), fill=WOOD); d.rectangle((62, 49, 188, 52), fill=WOOD)                                       # the bench
for y in (43, 49): d.line((62, y, 188, y), fill=mix(WOOD, INK, .35))
put("SP_BACK", im)
im, d = new(132, 24)                      # its seat, in front of who sits on the back
d.rectangle((0, 0, 131, 3), fill=WOOD); d.line((0, 0, 131, 0), fill=mix(WOOD, INK, .4)); d.rectangle((0, 3, 131, 4), fill=O)
for q in (8, 121): d.rectangle((q, 5, q+2, 22), fill=NEAR, outline=O)
put("SP_SEAT", im)
im, d = new(37, 37)                       # the sun is a record
d.ellipse((0, 0, 36, 36), fill=mix(YEL, INK, .5))
for q in (14, 11, 8): d.ellipse((18-q, 18-q, 18+q, 18+q), outline=mix(YEL, AC, .5))
d.ellipse((14, 14, 22, 22), fill=AC); put("SP_SUN", im)
# ---- the four: a body, and a head that nods. Seat 28 rows down the body's picture
def body(name, hood, trouser, skin, legs):
    im, d = new(23, 24+legs+5); x, seat = 11, 23
    d.rounded_rectangle((x-9, seat-22, x+9, seat+1), 5, fill=hood, outline=O)
    for s in (-1, 1): d.line((x+6*s, seat-14, x+7*s, seat-3), fill=mix(hood, O, .45)); d.line((x+2*s, seat-19, x+2*s, seat-14), fill=INK)
    for s in (-1, 1):
        a = x+s*5; d.rounded_rectangle((a-4, seat-3, a+4, seat+legs), 2, fill=trouser, outline=O)
        d.rounded_rectangle((a-5+s, seat+legs-1, a+4+s, seat+legs+4), 2, fill=INK, outline=O); d.line((a-3+s, seat+legs+3, a+3+s, seat+legs+3), fill=AC)
        d.ellipse((a-3, seat-5, a+2, seat), fill=skin, outline=O)
    put(name, im)
def head(name, hat, c, skin, shut):
    im, d = new(23, 21); x, y = 11, 11
    if hat == "hood": d.rounded_rectangle((x-8, y-10, x+8, y+8), 7, fill=c, outline=O); d.rounded_rectangle((x-5, y-5, x+5, y+6), 4, fill=skin)
    else: d.rounded_rectangle((x-6, y-7, x+6, y+7), 5, fill=skin, outline=O)
    for s in (-1, 1):
        a = x-3 if s < 0 else x+2
        d.rectangle((a, y+(1 if shut else 0), a+1, y+1), fill=O)
    if hat != "hood": d.line((x-1, y+4, x+2, y+4), fill=O)
    if hat == "beanie": d.pieslice((x-7, y-11, x+7, y+5), 180, 360, fill=c, outline=O); d.rectangle((x-7, y-4, x+7, y-2), fill=mix(c, INK, .35), outline=O)
    if hat == "cap": d.pieslice((x-7, y-11, x+7, y+5), 180, 360, fill=c, outline=O); d.rectangle((x-1, y-4, x+11, y-3), fill=c, outline=O)
    if hat == "phones":
        d.pieslice((x-7, y-10, x+7, y+6), 180, 360, fill=c); d.arc((x-8, y-11, x+8, y+7), 180, 360, fill=INK, width=2)
        for q in (x-9, x+6): d.rectangle((q, y-2, q+3, y+4), fill=AC, outline=O)
    put(name, im)
PPL = [("beanie", AC, mix(NEAR, INK, .12), TEAL, 20), ("phones", mix(INK, TEAL, .15), mix(WOOD, O, .35), h("3a2418"), 20), ("hood", PINK, mix(NEAR, INK, .22), PINK, 14), ("cap", TEAL, mix(NEAR, INK, .2), YEL, 20)]
for i, (hat, hood, tr, hc, legs) in enumerate(PPL):
    body("SP_B%d" % i, hood, tr, SKIN[i], legs)
    for s in (0, 1): head("SP_H%d%s" % (i, "ab"[s]), hat, hc, SKIN[i], s)
# ---- things
im, d = new(33, 27)                       # the boombox: its speakers are drawn over it
d.arc((7, 0, 25, 13), 180, 360, fill=INK); d.rectangle((0, 7, 32, 26), fill=PAN, outline=INK); d.rectangle((13, 10, 19, 14), fill=PINK); d.line((3, 9, 11, 9), fill=TEAL); d.line((21, 9, 29, 9), fill=TEAL); d.line((14, 24, 18, 24), fill=YEL)
put("SP_BOX", im)
BK = h("16131c")
def bomb(name, r, face):
    im, d = new(2*r+8, 2*r+8); bx, by = r+1, r+6
    d.ellipse((bx-r, by-r, bx+r, by+r), fill=BK, outline=INK); d.rectangle((bx+r//3, by-r-3, bx+r//3+5, by-r+2), fill=BK, outline=INK); d.rectangle((bx+r//3+1, by-r+1, bx+r//3+4, by-r+3), fill=BK)
    d.ellipse((bx-r*2//3, by-r*2//3, bx-r*2//3+r//3, by-r*2//3+r//3), fill=INK)
    q = r//4+1
    if face == 0:
        for s in (-1, 1): d.rectangle((bx+s*q-(s < 0), by, bx+s*q+(s > 0), by+2), fill=INK)
        d.line((bx-q, by+r//2, bx+q+1, by+r//2), fill=INK); d.point((bx-q-1, by+r//2-1), INK); d.point((bx+q+2, by+r//2-1), INK)
    else:
        for s in (-1, 1): d.ellipse((bx+s*q-2, by-2, bx+s*q+2, by+2), outline=INK); d.point((bx+s*q, by), YEL)
        d.ellipse((bx-1, by+r//2-1, bx+2, by+r//2+2), outline=INK)
    put(name, im)
bomb("SP_BOMB", 10, 0); bomb("SP_BOMB2", 10, 1)
im, d = new(33, 9)                        # a board
d.line((2, 3, 30, 3), fill=O, width=4); d.line((3, 3, 29, 3), fill=TEAL, width=2); d.line((0, 0, 3, 3), fill=TEAL, width=2); d.line((29, 3, 32, 0), fill=TEAL, width=2)
for q in (6, 22): d.ellipse((q, 4, q+4, 8), fill=INK, outline=O)
put("SP_DECK", im)
def rider(name, up):                      # somebody on a board, side on; up: in the air
    im, d = new(26, 36); k = 3 if up else 0
    d.rounded_rectangle((8, 3, 17, 12), 4, fill=SKIN[1], outline=O); d.pieslice((7, 1, 18, 13), 180, 360, fill=PINK, outline=O); d.rectangle((14, 6, 21, 7), fill=PINK); d.point((15, 9), O)
    d.rounded_rectangle((7, 12, 17, 23-k), 3, fill=YEL, outline=O)
    d.line((9, 15, 2, 19-2*k), fill=YEL, width=3); d.line((16, 15, 23, 18-3*k), fill=YEL, width=3); d.ellipse((0, 18-2*k, 3, 21-2*k), fill=SKIN[1]); d.ellipse((22, 17-3*k, 25, 20-3*k), fill=SKIN[1])
    d.line((10, 23-k, 6, 26-k//2, 7, 30-k), fill=h("4a5a9a"), width=4); d.line((14, 23-k, 19, 26-k//2, 18, 30-k), fill=h("4a5a9a"), width=4)
    d.rectangle((4, 29-k, 9, 30-k), fill=INK); d.rectangle((16, 29-k, 21, 30-k), fill=INK)
    d.line((2, 32, 23, 32-(2 if up else 0)), fill=TEAL, width=2); d.line((0, 30, 2, 32), fill=TEAL); d.line((23, 31-k, 25, 29-k), fill=TEAL)
    for q in (4, 18): d.rectangle((q, 33-(k//2 if q > 9 else 0), q+2, 35-(k//2 if q > 9 else 0)), fill=INK)
    put(name, im)
rider("SP_RIDE", 0); rider("SP_OLLIE", 1)
# ---- the drums, 26 x 26: kick a bomb, snare, clap, hat shut and open, tom, stick on a bottle, cymbal
M = mix(AC, INK, .35); DM = mix(M, O, .4)
def drum(i, f): im, d = new(26, 26); f(d); put("SP_D%d" % i, im)
def d0(d):
    d.ellipse((3, 6, 21, 24), fill=BK, outline=INK); d.rectangle((14, 3, 19, 8), fill=BK, outline=INK); d.ellipse((6, 9, 10, 13), fill=INK); d.line((17, 3, 20, 1, 23, 2), fill=WOOD); d.rectangle((22, 1, 24, 3), fill=AC)
    d.rectangle((8, 15, 9, 17), fill=INK); d.rectangle((14, 15, 15, 17), fill=INK); d.line((9, 20, 14, 20), fill=INK)
def shell(d, c, y0, y1):
    d.rectangle((3, y0, 22, y1), fill=c, outline=O); d.ellipse((3, y1-4, 22, y1+3), fill=c, outline=O); d.rectangle((4, y0, 21, y1-1), fill=c); d.ellipse((3, y0-4, 22, y0+4), fill=INK, outline=O); d.arc((3, y0-3, 22, y0+5), 0, 180, fill=M); d.arc((3, y1-4, 22, y1+3), 0, 180, fill=M)
def d1(d):
    shell(d, PINK, 12, 19); [d.line((q, 17, q, 20), fill=INK) for q in (7, 12, 17)]; d.line((4, 1, 14, 9), fill=WOOD, width=2); d.line((23, 2, 14, 9), fill=WOOD, width=2)
def d2(d):                                # two hands
    for s, c in ((-1, SKIN[0]), (1, SKIN[1])):
        x = 13+s*5; d.rounded_rectangle((x-4, 9, x+4, 21), 3, fill=c, outline=O); [d.rectangle((x-3+2*q, 5+abs(q-1), x-2+2*q, 10), fill=c) for q in range(3)]; d.rectangle((x-3, 20, x+3, 24), fill=TEAL if s < 0 else PINK, outline=O)
    for a, b in (((13, 0), (13, 3)), ((7, 1), (8, 3)), ((19, 1), (18, 3))): d.line((a, b), fill=YEL)
def hat(gap):
    def f(d):
        d.line((13, 3, 13, 25), fill=INK); d.line((8, 25, 18, 25), fill=INK)
        d.polygon(((2, 11-gap), (13, 7-gap), (24, 11-gap)), fill=YEL, outline=O); d.polygon(((2, 13+gap//2), (13, 16+gap//2), (24, 13+gap//2)), fill=AC, outline=O)
        if gap: d.line((1, 8, 3, 9), fill=INK); d.line((23, 9, 25, 8), fill=INK)
    return f
def d5(d): shell(d, TEAL, 8, 19)
def d6(d):
    d.rounded_rectangle((8, 9, 17, 25), 3, fill=TEAL, outline=O); d.rectangle((11, 3, 14, 10), fill=TEAL, outline=O); d.rectangle((9, 15, 16, 20), fill=INK); d.line((10, 11, 10, 13), fill=INK); d.line((25, 2, 17, 12), fill=WOOD, width=2)
def d7(d):
    d.line((13, 6, 13, 25), fill=INK); d.line((8, 25, 13, 20, 18, 25), fill=INK); d.polygon(((1, 13), (12, 5), (25, 6), (14, 13)), fill=YEL, outline=O); d.line((4, 12, 22, 7), fill=AC); d.ellipse((11, 6, 15, 9), fill=INK)
for i, f in enumerate((d0, d1, d2, hat(0), hat(3), d5, d6, d7)): drum(i, f)
open(sys.argv[1], "w").write("/* made by sketch/gen_scene.py, which draws them. SPDX-License-Identifier: MPL-2.0 */\ntypedef struct { const uint8_t *d; const uint16_t *p; uint8_t w, h, n; } sprite_t;\n"+"\n".join(out)+"\n")
print(sum(len(l.split("{")[1].split(",")) for l in out if "_D[" in l.split("=")[0]), "bytes of runs")
if len(sys.argv) > 2:
    S = Image.new("RGB", (240, 330), (90, 60, 90)); x = y = r = 0
    for q in sheet:
        if x+q.width > 240: x = 0; y += r+2; r = 0
        m = Image.eval(Image.merge("RGB", [c for c in q.split()]), lambda v: v); S.paste(q, (x, y), Image.frombytes("L", q.size, bytes(0 if p == KEY else 255 for p in q.getdata()))); x += q.width+2; r = max(r, q.height)
    S.resize((960, 1320), 0).save(sys.argv[2])
