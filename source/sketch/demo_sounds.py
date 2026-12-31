#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""BOOMROX: listening sketches, every sound made here from sines and noise. Usage: demo_sounds.py OUTDIR (needs numpy, scipy)."""
import sys, pathlib
import numpy as np
from scipy.signal import butter, sosfilt, resample_poly, fftconvolve
from scipy.io import wavfile
SR = 44100; BPM = 84; S16 = 60 / BPM / 4; SW = 0.17          # SW: how late the even sixteenths are, in sixteenths
R = np.random.default_rng(1977)
hz = lambda n: 440 * 2 ** ((n - 69) / 12)
T = lambda d: np.arange(int(d * SR)) / SR
def flt(x, f, kind="low", o=2): return sosfilt(butter(o, f, kind, fs=SR, output="sos"), x)
def at(step, late=0.0): return (step + (SW if step % 2 else 0)) * S16 + late
def put(buf, x, t, g=1.0):
    i = int(t * SR); n = min(len(x), len(buf) - i)
    if n > 0: buf[i:i + n] += x[:n] * g
def fade(x, ms=12):
    n = min(len(x), int(ms * SR / 1000)); x = x.copy(); x[-n:] *= np.linspace(1, 0, n); return x
# ---- keys
def rhodes(n, d, v=0.8):
    t = T(d + 0.25); f = hz(n)
    tine = np.sin(2*np.pi*f*14*t) * np.exp(-t*14) * 0.35 * v * min(1, 300/f)
    x = np.sin(2*np.pi*f*t + (0.9*v*np.exp(-t*2.2)+0.12)*np.sin(2*np.pi*f*t) + tine) * np.exp(-t*(0.8+f/900))
    x += 0.12*np.sin(4*np.pi*f*t)*np.exp(-t*3)
    e = np.minimum(1, t/0.004) * np.where(t > d, np.exp(-(t-d)*18), 1)
    return fade(np.tanh(x*e*1.2) * v)
def felt(n, d, v=0.8):
    t = T(d + 0.35); f = hz(n); x = np.zeros_like(t)
    for k in range(1, 9):
        fk = f*k*np.sqrt(1+0.0004*k*k)
        for dt in (-0.6, 0.5): x += np.sin(2*np.pi*(fk+dt*0.4*k**.5)*t + k) * np.exp(-t*(0.9+0.55*k)) / k**1.9
    thump = flt(R.standard_normal(len(t)), 320) * np.exp(-t*55) * 0.9
    e = np.minimum(1, t/0.007) * np.where(t > d, np.exp(-(t-d)*11), 1)
    return fade(flt((x*0.5+thump)*e, 1900) * v)
def pad(n, d, v=0.8):
    t = T(d + 0.9); f = hz(n); x = np.zeros_like(t)
    for i, c in enumerate((-7, -2.5, 3, 8)):
        p = np.cumsum(f*2**((c + 6*np.sin(2*np.pi*(0.31+0.07*i)*t+i))/1200))/SR
        x += 2*np.abs(2*(p % 1)-1)-1 + 0.35*np.sin(2*np.pi*p)
    e = np.minimum(1, t/0.45)*np.where(t > d, np.exp(-(t-d)*4), 1)
    return fade(flt(x*0.25*e*(0.86+0.14*np.sin(2*np.pi*0.7*t)), 1100)*v, 60)
def vibes(n, d, v=0.8):
    t = T(1.8); f = hz(n)
    x = np.sin(2*np.pi*f*t)*np.exp(-t*2) + 0.3*np.sin(2*np.pi*f*4*t)*np.exp(-t*9) + 0.08*np.sin(2*np.pi*f*10*t)*np.exp(-t*40)
    return fade(x*(1-0.3*(0.5+0.5*np.sin(2*np.pi*5.2*t)))*np.minimum(1, t/0.002)*v)
def pluck(n, d, v=0.8):                                        # a nylon string: Karplus-Strong
    N = int(SR/hz(n)); ln = int((d+0.5)*SR); b = flt(R.standard_normal(N), 2400); b -= b.mean(); y = np.zeros(ln); y[:N] = b
    for s in range(N, ln, N):
        seg = y[s-N:s]; nx = 0.4985*(seg + np.roll(seg, 1)); m = min(N, ln-s); y[s:s+m] = nx[:m]
    t = np.arange(ln)/SR
    return fade(y*1.6*np.where(t > d, np.exp(-(t-d)*14), 1)*v)
def bass(n, d, v=0.8):
    t = T(d+0.06); f = hz(n)*(1+0.03*np.exp(-t*60)); p = np.cumsum(f)/SR
    x = np.sin(2*np.pi*p) + 0.28*np.sin(4*np.pi*p)*np.exp(-t*5) + 0.1*np.sin(6*np.pi*p)*np.exp(-t*9)
    return fade(np.tanh(1.5*x*np.exp(-t*1.1)*np.minimum(1, t/0.006)*np.where(t > d, np.exp(-(t-d)*60), 1))*v)
# ---- drums
def kick(v=1):
    t = T(0.34); p = np.cumsum(52+95*np.exp(-t*38))/SR
    return fade(np.tanh(2.0*np.sin(2*np.pi*p)*np.exp(-t*9.5)) + flt(R.standard_normal(len(t)), 1800)*np.exp(-t*160)*0.7)*v
def snare(v=1):
    t = T(0.26); n = R.standard_normal(len(t))
    x = 0.8*np.sin(2*np.pi*np.cumsum(178+70*np.exp(-t*60))/SR)*np.exp(-t*20) + flt(flt(n, 900, "high"), 6200)*np.exp(-t*19)*0.75 + flt(n, 480)*np.exp(-t*40)
    return fade(np.tanh(1.8*x))*v*0.8
def rim(v=1):
    t = T(0.07); return fade((np.sin(2*np.pi*1650*t)+np.sin(2*np.pi*540*t))*np.exp(-t*75))*v*0.5
def hat(v=1, d=0.04):
    t = T(d*5); return fade(flt(flt(R.standard_normal(len(t)), 5200, "high"), 9500)*np.exp(-t/d))*v*0.5
def drums(bars, ghost=True, fill=False):
    b = np.zeros(int(bars*16*S16*SR))
    for bar in range(bars):
        o = bar*16
        for s in ((0, 7, 10) if bar % 2 == 0 else (0, 3, 10, 15)): put(b, kick(1 if s in (0, 10) else .7), at(o+s, .004))
        for s in (4, 12): put(b, snare(), at(o+s, .014))
        for s in range(0, 16, 2): put(b, hat(.75 if s % 4 else .5), at(o+s, .003))
        if ghost:
            for s, v in ((7, .16), (9, .22), (15, .13)): put(b, snare(v), at(o+s, .01))
            for s in (3, 11): put(b, hat(.3), at(o+s))
        if bar % 2: put(b, hat(.55, .16), at(o+14))
    return b
def room(x, d=0.35, wet=0.12):
    t = T(d); ir = flt(R.standard_normal(len(t)), 3500)*np.exp(-t*14); ir /= np.sqrt((ir**2).sum())
    return x + wet*fftconvolve(x, ir)[:len(x)]
# ---- the record, the tape
def wow(x, depth=0.0016):
    t = np.arange(len(x)); s = t/SR
    return np.interp(np.clip(t + SR*depth*(np.sin(2*np.pi*.55*s)+.22*np.sin(2*np.pi*6.3*s)), 0, len(x)-1), t, x)
def crackle(n, g=1.0):
    x = np.zeros(n); k = int(n/SR*11); x[R.integers(0, n, k)] = R.standard_normal(k)*R.random(k)**3*3
    return g*(flt(flt(x, 5200), 700, "high")*1.5 + 0.004*flt(R.standard_normal(n), 3800) + 0.01*flt(R.standard_normal(n), 60))
def firmware(x, sr=12600):                                     # what a two-bar loop is in the FM-1's memory: 12.6 kHz
    return resample_poly(resample_poly(x, sr//100, 441), 441, sr//100)[:len(x)]
CH = [(50, [57, 60, 64, 65]), (43, [59, 64, 65, 69]), (48, [55, 59, 62, 64]), (45, [55, 61, 65, 70])]     # Dm9 G13 Cmaj9 A7b13
def sampled():                                                 # two bars of a record that never was
    b = np.zeros(int(32*S16*SR))
    for i, (r, c) in enumerate(CH):
        o = i*8
        put(b, bass(r-12 if r > 47 else r, 5*S16, .35), at(o))
        for k, n in enumerate(c): put(b, rhodes(n, 6*S16, .3), at(o)+k*.012)
        for s, n in zip((3, 5, 6), (c[3]+12, c[2]+12, c[1]+12)): put(b, pluck(n, 2*S16, .55), at(o+s))
        put(b, vibes(c[3]+12 if i % 2 else c[1]+24, 1, .14), at(o+7))
    b = room(b, .5, .3)
    return firmware(wow(flt(flt(np.tanh(b*1.4), 4200), 90, "high"), .0022))
def chop(loop, plan):                                          # plan: (step, slice, sixteenths, semitones)
    out = np.zeros(len(loop)); c = len(loop)//16
    for st, sl, ln, semi in plan:
        k = 2**(semi/12); n = int(ln*S16*SR); src = sl*c + np.arange(n)*k
        x = np.interp(src % len(loop), np.arange(len(loop)), loop); x[:80] *= np.linspace(0, 1, 80); put(out, fade(x, 8), at(st))
    return out
def duck(x, dr, amt=.45):
    e = np.abs(flt(dr, 120)); a = np.exp(-1/(SR*.11)); from_ = np.maximum.accumulate
    n = 256; pk = np.array([e[i:i+n].max() for i in range(0, len(e), n)]); g = np.zeros_like(pk); s = 0
    for i, p in enumerate(pk): s = max(p, s*a**n); g[i] = s
    return x*(1-amt*np.clip(np.interp(np.arange(len(x)), np.arange(len(g))*n, g), 0, 1))
def master(x, name, out, cr=.5):
    x = np.tanh(1.15*flt(wow(x, .0007), 9500))*.8 + crackle(len(x), cr)
    n = int(.25*SR); x[-n:] *= np.linspace(1, 0, n); x *= .89/np.abs(x).max()
    wavfile.write(out/(name+".wav"), SR, (np.clip(x, -1, 1)*32767).astype(np.int16)); print(name, round(len(x)/SR, 1), "s  rms", round(float(20*np.log10(np.sqrt((x**2).mean()))), 1))
def bassline(bars, notes):
    b = np.zeros(int(bars*16*S16*SR))
    for bar in range(0, bars, 2):
        for i, r in enumerate(notes):
            o = bar*16+i*8; put(b, bass(r, 3.4*S16, .8), at(o, .006)); put(b, bass(r, 1.2*S16, .55), at(o+5)); put(b, bass(r+(7 if i % 2 else 12), .9*S16, .5), at(o+7))
    return b
def main():
    out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    bl = [38, 31, 36, 33]
    # A: the loop is a record, cut on the keys
    lp = sampled(); lp /= np.abs(lp).max()
    ch = chop(lp, [(0, 0, 3, 0), (3, 2, 3, 0), (6, 3, 2, 0), (8, 4, 4, 0), (12, 4, 1, 0), (13, 4, 1, 0), (14, 6, 2, 0), (16, 8, 6, 0), (22, 10, 2, 0), (24, 12, 3, 0), (27, 12, 1, 0), (28, 13, 2, 0), (30, 15, 2, 0)])
    d4 = drums(4); body = np.concatenate([ch, ch]); a = duck(body*.62, d4)*1.0 + room(d4)*.62 + bassline(4, bl)*.42
    master(np.concatenate([lp*.62, ch*.62, a, a]), "A-loops-de-vinilo", out, .7)
    # B: the loop is a break, and the keys play the chords
    br = firmware(room(np.tanh(drums(2)*1.5), .4, .45), 12600); br /= np.abs(br).max()
    cut = chop(br, [(0, 0, 4, 0), (4, 2, 4, 0), (8, 5, 2, 0), (10, 0, 2, 0), (12, 2, 3, 0), (15, 2, 1, 0), (16, 8, 8, 0), (24, 13, 2, 0), (26, 13, 2, 0), (28, 14, 2, 0), (30, 6, 1, 0), (31, 6, 1, 0)])
    k = np.zeros(int(64*S16*SR))
    for bar in (0, 2):
        for i, (r, c) in enumerate(CH):
            o = bar*16+i*8
            for j, n in enumerate(c): put(k, rhodes(n, 5*S16, .3), at(o)+j*.01); put(k, pad(n, 7*S16, .13), at(o))
            put(k, rhodes(c[3]+12, S16, .2), at(o+6))
    b4 = np.concatenate([br, cut]); b = duck(room(k, .5, .25)*.62, b4) + b4*.62 + bassline(4, bl)*.42
    master(np.concatenate([br*.7, cut*.7, b, b]), "B-loops-de-bateria", out, .5)
    # the keys, one after another: the same two chords and a phrase
    tour = []
    for f, g in ((rhodes, .34), (felt, .75), (pad, .3), (vibes, .32), (pluck, .7)):
        x = np.zeros(int(32*S16*SR)); 
        for i, (r, c) in enumerate(CH[:2]):
            for j, n in enumerate(c): put(x, f(n, 7*S16, g), at(i*8)+j*.014)
        for s, n in ((16, 76), (18, 74), (19, 72), (22, 67), (24, 69)): put(x, f(n, 1.8*S16 if s < 24 else 5*S16, g*1.1), at(s))
        x = room(x, .5, .25); tour.append(x*.6/np.abs(x).max())
    master(np.concatenate(tour), "C-teclas", out, .25)
main()
