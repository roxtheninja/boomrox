#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0
"""The voices of ARP's black keys, as if off an old record: words of LibriVox readers (voice-zero, CC0) telling "The North Wind and the Sun".
usage: gen_voices.py LIBRARIES samples/fx (needs numpy, scipy, ffmpeg)"""
from real_beats import *
from scipy.io import wavfile
V = [("northwind", "alana_jordan", .10, 1.08, -4), ("thesun", "alan_davis_drake", 1.00, 1.62, -2), ("stronger", "alana_jordan", 3.46, 4.30, -5), ("traveler", "alan_davis_drake", 4.02, 4.86, -3), ("warmcloak", "alana_jordan", 7.12, 8.30, -4)]
def edges(x, a, b):                       # to the quietest place near where the word begins and ends
    e = np.sqrt(np.convolve(x**2, np.ones(882)/882, "same")); q = lambda t, w=.07: (i := max(0, int((t-w)*SR)))+int(np.argmin(e[i:int((t+w)*SR)])); return q(a), q(b)
for name, who, a, b, st in V:
    x = load(VZ/(who+".flac")); i, j = edges(x, a, b); y = x[i:j].copy(); f = int(.01*SR); y[:f] *= np.linspace(0, 1, f); y[-4*f:] *= np.linspace(1, 0, 4*f)
    y = norm(hp(repitch(y, st), 260)); y = np.pad(comp(y, .12, 5, .004, .08), (0, int(.08*SR))); y = wow(sat(lp(norm(y), 3600, 2), 2.0), .0008, .00010); y = y+.22*verb(y, .5, 2500, .01)
    y = crush(norm(y), 11025, 9); y = norm(S.resample_poly(y, 1, 4)); y[-600:] *= np.linspace(1, 0, 600); wavfile.write(OUT/(name+".wav"), 11025, np.round(y*30000).astype(np.int16)); print(name, "%.2f s" % (len(y)/11025))
