#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0
"""The kits of DRUMS and the breaks of LOOPS, from the sketches of real_drums.py: every hit goes through its kit's bus on its own, at its level.
usage: gen_drums.py LIBRARIES samples (writes samples/drums/*.wav, samples/drums/kits.json and samples/loops/*.wav; needs numpy, scipy, ffmpeg)"""
from real_drums import *
import json
from scipy.io import wavfile
KITS = [(3, "CLOUD"), (31, "DRY"), (32, "LAZY"), (33, "DEEP"), (34, "DUST"), (35, "BOSSA"), (36, "CLAPS"), (38, "FAT")]
LEN = {"k": .34, "s": .24, "g": .09, "d": .11, "u": .10}      # seconds at most
BREAKS = [("ollie", 88, 0, 0), ("kickflip", 94, 7, 1), ("manual", 78, 2, 1), ("boardslide", 90, 6, 1), ("nollie", 84, 5, 0), ("grind", 96, 1, 1), ("heelflip", 86, 4, 1), ("fakie", 72, 3, 0)]     # name, tempo, kit, which of its two bars
def write(p, x, sr, peak=.95):
    y = S.resample_poly(x, sr, SR) if SR % sr else S.resample_poly(x, 1, SR//sr); m = np.abs(y).max(); y = y/m*peak
    p.parent.mkdir(parents=True, exist_ok=True); wavfile.write(p, sr, np.round(y*32767).astype(np.int16)); return m/peak, len(y)
def fade(x, thr=.006, most=.5):           # as long as it is heard, with its end faded
    e = np.abs(x) > thr*np.abs(x).max(); n = min(len(x), int(most*SR), len(e)-np.argmax(e[::-1])+200); x = x[:n].copy(); f = min(n//3, int(.02*SR)); x[-f:] *= np.linspace(1, 0, f)**2; return x
def pattern(P, keys, hold=1):
    o = ["."]*32
    for b in (0, 1):
        for n, st, v in P(b):
            if n in keys: o[b*16+st] = "X" if v >= .8 else "x"
    s = "".join(o); return s if "x" in s.lower() else ""
def bar(k, bpm, b):                       # one bar that goes round: its tails are at its beginning
    H, P, swing, late, bus, cut = make(k); n = int(round(16*SR*15/bpm)); st = n/16; dr = np.zeros(4*n); g = np.random.default_rng(5)
    for r in range(4):
        for nm, q, v in P(b): i = int(r*n+q*st+(st*swing if q % 2 else 0)+(late if nm == "s" else 0)*SR); x = H[nm][0][:len(dr)-i]; dr[i:i+len(x)] += x*H[nm][1]*v
    return lp(bus(dr), cut, 2)[2*n:3*n]
out = pathlib.Path(sys.argv[2]); J = []; tot = 0
for i, (k, name) in enumerate(KITS):
    H, P, swing, late, bus, cut = make(k); dr = np.zeros(int(2*16*ST*SR)+SR)
    for b in (0, 1):
        for n, st, v in P(b): put(dr, H[n][0], at(b, st, swing), H[n][1]*v)
    lev = 10**(-16.5/20)/np.sqrt((lp(bus(dr), cut, 2)[:int(32*ST*SR)]**2).mean()); g = "g" if "g" in H else "r" if "r" in H else ""; K = {"name": name, "swing": min(100, round(swing/.3333*100)), "late": round(late*22050), "hit": {}}
    src = {"k": "k", "s": "s", "g": g, "d": "d" if "d" in H else "h", "u": "u" if "u" in H else ""}
    for t, n in src.items():
        if not n: continue
        x = np.pad(H[n][0]*H[n][1], (0, 8000)); y = fade(lp(bus(x), cut, 2), most=LEN[t] if not (k == 33 and t == "s") else .42); sr = 11025 if t == "k" else 22050
        m, c = write(out/("drums/%02d%s.wav" % (i, t)), y, sr); K["hit"][t] = round(float(m*lev), 3); tot += c//2
    K["pat"] = [pattern(P, "k"), pattern(P, "s"), pattern(P, "gr"), pattern(P, "d" if "d" in H else "h" if k != 3 else "d"), pattern(P, "ho" if "d" in H else "o"), "", pattern(P, "u"), ""]
    J.append(K); print("%-6s" % name, K["swing"], K["late"], K["hit"], "%d B" % tot)
hat = fade(hit(repitch(drum("hh_half_vl3_rr1", MIC), -2), .3, 24000, 12, 7500, .10, .05), most=.22); rd = fade(hit(repitch(drum("ride_ride_vl2_rr1", {"lofi": 1}), -2), .25, 24000, 12, 7000, .12, .22), most=.62)
for n, x, l in (("hat", hat, .22), ("ride", rd, .2)): m, c = write(out/("drums/%s.wav" % n), x, 22050); tot += c//2; print(n, c//2)
B = []
for name, bpm, i, b in BREAKS:
    x = bar(KITS[i][0], bpm, b); _, c = write(out/("loops/%s_%d.wav" % (name, bpm)), x, 10000); H, P = make(KITS[i][0])[:2]; kk = 0
    for n, st, v in P(b): kk |= (n == "k") << st
    f = lambda q: min([st for n, st, v in P(b) if n in q and st] or [2]); B.append({"name": name, "kicks": kk | kk << 16, "fill": [0, f("s"), f("gr") if any(n in "gr" for n, _, _ in P(b)) else 2]}); print("%-10s %d" % (name, c//2))
(out/"drums/kits.json").write_text(json.dumps({"kits": J, "breaks": B}, indent=1)); print("drums %d B" % tot)
