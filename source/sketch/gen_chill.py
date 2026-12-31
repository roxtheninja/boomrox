#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""The second bank of ARP: a lighter, smoke, water, a can, and the small noises of this music. All made here from sines and noise, but AAH and STAB, which are cut from our own
tones. Nothing is sampled from a record. usage: gen_chill.py SAMPLES (needs numpy, scipy)"""
import sys, pathlib
import numpy as np
from scipy.signal import butter, sosfilt, resample_poly, fftconvolve
from scipy.io import wavfile
D = pathlib.Path(sys.argv[1]); SR = 44100; R = np.random.default_rng(77)
T = lambda d: np.arange(int(d*SR))/SR
def flt(x, f, kind="low", o=2): return sosfilt(butter(o, f, kind, fs=SR, output="sos"), x)
bp = lambda x, a, b, o=2: flt(flt(x, a, "high", o), b, "low", o)
nz = lambda n: R.standard_normal(n)
norm = lambda x: x/(np.abs(x).max()+1e-9)
def put(y, x, at, g=1.0): i = int(at*SR); n = min(len(x), len(y)-i); y[i:i+n] += g*x[:n]
def env(d, *p): t = T(d); return np.interp(t, [a for a, _ in p], [b for _, b in p])
def room(x, secs=.35, dark=2600, wet=.25): t = T(secs); ir = flt(nz(len(t)), dark)*np.exp(-6.9*t/secs); ir /= np.sqrt((ir**2).sum()); return x+wet*fftconvolve(x, ir)[:len(x)]
def out(name, x, lp=4600, ms=30):
    x = flt(flt(norm(x), 60, "high"), lp); x = np.tanh(1.4*norm(x)); n = int(ms*SR/1000); x[-n:] *= np.linspace(1, 0, n); y = norm(resample_poly(x, 1, 4)); y = np.round(y*512)/512
    wavfile.write(D/"fx"/(name+".wav"), 11025, np.round(y*.9*32767).astype(np.int16)); print(name, "%.2f s" % (len(y)/11025))
def tone(f): r, x = wavfile.read(D/"tones"/f); x = x.astype(float); x = x if x.ndim == 1 else x.mean(1); return norm(resample_poly(x, SR//np.gcd(SR, r), r//np.gcd(SR, r)))
def mouth(d, fs, src=None):                                       # air through a mouth: noise with the resonances of a throat
    n = nz(int(d*SR)) if src is None else src; return sum(g*norm(bp(n, f*.75, f*1.3)) for f, g in fs)
# the wheel against the flint, twice; the second time it lights
def flick(): 
    y = np.zeros(int(.09*SR))
    for k in range(13): put(y, bp(nz(260), 2200, 7000)*np.exp(-np.arange(260)/55), .005+k*.0052+R.uniform(0, .001), R.uniform(.5, 1))
    return norm(y)
y = np.zeros(int(.80*SR)); put(y, flick(), .0, .75); put(y, flick(), .24, 1.0); fl = flt(nz(int(.46*SR)), 850)*env(.46, (0, 0), (.03, 1), (.10, .55), (.46, .12)); put(y, norm(fl), .32, .42); put(y, bp(nz(int(.4*SR)), 1500, 4000)*env(.4, (0, 0), (.02, 1), (.4, 0)), .32, .05); out("lighter", room(y, .15, 3000, .15), 5200)
# drawn in: it rises, the ember crackles, it stops short
d = 1.0; y = norm(mouth(d, ((900, .5), (1900, 1), (3300, .7))))*env(d, (0, 0), (.15, .25), (.75, 1), (.88, .8), (.93, 0), (d, 0))
for _ in range(26): put(y, bp(nz(200), 1500, 5000)*np.exp(-np.arange(200)/25), R.uniform(.12, .85), R.uniform(.05, .28))
out("inhale", y)
# and out: a long, falling breath
d = 1.45; n = nz(int(d*SR)); a = mouth(d, ((480, 1), (1150, .8), (2300, .35)), n); b = mouth(d, ((380, 1), (800, .5)), n); m = env(d, (0, 1), (d, 0)); y = (norm(a)*m+norm(b)*(1-m))*env(d, (0, 0), (.05, 1), (.35, .75), (.9, .32), (d, 0)); out("exhale", room(y, .4, 2000, .25), 3600, 80)
# water: bubbles, each a sine that rises as it breaks, in a glass tube
d = 1.40; y = np.zeros(int(d*SR)); at = .10
while at < 1.22:
    k = R.uniform(.035, .07); t = T(k); f = R.uniform(170, 420); put(y, np.sin(2*np.pi*(f*t+f*R.uniform(3, 7)*t*t))*np.exp(-t/(k*.33))*np.minimum(1, t/.002), at, R.uniform(.4, 1)); at += R.exponential(.026)+.010
g = env(d, (0, 0), (.12, .5), (.5, 1), (1.15, .9), (1.28, 0), (d, 0)); tube = bp(nz(len(y)), 130, 330, 1); y = norm(y)*g+.18*norm(mouth(d, ((700, 1), (1700, .5))))*g+.22*norm(tube)*g; out("bong", room(y, .12, 1800, .3), 3200)
# a can: the ball, and the paint
y = np.zeros(int(.95*SR))
for at, g in ((0, .8), (.09, 1), (.17, .7), (.27, .9)): t = T(.05); put(y, (np.sin(2*np.pi*2350*t)+.6*np.sin(2*np.pi*3420*t)+.5*bp(nz(len(t)), 1500, 5000))*np.exp(-t*95), at, g*.5)
put(y, norm(bp(nz(int(.55*SR)), 1700, 6500))*env(.55, (0, 0), (.02, 1), (.42, .85), (.5, 0), (.55, 0)), .40, .7); out("spray", y, 5400)
# a siren of our own: up, and down, with its echo
d = 1.50; t = T(d); f = 520*2**(1.15*np.interp(t, [0, .42, .55, 1.0], [0, 1, 1, .15])); p = np.cumsum(f)/SR; y = np.tanh(2.2*np.sin(2*np.pi*p)+.8*np.sin(4*np.pi*p))*env(d, (0, 0), (.03, 1), (.62, 1), (.85, 0), (d, 0)); y = flt(y, 2200); e = np.zeros_like(y); put(e, flt(y, 1400), .24, .38); put(e, flt(y, 1000), .48, .18); out("siren", room(y+e, .5, 1800, .2), 2600, 90)
# a voice cut short, twice, from our choir: up a fifth
f = sorted(q.name for q in (D/"tones").glob("aah_*.wav")); x = tone(f[len(f)//2]); x = resample_poly(x, 2, 3); i = int(.15*SR); c = x[i:i+int(.42*SR)]; y = np.zeros(int(.62*SR)); s = c[:int(.10*SR)].copy(); s *= env(len(s)/SR, (0, 0), (.006, 1), (.085, 1), (.10, 0))[:len(s)]
l = c*env(len(c)/SR, (0, 0), (.006, 1), (.2, .8), (.42, 0))[:len(c)]; put(y, s, 0, .8); put(y, l, .16); out("aah", room(np.tanh(2*norm(y)), .3, 2400, .3), 3000, 40)
# a chord off a record: minor with its ninth, shut quickly
f = sorted(q.name for q in (D/"tones").glob("wurli_*.wav")); x = tone(f[len(f)//2]); d = .75; y = np.zeros(int(d*SR))
for n in (0, 3, 7, 10, 14): q = 2**((n-5)/12); j = np.arange(len(y))*q; put(y, np.interp(j, np.arange(len(x)), x, right=0), R.uniform(0, .008))
y = norm(y)*env(d, (0, 1), (.22, .8), (.30, .12), (d, 0)); y += .35*bp(nz(len(y)), 300, 2500)*np.exp(-T(d)*70)[:len(y)]*.4; out("stab", room(np.tanh(1.8*norm(y)), .45, 2200, .45), 3000, 60)
# the needle finds the groove
d = .75; t = T(d); y = np.sin(2*np.pi*62*t)*np.exp(-t*26)+.5*bp(nz(len(t)), 300, 2500)*np.exp(-t*60); y = norm(y)
for _ in range(20): put(y, bp(nz(150), 1200, 6000)*np.exp(-np.arange(150)/18), .06+R.uniform(0, .62), R.uniform(.08, .5))
y += .035*bp(nz(len(y)), 600, 5000); out("needle", y, 5000, 60)
# a toy ray gun
d = .42; t = T(d); f = 180+2300*np.exp(-t*13); y = np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*np.exp(-t*7); out("zap", room(flt(y, 2400), .3, 1800, .35), 2600, 60)
# two fingers
d = .30; t = T(d); y = bp(nz(len(t)), 1300, 2900)*np.exp(-t*130)+.6*np.sin(2*np.pi*1850*t)*np.exp(-t*110); put(y, bp(nz(400), 900, 3000)*np.exp(-np.arange(400)/60), .011, .8); out("snap", room(norm(y), .22, 3000, .35), 4600, 40)
