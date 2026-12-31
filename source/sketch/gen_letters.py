"""app/letters.h: 2 bits a pixel. The titles and the values in Fredoka Bold, the small text in its SemiBold, both a little narrower (narrow.py), the name in Bangers (all OFL 1.1), and the bomb that is the sign.
usage: gen_letters.py SEMIBOLD.ttf BOLD.ttf NAME.ttf OUT.h [app/loader/ldr_screen.c] (needs Pillow, fonttools, brotli)"""
import io, sys, warnings
warnings.simplefilter("ignore")
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont
def load(p):
    f = TTFont(p); f.flavor = None; b = io.BytesIO(); f.save(b); return b.getvalue()
def pack(im, k=1.0):                       # k < 1: thin strokes a little stronger
    px = [min(3, int((v / 255) ** k * 3 + .5)) for v in im.getdata()]
    px += [0] * (-len(px) % 4)
    return [px[i] | px[i + 1] << 2 | px[i + 2] << 4 | px[i + 3] << 6 for i in range(0, len(px), 4)]
def font(data, cap):                      # the size whose capitals are this tall
    for q in range(6, 140):
        t = ImageFont.truetype(io.BytesIO(data), q); b = t.getbbox("H")
        if b[3] - b[1] >= cap: return t, b[1], b[3]
def face(o, tag, data, cap, up, chars, gap):
    ft, top, bot = font(data, cap); H = bot - top + up + 3; G = []; D = []
    for c in chars:
        x0, _, x1, _ = ft.getbbox(c); l = min(0, x0); w = 0 if c == " " else max(1, x1 - l)
        if w:
            im = Image.new("L", (w, H), 0); ImageDraw.Draw(im).text((-l, up - top), c, font=ft, fill=255); p = pack(im, .75 if tag == "XF" else 1.0)
        else: p = []
        G.append((len(D), w, max(4 if c == " " else 1, round(ft.getlength(c))) + gap, l)); D += p
    o += [f"#define {tag}_H {H}", f"#define {tag}_UP {up}", 'static const char %s_CH[] = "%s";' % (tag, chars.replace('"', '\\"')),
          "static const glyph2_t %s_G[%d] = {%s};" % (tag, len(G), ",".join("{%d,%d,%d,%d}" % g for g in G)), "static const uint8_t %s_D[%d] = {%s};" % (tag, len(D), ",".join(map(str, D)))]
    print(tag, "H", H, len(D), "B")
small, bold, brush = [load(p) for p in sys.argv[1:4]]
o = ["/* made by sketch/gen_letters.py: Fredoka, a little narrower (Copyright 2016 The Fredoka Project Authors, https://github.com/hafontia/Fredoka-One), and Bangers (Copyright 2010 The Bangers Project Authors), SIL Open Font",
     " * License 1.1 (samples/CREDITS.md), as dots: 2 bits a pixel, a glyph after another, row by row. */",
     "typedef struct { uint16_t at; uint8_t w, adv; int8_t l; } glyph2_t;"]
UP = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
face(o, "RF", bold, 9, 0, " !#%&'()+,-./0123456789:<=>?" + UP + "abdijmsu", 0)
face(o, "XF", small, 8, 0, " !#%&'()+,-./0123456789:<=>?" + UP + UP.lower(), 0)
def name(q):
    t = ImageFont.truetype(io.BytesIO(brush), q * 4); x = 40 * 4; im = Image.new("L", (480 * 4, 90 * 4), 0)
    for c in "BOOMROX": ImageDraw.Draw(im).text((x, -t.getbbox("H")[1] + 4 * 4), c, font=t, fill=255); x += t.getlength(c) + 2 * 4
    im = im.crop(im.getbbox()); return im.resize((im.width // 4, im.height // 4), Image.BOX)
q = 20
while name(q + 1).width <= 184: q += 1
im = name(q); NAME = pack(im)
o += [f"#define RL_W {im.width}\n#define RL_H {im.height}", "static const uint8_t RL_D[%d] = {%s};" % (len(NAME), ",".join(map(str, NAME)))]
print("name", im.size, len(NAME), "B")
def sign(n):                              # the bomb: round, a neck, a fuse and its spark; its eyes and its smile if there is room
    S = 16; im = Image.new("L", (n * S, n * S), 0); d = ImageDraw.Draw(im); u = n * S / 39
    E = lambda x, y, r, c=255: d.ellipse(((x - r) * u, (y - r) * u, (x + r) * u, (y + r) * u), fill=c)
    P = lambda *a: [(x * u, y * u) for x, y in a]
    E(16, 24, 14); d.polygon(P((20, 9), (28, 14), (25, 20), (16, 14)), fill=255)
    d.line(P((24, 11), (26, 6.5), (30, 5.5), (33, 7)), fill=255, width=int(max(2 * u, 1.1 * S)), joint="curve")
    for i in range(8 if n > 20 else 4):
        import math; a = math.pi * 2 * i / (8 if n > 20 else 4); d.line(P((34, 8), (34 + 4.6 * math.cos(a), 8 + 4.6 * math.sin(a))), fill=255, width=int(max(1.2 * u, S)))
    if n > 20:
        E(11, 22, 2.3, 0); E(20, 22, 2.3, 0); d.arc([v * u for v in (9, 20, 22, 32)], 25, 155, fill=0, width=int(2 * u)); E(7.5, 17.5, 1.6, 0)
    else: E(10.5, 19, 3, 0)
    return im.resize((n, n), Image.BOX)
for tag, n in (("RS", 13), ("RB", 39)):
    im = sign(n); D = pack(im); o += ["#define %s_W %d" % (tag, im.width), "static const uint8_t %s_D[%d] = {%s};" % (tag, len(D), ",".join(map(str, D)))]
if len(sys.argv) > 5:                     # the install screen's: the name and the flask again
    import re
    t = open(sys.argv[5]).read(); im = name(q)
    for tag, D in (("SCR_LOGO", NAME), ("SCR_SIGN", pack(sign(39)))):
        a = t.index("static const uint8_t %s[] = {" % tag); b = t.index("};", a)
        t = t[:a] + "static const uint8_t %s[] = {\n" % tag + ",\n".join("    " + ",".join(map(str, D[i:i + 32])) for i in range(0, len(D), 32)) + " " + t[b:]
    t = re.sub(r"SCR_LOGO_W \d+u", f"SCR_LOGO_W {im.width}u", t); t = re.sub(r"SCR_LOGO_H \d+u", f"SCR_LOGO_H {im.height}u", t); open(sys.argv[5], "w").write(t)
open(sys.argv[4], "w").write("\n".join(o) + "\n")
