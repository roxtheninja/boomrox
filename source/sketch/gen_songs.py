#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""app/songs.h's twelve songs, from chords and a few ways to play them. usage: gen_songs.py app/songs.h (it writes the table in its place)"""
import re, sys, pathlib
MIN, PHR, DOR, HAR, PHD, MAJ, MIX = range(7)
P = ["CLOUD", "CLOUD+STRUM", "CLOUD+EP", "FULL CLOUD", "WAVY PAD", "WAVY+VIBES", "WARM TAPE", "TAPE+PIANO", "TAPE+STRUM", "CHOIR", "CHOIR+EP", "SUNSET", "HAZE", "LOW CLOUD", "BREATH", "WURLITZER", "DUSTY EP", "FELT PIANO", "VIBES", "STRUM"]
L = ["OLLIE", "KICKFLIP", "MANUAL", "BOARDSLIDE", "NOLLIE", "GRIND", "HEELFLIP", "FAKIE"]
D = "0123456789abcde"
def line(n, ev, neg=False):                              # ev: (at, length, degree, mark)
    o = ["."]*n; mark = {}
    for at, ln, d, m in sorted(ev):
        assert 0 <= at < n, (at, n)
        for i in range(at, min(n, at+ln)): o[i] = "-"
        o[at] = D[d] if d >= 0 else "wxyz"[-d]; mark[at] = m
    # a note cuts the one before it, never the other way
    s = "".join(c + (mark.get(i, "") if c != "." and c != "-" else "") for i, c in enumerate(o))
    return s
# ways to play a chord of eight sixteenths, and one of sixteen: (at, length, what): c the chord, else so many degrees over its root
KEY = {
 "hold":  [(0, 8, "c")], "lift": [(0, 6, "c"), (6, 2, 9)], "swap": [(0, 5, "c"), (5, 3, "c")], "push": [(0, 5, "c"), (6, 2, "c")], "late": [(0, 3, "c"), (3, 4, "c")], "stab": [(0, 2, "c"), (5, 2, "c")],
 "sing":  [(0, 4, "c"), (4, 1, 9), (6, 2, 11)], "ans": [(0, 4, "c"), (5, 1, 11), (6, 1, 9), (7, 1, 8)], "arp": [(0, 2, 0), (2, 1, 4), (3, 2, 7), (5, 1, 9), (6, 2, 11)], "two": [(0, 3, "c"), (4, 1, 7), (5, 2, 9)],
 "HOLD":  [(0, 16, "c")], "PUSH": [(0, 6, "c"), (10, 5, "c")], "SING": [(0, 7, "c"), (8, 1, 11), (10, 1, 9), (11, 2, 8), (14, 2, 7)], "LAID": [(0, 3, "c"), (3, 3, "c"), (10, 2, "c"), (14, 1, 9)], "ARP": [(0, 2, 0), (2, 2, 4), (4, 2, 7), (6, 2, 9), (8, 2, 11), (11, 2, 9), (14, 2, 7)],
}
LOW = {
 "one":  [(0, 6, 0)], "nod": [(0, 4, 0), (7, 1, 0)], "walk": [(0, 3, 0), (4, 2, 2), (6, 2, 4)], "oct": [(0, 3, 0), (3, 1, 0), (6, 1, 7)], "lazy": [(0, 5, 0), (6, 2, 4)],
 "ONE":  [(0, 12, 0)], "NOD": [(0, 5, 0), (7, 2, 0), (10, 3, 0), (15, 1, 4)], "WALK": [(0, 4, 0), (4, 3, 4), (8, 3, 7), (12, 2, 4), (14, 2, 2)], "SOFT": [(0, 7, 0), (7, 2, 0), (10, 4, 0), (15, 1, 4)], "SOFTB": [(0, 6, 0), (7, 2, 4), (10, 3, 7), (14, 2, 4)], "BOB": [(0, 2, 0), (3, 2, 0), (7, 1, 7), (10, 3, 0), (14, 2, 4)],
}
def keys(ch, ways):
    ev = []; at = 0; i = 0; sp = 16 if ways[0].isupper() else 32//len(ch) if len(ch) <= 4 else 64//len(ch)
    for (d, m) in ch:
        w = ways[i % len(ways)]; i += 1
        for a, l, x in KEY[w]:
            if a >= sp: continue
            deg = d if x == "c" else d+x
            while deg > 14: deg -= 7
            ev.append((at+a, l, deg, m if x == "c" else ""))
        at += sp
    return line(at, ev)
def low(ch, ways):
    ev = []; at = 0; i = 0; sp = 16 if ways[0].isupper() else 32//len(ch) if len(ch) <= 4 else 64//len(ch)
    for (d, m) in ch:
        r = d-7 if d > 3 else d
        w = ways[i % len(ways)]; i += 1
        for a, l, x in LOW[w]:
            if a < sp: ev.append((at+a, l, r+x if r+x >= -3 else r+x+7, "!" if a == 0 else ""))
        at += sp
    return line(at, ev)
# chords: a degree and its colour. : ninth, + seventh, * sixth, ^ sus2, " triad
def C(s): return [(int(x[0]), x[1:]) for x in s.split()]
X = ""
J = __import__("json").loads((pathlib.Path(__file__).resolve().parents[1]/"samples/drums/kits.json").read_text())["kits"]; KN = [k["name"] for k in J]
DR = {   # kick, rim, ghost, shaker, hat, tom, shaker back, ride
 "none": [X]*8, "ride": [X, X, X, X, X, X, X, "x...x.x.x...x.x."], "shake": [X, X, X, X, "......x.......x.", X, X, X], "perc": [X, X, "...x......x..x..", X, X, X, X, "X..............................."],
 "tops": [X, X, ".......x.......x", X, "..............x.", X, X, "x...x...x...x..."], "bd": ["X...............X...............", X, X, X, X, X, X, X], "gone": [X, X, X, "x.......x.......", X, X, X, X],
}
def more(k, **a): d = list(k); [d.__setitem__(int(i[1:]), v) for i, v in a.items()]; return d
for k in J: DR[k["name"]] = k["pat"]; DR[k["name"]+"+"] = more(k["pat"], t4="..............x.", t5="............................x.x."); DR[k["name"]+"*"] = more(k["pat"], t7="x...x.x.x...x.x.")
#  name            bpm key sc   loop         keys           bass      cut res env dec   loop keys bass drums  lay: vinyl tape rain street
S = [
 ("GOLDEN HOUR",    82, 10, MAJ, "OLLIE",      "FULL CLOUD",  "UPRIGHT", (40, 15, 40, 60), (56, 100, 60, 60), (45, 30, 0, 0), "3: 2+ 1: 0:", ("HOLD", "HOLD"), "1: 2+ 3: 3:", ("HOLD", "HOLD"), ("SOFT", "SOFTB"), "CLOUD", "CLOUD", "CLOUD"),
 ("BENCH TALK",     78, 0, MIN, "KICKFLIP",   "CLOUD+STRUM", "SUB",     (45, 20, 40, 60), (56, 100, 60, 60), (45, 35, 0, 0), "5+ 4+ 0: 0:", ("HOLD", "HOLD"), "3: 4+ 5+ 0:", ("HOLD", "HOLD"), ("SOFT", "SOFTB"), "FAT", "FAT", "FAT+"),
 ("RAINY STAIRS",   74, 5, DOR, "MANUAL",     "TAPE+PIANO",  "SUB",     (45, 20, 40, 60), (56, 100, 60, 60), (45, 30, 35, 0), "0: 3: 0: 6+", ("HOLD", "HOLD"), "2+ 1+ 0: 0:", ("HOLD", "HOLD"), ("SOFT", "ONE"), "DEEP@FAT", "DEEP", "DEEP+"),
 ("SPRAY CAN", 80, 7, PHR, "BOARDSLIDE", "WAVY+VIBES", "UPRIGHT", (45, 20, 40, 60), (56, 100, 60, 60), (45, 25, 0, 0), "0+ 1+ 0+ 6+", ("HOLD", "HOLD"), "5+ 1+ 0+ 0+", ("HOLD", "HOLD"), ("SOFT", "SOFTB"), "CLAPS", "CLAPS+", "CLAPS*"),
 ("SECOND SIDE", 84, 2, MIX, "NOLLIE", "CLOUD+EP", "UPRIGHT", (42, 20, 45, 60), (56, 100, 60, 60), (50, 35, 0, 0), "0: 6+ 3: 0*", ("PUSH", "HOLD"), "3: 4+ 6+ 0:", ("HOLD", "HOLD"), ("SOFTB", "SOFT"), "BOSSA", "BOSSA+", "BOSSA*"),
 ("CURB WAX", 86, 5, MIN, "GRIND", "TAPE+STRUM", "MOOG", (45, 20, 40, 50), (56, 100, 60, 60), (50, 25, 0, 0), "0: 3: 5+ 4+", ("HOLD", "HOLD"), "5+ 6* 0: 0:", ("HOLD", "HOLD"), ("SOFT", "SOFTB"), "FAT", "FAT+", "FAT*"),
 ("SUNDAY TAPE", 76, 5, MAJ, "HEELFLIP", "FULL CLOUD", "UPRIGHT", (44, 20, 45, 60), (56, 100, 60, 60), (45, 50, 0, 0), "1: 4* 0: 5+", ("HOLD", "SING"), "3+ 4* 5+ 0:", ("HOLD", "HOLD"), ("SOFT", "ONE"), "LAZY", "LAZY+", "LAZY*"),
 ("LAST BUS",       72, 1, HAR, "FAKIE",      "CHOIR",       "SUB",     (45, 40, 50, 40), (56, 100, 60, 60), (45, 40, 40, 0), "0: 5+ 3: 4+", ("hold", "hold"), "5+ 3: 4+ 0:", ("hold", "hold"), ("one", "lazy"), "DEEP@FAT", "DEEP", "DEEP+"),
 ("PORCH LIGHT", 82, 3, MIX, "MANUAL", "CLOUD+STRUM", "UPRIGHT", (45, 20, 45, 60), (56, 100, 60, 60), (50, 30, 0, 0), "0* 4+ 3: 6+", ("HOLD", "HOLD"), "6+ 3: 0: 0:", ("HOLD", "HOLD"), ("SOFTB", "SOFT"), "CLOUD", "CLOUD+", "CLOUD*"),
 ("ARCADE CLOSED", 88, 6, DOR, "KICKFLIP", "CHOIR+EP", "MOOG", (42, 25, 40, 45), (56, 100, 60, 60), (35, 40, 0, 0), "0: 3+ 0: 4+", ("HOLD", "HOLD"), "5+ 3+ 6+ 0:", ("HOLD", "HOLD"), ("SOFT", "SOFTB"), "DRY", "DRY+", "DRY*"),
 ("CORNER STORE", 84, 8, PHD, "OLLIE", "TAPE+PIANO", "UPRIGHT", (45, 20, 45, 60), (56, 100, 60, 60), (55, 25, 0, 20), "0+ 1+ 3: 1+", ("PUSH", "HOLD"), "3: 6+ 1+ 0+", ("HOLD", "HOLD"), ("SOFTB", "SOFTB"), "DUST", "DUST+", "DUST*"),
 ("GOODNIGHT CREW", 70, 11, HAR, "FAKIE", "CLOUD", "SUB", (48, 20, 45, 60), (56, 100, 60, 60), (45, 45, 40, 0), "0: 3: 4+ 0:", ("HOLD", "HOLD"), "5+ 3: 4+ 0:", ("HOLD", "HOLD"), ("ONE", "SOFT"), "DEEP@FAT", "DEEP+", "DEEP*"),
]
LOFI = {"SPRAY CAN": 2, "SECOND SIDE": 2, "CORNER STORE": 2, "CURB WAX": 3, "ARCADE CLOSED": 3}      # the others, 1: CLOUD
SM = {   # the samples: (bar, step, which, semitones). 1 north wind 2 the sun 3 stronger 4 traveler 5 warm cloak 6 scratch 7 chirp 8 rewind 9 wheels 10 pop 11 boom; 12 lighter 13 inhale 14 exhale 15 bong 16 spray 17 siren 18 aah 19 stab 20 needle 21 zap 22 snap
 "GOLDEN HOUR": [(4, 8, 2, 0), (12, 8, 2, -3), (16, 4, 8, 0)], "BENCH TALK": [(4, 8, 12, 0), (5, 8, 14, 0), (12, 6, 3, 0)], "RAINY STAIRS": [(4, 4, 1, 0), (12, 4, 1, -2)],
 "SPRAY CAN": [(4, 4, 16, 0), (8, 12, 6, 0), (12, 4, 16, -2)], "SECOND SIDE": [(1, 0, 20, 0), (8, 8, 18, 0), (16, 8, 8, 0)], "CURB WAX": [(1, 0, 9, 0), (8, 4, 17, -3), (12, 6, 3, -5)],
 "SUNDAY TAPE": [(4, 4, 5, 0), (12, 4, 2, 2)], "LAST BUS": [(4, 6, 4, 0), (12, 4, 5, 0)], "ARCADE CLOSED": [(4, 12, 21, 0), (8, 12, 6, 2), (12, 12, 21, -5)], "CORNER STORE": [(1, 0, 10, 0), (8, 6, 4, -4)],
 "GOODNIGHT CREW": [(4, 4, 15, 0), (6, 0, 14, 0), (12, 4, 5, -4)]}      # PORCH LIGHT: none
def q(s): return '"%s"' % s
def song(s):
    name, bpm, key, sc, lp, pr, bs, bp, vol, lay, c1, w1, c2, w2, bl, main, mid, top = s
    vol = (min(100, round(vol[0]*1.4)), vol[1], min(100, round(vol[2]*{"SUB": .56, "808": .62, "MOOG": .95, "DUSTY": 1.0, "UPRIGHT": 1.5}.get(bs, 1))), min(100, round(vol[3]*1.35)))      # the balance of the sketches: the drums over the pads, the bass under them
    a, b = C(c1), C(c2); main, *as_ = main.split("@"); lps = main == "loop"; kit = KN.index(dict(zip(L, "CLOUD FAT LAZY CLAPS BOSSA DRY DUST DEEP".split()))[lp] if lps else (as_ or [main])[0])
    atm = [keys(a, w1), keys(a, w2), keys(b, (w2[0], w2[1])), keys(a[:2] if name != "SECOND SIDE" else [a[2], a[0]], ("HOLD", "SING"))]
    bas = [low(a, (bl[0], "ONE" if bl[0].isupper() else "one")), low(a, bl), low(b, (bl[1], bl[0])), "."*32]
    dr = [DR["none"] if lps else DR[main], DR[mid], DR[top], DR["gone"] if lps else DR["bd"]]
    if lps: bt = "{{{0}}, {{28, 4, 0, K(KP_R16)}}, {{12, 2, 5, 0}, {14, 2, 5, 0}, {28, 4, 0, K(KP_R8)}}, {{0, 2, 1, 0}, {16, 2, 1, K(KP_DUB)}}}"; only = 8
    else: bt = "{{{0}}, {{0}}, {{0}}, {{0}}}"; only = 15
    sw = 0
    return "    {%s, %d, %d, %d, %d, %d, BS_%s, {%s}, {%s}, %d, %d, 0, {%s}, 50,      /* %s, %s */\n     {%s},\n     {%s},\n     %s, %d, %d, %d, {%s},\n     {%s}}" % (
        q(name), bpm, key, sc, L.index(lp), P.index(pr), bs, ", ".join(map(str, bp)), ", ".join(map(str, vol)), 50, 25, ", ".join(map(str, lay)), lp, pr,
        ", ".join(map(q, bas)), ",\n      ".join(map(q, atm)), bt, only, kit, LOFI.get(name, 1), ", ".join("{%d, %d, %d, %d}" % x for x in SM.get(name, [])) or "{0}", ",\n      ".join("{%s}" % ", ".join(map(q, d)) for d in dr))
f = pathlib.Path(sys.argv[1]); s = f.read_text(); i = s.index("static const song_t SONG[NSONG] = {"); j = s.index("\n};", i)
f.write_text(s[:i] + "static const song_t SONG[NSONG] = {      /* written by sketch/gen_songs.py */\n" + ",\n".join(map(song, S)) + "," + s[j:])
