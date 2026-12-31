#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""app/songs.h's twelve songs, from chords and a few ways to play them. usage: gen_songs.py app/songs.h (it writes the table in its place)"""
import re, sys, pathlib
MIN, PHR, DOR, HAR, PHD, MAJ, MIX = range(7)
P = ["SOFT PAD", "WAVY PAD", "WARM TAPE", "SUNSET", "HAZE", "STRINGS", "CHOIR", "GLASS PAD", "DUSTY PAD", "WOBBLE PAD", "PULSING", "LOW CLOUD", "BREATH", "KEYS + PAD", "BELL + PAD", "RHODES", "DUSTY EP", "FELT PIANO", "VIBES", "NYLON"]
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
 "ONE":  [(0, 12, 0)], "NOD": [(0, 5, 0), (7, 2, 0), (10, 3, 0), (15, 1, 4)], "WALK": [(0, 4, 0), (4, 3, 4), (8, 3, 7), (12, 2, 4), (14, 2, 2)], "BOB": [(0, 2, 0), (3, 2, 0), (7, 1, 7), (10, 3, 0), (14, 2, 4)],
}
def keys(ch, ways):
    ev = []; at = 0; i = 0; sp = 32//len(ch) if len(ch) <= 4 else 64//len(ch)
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
    ev = []; at = 0; i = 0; sp = 32//len(ch) if len(ch) <= 4 else 64//len(ch)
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
DR = {   # kick, snare, clap (or rim), closed, open, tom, percussion, cymbal (or ride)
 "none": [X]*8, "ride": [X, X, X, X, X, X, X, "x...x.x.x...x.x."], "shake": [X, X, X, X, X, X, "x.x.x.x.x.x.x.x.", X], "perc": [X, X, X, X, X, X, "...x......x..x..", "X..............................."],
 "tops": [X, X, "............x...", "x.x.x.x.x.x.x.x.", "..............x.", X, X, "X..............................."],
 "nod": ["X......xx.X.....X..x...x..X.....", "....X.......X...", X, "x.x.x.x.x.x.x.x.", X, X, X, X],
 "nod+": ["X......xx.X.....X..x...x..X....x", "....X..x.x..X...", X, "x.xxx.x.x.xxx.x.", "..............................x.", X, "...x......x.....", "X..............................."],
 "rim": ["X.....x...X.....X.....x..xX.....", X, "....X.......X...", "x...x...x...x...", X, X, "x.x.x.x.x.x.x.x.", X],
 "rim+": ["X.....x...X.....X.....x..xX.....", "............................x..x", "....X.......X...", "x.x.x.x.x.x.x.x.", X, "..............................x.", "x.x.x.x.x.x.x.x.", "x...x...x...x..."],
 "jazz": ["X.........x.....X......x..x.....", "....X..x....X..x", X, X, X, X, X, "X...x.x.X...x.x."],
 "jazz+": ["X.........x.....X......x..x.....", "....X..x.x..X..x", X, "....x.......x...", X, X, "..............x..x............x.", "X..xx.x.X..xx.x."],
 "half": ["X.........x.....X......x........", "........X.......", X, "x...x...x...x.x.", X, X, X, X], "half+": ["X.........x.....X..x...x........", "........X.....x.", X, "x.x.x.x.x.x.xxx.", "......x.........", X, ".....x..........", "X..............................."],
 "gone": [X, X, X, "x.......x.......", X, X, X, X], "bd": ["X...............X...............", X, X, X, X, X, X, X],
}
#  name            bpm key sc   loop         keys           bass      cut res env dec   loop keys bass drums  lay: vinyl tape rain street
S = [
 ("GOLDEN HOUR",    88, 0, MIN, "OLLIE",      "SUNSET",      "UPRIGHT", (45, 20, 45, 55), (56, 98, 66, 56), (50, 35, 0, 25), "0: 3: 6+ 2+", ("hold", "lift"), "0: 3: 5+ 4+", ("hold", "sing"), ("nod", "lazy"), "loop", "shake", "tops"),
 ("BENCH TALK",     94, 7, DOR, "KICKFLIP",   "WAVY PAD",       "MOOG",    (48, 25, 45, 40), (54, 98, 60, 54), (45, 25, 0, 30), "0: 3: 0: 6+", ("hold", "hold"), "1+ 4+ 0: 0:", ("swap", "lift"), ("oct", "nod"), "loop", "perc", "tops"),
 ("RAINY STAIRS",   78, 9, MIN, "MANUAL",     "SOFT PAD",  "SUB",     (45, 40, 50, 40), (54, 100, 52, 54), (40, 30, 55, 0), "0: 5+ 2+ 6*", ("hold", "lift"), "3: 4+ 0: 5+", ("hold", "sing"), ("lazy", "one"), "loop", "shake", "ride"),
 ("SPRAY CAN",      90, 4, MIN, "BOARDSLIDE", "STRINGS",     "808",     (50, 50, 50, 45), (56, 96, 54, 54), (45, 0, 0, 40), "0: 0: 5+ 4+", ("hold", "swap"), "0: 6+ 5+ 4+", ("swap", "hold"), ("nod", "oct"), "loop", "perc", "tops"),
 ("SECOND SIDE",    84, 2, DOR, "NOLLIE",     "WARM TAPE",    "UPRIGHT", (42, 45, 45, 55), (56, 100, 66, 52), (60, 35, 0, 0), "1+ 4+ 0: 0:", ("hold", "lift"), "3+ 6+ 2+ 5+", ("swap", "hold"), ("walk", "walk"), "loop", "none", "perc"),
 ("CURB WAX",       96, 5, MIN, "GRIND",      "DUSTY PAD", "DUSTY",   (46, 30, 45, 40), (50, 100, 52, 52), (50, 25, 0, 30), "0+ 0+ 3+ 4+", ("swap", "hold"), "5+ 4+ 3+ 0+", ("hold", "lift"), ("oct", "nod"), "loop", "perc", "tops"),
 ("SUNDAY TAPE",    86, 10, MAJ, "HEELFLIP",  "KEYS + PAD",    "UPRIGHT", (44, 20, 45, 55), (54, 98, 66, 52), (40, 60, 0, 20), "3+ 2+ 1: 0:", ("push", "hold"), "1: 4+ 2+ 5+", ("hold", "sing"), ("walk", "lazy"), "loop", "shake", "ride"),
 ("LAST BUS",       72, 1, MIN, "FAKIE",      "HAZE",    "SUB",     (45, 40, 50, 40), (56, 94, 52, 54), (45, 40, 40, 35), "0: 5+ 3: 4+", ("hold", "hold"), "2+ 6+ 5+ 4+", ("hold", "hold"), ("one", "lazy"), "loop", "none", "ride"),
 ("PORCH LIGHT",    82, 3, MAJ, "MANUAL",     "GLASS PAD",       "UPRIGHT", (45, 20, 45, 55), (54, 100, 66, 62), (50, 30, 0, 30), "0: 5+ 1: 4+", ("hold", "lift"), "3+ 4+ 2+ 5+", ("hold", "sing"), ("lazy", "nod"), "rim", "rim", "rim+"),
 ("ARCADE CLOSED",  92, 6, DOR, "KICKFLIP",   "PULSING",   "SQUARE",  (38, 25, 40, 35), (54, 98, 62, 62), (35, 45, 0, 20), "0: 3+ 0: 4+", ("hold", "hold"), "2+ 3+ 6+ 0:", ("hold", "swap"), ("oct", "oct"), "nod", "nod", "nod+"),
 ("CORNER STORE",   87, 8, DOR, "OLLIE",      "RHODES",       "UPRIGHT", (45, 45, 45, 55), (54, 98, 68, 60), (55, 25, 0, 35), "1+ 4+ 0: 5+", ("push", "ans"), "3+ 6+ 1+ 4+", ("sing", "two"), ("walk", "walk"), "jazz", "jazz", "jazz+"),
 ("GOODNIGHT CREW", 70, 11, MIN, "FAKIE",     "LOW CLOUD",        "ORGAN",   (40, 40, 45, 40), (54, 94, 64, 60), (45, 50, 50, 0), "0: 2+ 5+ 6*", ("hold", "hold"), "3: 0: 5+ 4+", ("hold", "lift"), ("one", "lazy"), "half", "half", "half+"),
]
def q(s): return '"%s"' % s
def song(s):
    name, bpm, key, sc, lp, pr, bs, bp, vol, lay, c1, w1, c2, w2, bl, main, mid, top = s
    a, b = C(c1), C(c2); lps = main == "loop"
    atm = [keys(a, w1), keys(a, w2), keys(b, (w2[0], w2[1])), keys(a[:2] if name != "SECOND SIDE" else [a[2], a[0]], ("HOLD", "SING"))]
    bas = [low(a, (bl[0], "one")), low(a, bl), low(b, (bl[1], bl[0])), "."*32]
    dr = [DR["none"] if lps else DR[main], DR[mid], DR[top], DR["gone"] if lps else DR["bd"]]
    if lps: bt = "{{{0}}, {{28, 4, 0, K(KP_R16)}}, {{12, 2, 5, 0}, {14, 2, 5, 0}, {28, 4, 0, K(KP_R8)}}, {{0, 2, 1, 0}, {16, 2, 1, K(KP_DUB)}}}"; only = 8
    else: bt = "{{{0}}, {{0}}, {{0}}, {{0}}}"; only = 15
    sw = 0
    return "    {%s, %d, %d, %d, %d, %d, BS_%s, {%s}, {%s}, %d, %d, 0, {%s}, 50,      /* %s, %s */\n     {%s},\n     {%s},\n     %s, %d,\n     {%s}}" % (
        q(name), bpm, key, sc, L.index(lp), P.index(pr), bs, ", ".join(map(str, bp)), ", ".join(map(str, vol)), 50, 25, ", ".join(map(str, lay)), lp, pr,
        ", ".join(map(q, bas)), ",\n      ".join(map(q, atm)), bt, only, ",\n      ".join("{%s}" % ", ".join(map(q, d)) for d in dr))
f = pathlib.Path(sys.argv[1]); s = f.read_text(); i = s.index("static const song_t SONG[NSONG] = {"); j = s.index("\n};", i)
f.write_text(s[:i] + "static const song_t SONG[NSONG] = {      /* written by sketch/gen_songs.py */\n" + ",\n".join(map(song, S)) + "," + s[j:])
