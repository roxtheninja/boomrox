#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""BOOMROX: sketches of the LIVE screen, 240 x 240, in three palettes. Usage: demo_screens.py FONTDIR OUT.png (needs Pillow, fonttools, brotli)"""
import sys, io, pathlib, random
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont
def fnt(name, s):
    p = next(pathlib.Path(sys.argv[1]).rglob(name)); f = TTFont(p); f.flavor = None; b = io.BytesIO(); f.save(b); b.seek(0); return ImageFont.truetype(b, s)
BAY = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
h = lambda s: tuple(int(s[i:i+2], 16) for i in (0, 2, 4))
mix = lambda a, b, t: tuple(int(x+(y-x)*t) for x, y in zip(a, b))
#          sky from top to horizon                 far     near    ground  bench   ink     accent  second  third   panel   line
PAL = {
 "A SUNSET": (["2b1645", "6b2a63", "c4475f", "f58a4b", "ffc56b"], "6a2f5e", "3a1a48", "1d0f2b", "8a4a3a", "fff1d6", "ff8a3d", "ff4f79", "38c6b4", "2a1538", "7a3d66"),
 "B CASSETTE": (["17343a", "2c6467", "78a596", "e3cf9f", "f4e3bb"], "4d8480", "244c50", "122529", "b5652f", "fff4d8", "e9782f", "f2b632", "5fb8a4", "17302f", "46706a"),
 "C MIDNIGHT": (["080a1e", "141440", "2a2066", "4b2f86", "7b4a9a"], "1f1b52", "110f33", "0a0918", "6b4a5e", "f3ecff", "ffc54a", "b07cff", "ff6f91", "15122f", "4a3d86"),
}
def screen(pal):
    sky, far, near, gr, wood, ink, ac, sec, thr, pan, line = [([h(q) for q in v] if isinstance(v, list) else h(v)) for v in pal]
    im = Image.new("RGB", (240, 240), gr); d = ImageDraw.Draw(im); px = im.load(); rnd = random.Random(4)
    G = 122                                                   # where the ground is
    for y in range(24, G):                                    # the sky, in dots
        for x in range(240):
            t = (y-24)/(G-24)*(len(sky)-1); i = min(len(sky)-2, int(t)); q = int((t-i)*4+BAY[y % 4][x % 4]/16)/4
            px[x, y] = mix(sky[i], sky[i+1], min(1, q))
    sun = mix(sky[-1], ink, .5); cx, cy, r = 58, 84, 21       # the sun is a record
    d.ellipse((cx-r, cy-r, cx+r, cy+r), fill=sun)
    for q in (16, 12, 8): d.ellipse((cx-q, cy-q, cx+q, cy+q), outline=mix(sun, ac, .5))
    d.ellipse((cx-4, cy-4, cx+4, cy+4), fill=ac); px[cx, cy] = gr
    x = -4
    while x < 240:                                            # two rows of blocks
        w = rnd.randint(14, 26); t = rnd.randint(70, 98) if x > 92 else rnd.randint(97, 108); d.rectangle((x, t, x+w, G), fill=far); x += w+rnd.randint(0, 3)
    x = 88
    while x < 244:
        w = rnd.randint(18, 30); t = rnd.randint(84, 106); d.rectangle((x, t, x+w, G), fill=near)
        for wy in range(t+4, G-4, 6):
            for wx in range(x+3, x+w-3, 5):
                if rnd.random() < .36: d.rectangle((wx, wy, wx+1, wy+2), fill=ac if rnd.random() < .6 else sec)
        x += w+rnd.randint(-2, 5)
    d.rectangle((0, G, 240, 146), fill=gr); d.line((0, G, 240, G), fill=mix(gr, ac, .45))
    for i in range(0, 240, 24): d.line((i+8, 146, i+14-(i-120)//10, G+1), fill=mix(gr, line, .45))
    # a lamp
    d.rectangle((222, 48, 223, 128), fill=gr); d.rectangle((206, 46, 223, 48), fill=gr); d.rectangle((204, 48, 212, 50), fill=ink)
    for y in range(51, 124):
        for q in range(208-(y-51)//3-3, 208+(y-51)//3+4):
            if BAY[y % 4][q % 4] < 3: px[q, y] = mix(px[q, y], ink, .45)
    # the bench
    o = gr
    d.rectangle((66, 95, 182, 98), fill=wood); d.rectangle((66, 101, 182, 104), fill=wood); d.line((66, 95, 182, 95), fill=mix(wood, ink, .35)); d.line((66, 101, 182, 101), fill=mix(wood, ink, .35))
    def person(x, seat, hood, trouser, skin, hat, hatc, nod=0, legs=16):   # sitting, seen from the front
        d.rounded_rectangle((x-9, seat-22, x+9, seat+1), 5, fill=hood, outline=o)
        d.line((x-6, seat-14, x-7, seat-3), fill=mix(hood, o, .45)); d.line((x+6, seat-14, x+7, seat-3), fill=mix(hood, o, .45))
        d.line((x-2, seat-19, x-2, seat-14), fill=ink); d.line((x+2, seat-19, x+2, seat-14), fill=ink)
        for s in (-1, 1):
            a = x+s*5; d.rounded_rectangle((a-4, seat-3, a+4, seat+legs), 2, fill=trouser, outline=o)
            d.rounded_rectangle((a-5+s, seat+legs-1, a+4+s, seat+legs+4), 2, fill=ink, outline=o); d.line((a-3+s, seat+legs+3, a+3+s, seat+legs+3), fill=ac)
            d.ellipse((a-3, seat-5, a+2, seat), fill=skin, outline=o)
        y = seat-30+nod; d.rounded_rectangle((x-6, y-7, x+6, y+7), 5, fill=skin, outline=o)
        d.rectangle((x-3, y, x-2, y+1), fill=o); d.rectangle((x+2, y, x+3, y+1), fill=o); d.line((x-1, y+4, x+2, y+4), fill=o)
        if hat == "beanie": d.pieslice((x-7, y-11, x+7, y+5), 180, 360, fill=hatc, outline=o); d.rectangle((x-7, y-4, x+7, y-2), fill=mix(hatc, ink, .35), outline=o)
        if hat == "cap": d.pieslice((x-7, y-11, x+7, y+5), 180, 360, fill=hatc, outline=o); d.rectangle((x-1, y-4, x+11, y-3), fill=hatc, outline=o)
        if hat == "phones": d.pieslice((x-7, y-10, x+7, y+6), 180, 360, fill=hatc); d.arc((x-8, y-11, x+8, y+7), 180, 360, fill=ink, width=2); d.rectangle((x-9, y-2, x-6, y+4), fill=ac, outline=o); d.rectangle((x+6, y-2, x+9, y+4), fill=ac, outline=o)
        if hat == "hood": d.rounded_rectangle((x-8, y-10, x+8, y+8), 7, fill=hood, outline=o); d.rounded_rectangle((x-5, y-5, x+5, y+6), 4, fill=skin); d.rectangle((x-3, y, x-2, y+1), fill=o); d.rectangle((x+2, y, x+3, y+1), fill=o)
    S = [h("8a5a3c"), h("e8b48c"), h("c98a5e"), h("5b3a2a")]
    person(146, 96, sec, mix(near, ink, .22), S[3], "hood", sec, legs=17)     # on the back of the bench
    for y0 in (113,): d.rectangle((62, y0, 186, y0+3), fill=wood); d.line((62, y0, 186, y0), fill=mix(wood, ink, .4))
    for q in (70, 176): d.rectangle((q, 105, q+2, 133), fill=near, outline=o)
    person(86, 114, ac, mix(near, ink, .12), S[0], "beanie", thr, 1)
    person(112, 114, mix(ink, thr, .15), mix(wood, o, .35), S[1], "phones", h("3a2418"))
    person(172, 114, thr, mix(near, ink, .2), S[2], "cap", ac, 1)
    def board(x0, y0, x1, y1, c):
        d.line((x0, y0, x1, y1), fill=o, width=5); d.line((x0, y0, x1, y1), fill=c, width=3)
    board(196, 98, 204, 136, sec); d.ellipse((199, 104, 203, 108), fill=ink); d.ellipse((204, 126, 208, 130), fill=ink)
    d.line((28, 132, 58, 132), fill=o, width=4); d.line((29, 131, 57, 131), fill=thr, width=2); d.line((26, 129, 29, 131), fill=thr, width=2); d.line((57, 131, 60, 129), fill=thr, width=2)
    for q in (34, 51): d.ellipse((q, 133, q+4, 137), fill=ink, outline=o)
    # the boombox: its speakers are the level
    d.rectangle((117+6, 122, 155, 140), fill=pan, outline=ink); d.arc((130, 115, 148, 128), 180, 360, fill=ink)
    for q in (130, 148): d.ellipse((q-5, 127, q+5, 137), fill=ac, outline=ink); d.ellipse((q-2, 130, q+2, 134), fill=o)
    d.rectangle((136, 125, 142, 129), fill=sec); d.line((126, 124, 152, 124), fill=thr)
    # the bomb: the kick lights it
    bx, by, br = 18, 122, 12
    d.ellipse((bx-br, by-br, bx+br, by+br), fill=h("16131c"), outline=ink); d.ellipse((bx-7, by-8, bx-2, by-3), fill=ink); d.rectangle((bx+3, by-16, bx+9, by-10), fill=h("16131c"), outline=ink)
    for i, (a, b) in enumerate(((7, 18), (8, 20), (10, 22), (12, 23), (14, 23), (16, 22))): px[bx+a, by-b] = ink; px[bx+a, by-b+1] = wood
    sx, sy = bx+18, by-22
    for a, b, c in ((0, 0, ink), (0, -3, sec), (3, 0, ac), (0, 3, ac), (-3, 0, sec), (2, -2, ink), (-2, -2, ink), (2, 2, ink), (5, -4, ac), (4, 5, sec), (0, -6, ac)): d.rectangle((sx+a, sy+b, sx+a+1, sy+b+1), fill=c)
    d.rectangle((bx-4, by, bx-2, by+2), fill=ink); d.rectangle((bx+3, by, bx+5, by+2), fill=ink); d.line((bx-3, by+6, bx+4, by+6), fill=ink); px[bx-4, by+5] = ink; px[bx+5, by+5] = ink
    # what the page says
    big, bold, small = fnt("bangers-latin-400-normal.woff2", 21), fnt("fredoka-latin-700-normal.woff2", 12), fnt("fredoka-latin-400-normal.woff2", 11)
    d.rectangle((0, 0, 240, 23), fill=pan); d.text((8, 11), "LIVE", font=big, fill=ink, anchor="lm"); d.text((52, 12), "GOLDEN HOUR", font=bold, fill=ac, anchor="lm")
    for i in range(4): d.rectangle((152+i*8, 9, 157+i*8, 14), fill=ac if i == 0 else line)
    d.polygon(((190, 7), (190, 17), (197, 12)), fill=ac); d.text((201, 12), "84", font=bold, fill=ink, anchor="lm"); d.rectangle((221, 8, 232, 15), outline=ink); d.rectangle((223, 10, 228, 13), fill=ink); d.line((233, 10, 233, 13), fill=ink)
    d.rectangle((0, 146, 240, 240), fill=pan); d.line((0, 146, 240, 146), fill=line)
    for i, (n, c, v) in enumerate((("LOOPS", ac, .7), ("KEYS", thr, .85), ("BASS", sec, .6), ("DRUMS", ink, .75))):
        x = 6+i*58; d.rounded_rectangle((x, 151, x+54, 169), 4, fill=mix(pan, line, .5)); d.text((x+27, 158), n, font=bold, fill=ink, anchor="mm"); d.rectangle((x+5, 165, x+5+int(44*v), 166), fill=c)
    for i, n in enumerate(("ROLL", "SWEEP", "FULL", "BOOM")):
        x = 6+i*58; on = i == 3; d.rounded_rectangle((x, 174, x+54, 190), 4, fill=ac if on else None, outline=ac if on else line); d.text((x+27, 182), n, font=bold, fill=gr if on else ink, anchor="mm")
    for i, (n, v) in enumerate((("FILTER", 50), ("VINYL", 35), ("TAPE", 40), ("SWING", 58))):
        x = 8+i*58; d.text((x, 201), n, font=small, fill=mix(ink, line, .35), anchor="lm"); d.text((x, 215), str(v), font=bold, fill=ink, anchor="lm"); d.rectangle((x, 226, x+46, 227), fill=line); d.rectangle((x, 226, x+int(46*v/100), 227), fill=(ac, thr, sec, ac)[i])
    return im
Z = 3; out = Image.new("RGB", (3*240*Z+4*24, 240*Z+84), (18, 18, 22)); D = ImageDraw.Draw(out)
for i, (n, p) in enumerate(PAL.items()):
    s = screen(p); x = 24+i*(240*Z+24); out.paste(s.resize((240*Z, 240*Z), 0), (x, 60)); D.text((x, 30), n, font=fnt("fredoka-latin-700-normal.woff2", 32), fill=(255, 255, 255), anchor="lm")
out.save(sys.argv[2])
