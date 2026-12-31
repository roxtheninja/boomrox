#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0
"""samples/tones: the PADS' and the BASS's recorded notes. Three pads made here, which come round without a seam; a Wurlitzer, a piano, a vibraphone, a
strumstick and a double bass from open recordings (samples/CREDITS.md). A file is SET_NOTE[_LOOP].wav, at a rate of its own; LOOP: where it comes round to.
usage: gen_tones.py LIBRARIES samples/tones"""
from real_beats import *
import wave
LEAD = 600
def write(name, x, sr, st=1.):
    w = wave.open(str(OUT/(name+".wav")), "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((norm(x)*28000*st).astype("<i2").tobytes()); w.close()
def pad(kind, m, T=1.2):                  # every partial and every slow movement a whole number of times in T
    sr = {"cloud": 12000, "warm": 8000, "aah": 12000}[kind]; n = int(T*sr); t = np.arange(n)/sr; f = 440*2**((m-69)/12); r = np.random.default_rng(m); o = np.zeros(n); q = lambda h: round(h*T)/T
    cut = {"cloud": 1300, "warm": 720, "aah": 5000}[kind]
    for d, a in ((-9, .8), (-3, 1), (2, 1), (8, .8)):
        g = f*2**(d/1200)
        for k in range(1, 60):
            h = q(g*k)
            if h > sr*.45: break
            if kind == "aah": amp = sum(v*np.exp(-((h-c)/b)**2) for c, b, v in ((650, 160, 1), (1080, 170, .6), (2650, 300, .16)))/k**.4+(.35 if k == 1 else 0)
            else: amp = (1/k if k % 2 or kind == "cloud" else .3/k)/(1+(h/cut)**4)**.5
            mv = 1+.35*np.sin(2*np.pi*((k % 3)+1)/T*t+r.random()*6.28)       # it swims
            o += a*amp*mv*np.sin(2*np.pi*h*t+r.random()*6.28+(.25*np.sin(2*np.pi*(2 if kind != "aah" else 8)/T*t) if kind != "cloud" else 0))
    if kind == "warm": s = q(f/2); o += .8*np.sin(2*np.pi*s*t)
    write("%s_%d_%d" % (kind, m, LEAD), np.concatenate((o[-LEAD:], o)), sr)
def struck(name, kind, m, sr, dur, cut, vel=1.):
    x = note(kind, m, dur+.3); x = lp(hp(x, 60), min(cut, sr*.45), 4); x = comp(x, .35, 2.5, .004, .15); x = x[:int(dur*SR)].copy(); f = int(len(x)*.3); x[-f:] *= np.linspace(1, 0, f)**1.5
    write("%s_%d" % (name, m), S.resample_poly(np.pad(x, (0, 100)), sr, SR)[:int(dur*sr)], sr)
OUT.mkdir(parents=True, exist_ok=True)
for k in ("cloud", "warm", "aah"):
    for m in (48, 57, 66): pad(k, m)
for m in (45, 54, 61, 70): struck("wurli", "wurli", m, 10000, 1.2, 4200)
for m in (48, 57, 66, 75): struck("piano", "piano", m, 8000, 1.1, 2600)
for m in (60, 71, 81): struck("vibes", "vibes", m, 10000, 1.2, 4600)
for m in (50, 57, 64, 71): struck("strum", "guitar", m, 12000, .75, 5000)
for m in (27, 33, 39): struck("bass", "bass", m, 8000, .9, 2800)
