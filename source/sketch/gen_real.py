#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""ARP's two banks and the loops of LOOPS, cut from real recordings published on Freesound as CC0 1.0 (samples/CREDITS.md: who, and the number of each).
Cut, faded and levelled, nothing more: no crushing, no saturation. usage: gen_real.py RECORDINGS SAMPLES: RECORDINGS holds NUMBER.wav, mono, 44100 Hz (needs numpy, scipy)"""
import sys, pathlib
import numpy as np
from scipy.signal import butter, sosfiltfilt, resample_poly
from scipy.io import wavfile
SRC, OUT = map(pathlib.Path, sys.argv[1:3]); SR = 44100
def flt(x, f, kind): return sosfiltfilt(butter(2, f, kind, fs=SR, output="sos"), x)
norm = lambda x: x/(np.abs(x).max()+1e-9)
def rec(n): r, x = wavfile.read(SRC/f"{n}.wav"); assert r == SR and x.ndim == 1; return x/32768.
def cut(n, a, b, g=1.0, fi=.002, fo=.03):
    x = norm(rec(n)[int(a*SR):int(b*SR)])*g; i, o = int(fi*SR), int(fo*SR); x[:i] *= np.sin(np.linspace(0, np.pi/2, i))**2; x[-o:] *= np.cos(np.linspace(0, np.pi/2, o))**2; return x
def join(*p):                                                    # (seconds after the end of the one before, piece)
    y = np.zeros(0)
    for gap, x in p: y = np.concatenate([y, np.zeros(int(gap*SR)), x])
    return y
def hold(x, db):                                                 # a limiter that sees a millisecond ahead: the peaks give way so many decibels, and their shape stays
    x = norm(x); top = 10**(-db/20); n = int(.001*SR); a = np.abs(x); m = np.max(np.lib.stride_tricks.sliding_window_view(np.pad(a, n), 2*n+1), axis=1)
    want = np.minimum(1, top/np.maximum(m, 1e-9)); g = np.empty(len(x)); v = 1.0; rel = 1-np.exp(-1/(.06*SR))
    for i, w in enumerate(want): v = w if w < v else v+(w-v)*rel; g[i] = v
    g = np.convolve(np.pad(g, n//2, mode="edge"), np.ones(n//2*2+1)/(n//2*2+1), "valid")[:len(x)]; return norm(x*g)
def faster(x, q): return resample_poly(x, 100, round(100*q))
# name: the sound, the rate it is kept at, its low cut, how much its peaks give way
S = {
 "lighter": (lambda: cut(622700, .06, .62, fo=.25), 22050, 90, 9),
 "zippo":   (lambda: join((0, cut(838151, .15, .40, .8)), (.03, cut(47988, 4.14, 4.56, fo=.15))), 22050, 120, 7),
 "match":   (lambda: cut(160485, .08, .88, fo=.3), 22050, 120, 12),
 "grinder": (lambda: cut(524776, 24.10, 24.95), 16000, 120, 3),
 "paper":   (lambda: cut(454157, .85, 1.75, fo=.15), 16000, 150, 5),
 "inhale":  (lambda: cut(516695, .12, 1.25, fi=.12, fo=.15), 16000, 150, 4),
 "bong":    (lambda: cut(849075, 4.42, 5.85, fi=.03, fo=.25), 16000, 50, 5),
 "exhale":  (lambda: cut(513854, .16, 1.45, fi=.01, fo=.35), 14700, 70, 1),
 "cough":   (lambda: cut(459607, .97, 1.88, fo=.08), 16000, 90, 2),
 "can":     (lambda: join((0, cut(581067, .47, .66, .9, fo=.05)), (.12, cut(581067, .99, 1.22, 1, fo=.1))), 22050, 100, 4),
 "ice":     (lambda: cut(436971, .04, .86, fo=.3), 22050, 200, 4),
 "ollie":   (lambda: cut(515229, 0, .92, fo=.15), 16000, 50, 2),
 "siren":   (lambda: faster(cut(239498, 3.7, 9.0, fi=.3, fo=2.2), 2.5), 14700, 120, 0),
 "wheels":  (lambda: cut(540777, 3.25, 4.75, fi=.06, fo=.4), 14700, 50, 4),
 "sword":   (lambda: cut(581594, .33, 1.35, fo=.6), 22050, 200, 3),
 "blade":   (lambda: cut(775019, .26, 1.08, fo=.1), 22050, 200, 4),
 "scratch": (lambda: cut(43404, .13, .79), 16000, 50, 0),
 "chirp":   (lambda: cut(274129, 0, .285, fo=.02), 16000, 50, 0),
 "rewind":  (lambda: cut(679970, .02, 1.05, fo=.15), 16000, 100, 0),
 "needle":  (lambda: cut(556722, .10, .90, fo=.35), 22050, 40, 9),
 "tape":    (lambda: cut(572138, 2.22, 2.60, fo=.12), 22050, 50, 7),
 "spray":   (lambda: join((0, cut(181266, 1.45, 1.95, .7)), (.03, cut(181266, 4.92, 5.38, fi=.01, fo=.06))), 22050, 120, 2)}
# the loops: two bars each, retuned by whole semitones as a record is sped up or slowed down, so that the key is a key.
# name: recording, from, to, semitones | name: recording, semitones, tempo, chops (step, from, steps)
LOOPS = {"piano": (168864, .46, 7.34, 3), "guitar": (704681, .025, 4.935, -2), "vibes": (353129, .0, 5.52, -1),
         "sax": (709368, -1, 80, ((0, 4.02, 10), (16, 5.77, 7), (24, 4.02, 4))),
         "keys": (502937, 0, 32*15/85, 0), "felt": (629526, 0, 32*15/87, 0), "flute": (622429, .0, 5.40, 0), "soul": (717363, 96*15/86, 128*15/86, 0)}
RATE = {"keys": 8820, "felt": 7350, "flute": 8820, "soul": 8820}               # darker ones need less (the others: 11025)
def loop(k):
    v = LOOPS[k]; LR = RATE.get(k, 11025)
    if len(v) == 4 and not isinstance(v[3], tuple):
        n, a, b, st = v; q = 2**(st/12); x = rec(n)[int(a*SR):int(b*SR)+4000]; N = round((b-a)/q*LR); t = np.arange(round((b-a)/q*SR))*q; y = np.interp(t, np.arange(len(x)), x)
    else:
        n, st, bpm, ch = v; q = 2**(st/12); s16 = 15/bpm; N = round(32*s16*LR); y = np.zeros(round(32*s16*SR)); x = rec(n)
        for s, a, l in ch:
            d = int(l*s16*SR); c = np.interp(np.arange(d)*q, np.arange(int(d*q)+4), x[int(a*SR):int(a*SR)+int(d*q)+4]); c[-2200:] *= np.cos(np.linspace(0, np.pi/2, 2200))**2; c[:90] *= np.linspace(0, 1, 90); i = int(s*s16*SR); y[i:i+len(c)] += c[:len(y)-i]
    y = norm(flt(np.concatenate([y, y, y]), 90, "high")); y = hold(y, 3); y = resample_poly(y, 1, SR//LR); m = len(y)//3; y = norm(y[m:m+N]); y = np.pad(y, (0, N-len(y)))
    if k in RATE: n = LR//100; y[:n//4] *= np.linspace(0, 1, n//4); y[-n:] *= np.linspace(1, 0, n)      # where it goes round: no step
    return y, 32*15/(N/LR)
if __name__ == "__main__":
    tot = 0
    for k, (f, q, lo, db) in S.items():
        y = flt(f(), lo, "high"); y = hold(y, db) if db else norm(y); g = np.gcd(q, SR); y = norm(resample_poly(y, q//g, SR//g)); tot += len(y)//2
        wavfile.write(OUT/"fx"/f"{k}.wav", q, np.round(y*.9*32767).astype(np.int16)); print(f"{k:8} {len(y)/q:.2f} s {len(y)//2} B rms {np.sqrt((y**2).mean()):.2f}")
    print("total", tot)
    for k in LOOPS:
        y, bpm = loop(k); wavfile.write(OUT/"loops"/f"{k}_{round(bpm)}.wav", RATE.get(k, 11025), np.round(y*.9*32767).astype(np.int16)); print(f"{k:8} {bpm:.2f} bpm {len(y)} samples, {len(y)//2} B, rms {np.sqrt((y**2).mean()):.2f}")
