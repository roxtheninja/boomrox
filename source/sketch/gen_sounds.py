#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""BOOMROX's sounds, all of them: sines and noise from this script. Nothing is sampled. usage: gen_sounds.py SAMPLESDIR [loops] [shots] [drums] (needs numpy, scipy)"""
import sys, pathlib
import numpy as np
from scipy.signal import butter, sosfilt, resample_poly, fftconvolve
from scipy.io import wavfile
OUT = pathlib.Path(sys.argv[1]); SR = 44100
R = np.random.default_rng(1993)
T = lambda d: np.arange(int(d*SR))/SR
def flt(x, f, kind="low", o=2): return sosfilt(butter(o, f, kind, fs=SR, output="sos"), x)
bp = lambda x, a, b, o=2: flt(flt(x, a, "high", o), b, "low", o)
nz = lambda t: R.standard_normal(len(t))
norm = lambda x: x/(np.abs(x).max()+1e-9)
sin = lambda f, t: np.sin(2*np.pi*(np.cumsum(f)/SR if np.ndim(f) else f*t))
def fade(x, ms=12):
    n = min(len(x), int(ms*SR/1000)); x = x.copy(); x[-n:] *= np.linspace(1, 0, n); return x
def bits(x, b): q = 2**(b-1); return np.round(x*q)/q                       # the grain of an old sampler
def room(x, secs, dark, wet, cut=180):
    t = T(secs); ir = flt(nz(t), dark)*np.exp(-6.9*t/secs); ir /= np.sqrt((ir**2).sum())
    return x + wet*flt(fftconvolve(x, ir)[:len(x)], cut, "high")
def squash(x, thr=.07, ratio=14, att=.0012, rel=.09, up=.8, pre=0):     # an old compressor pushed hard: the hit gets through, then the rest is pulled up to it
    e = np.abs(x); n = 32; pk = np.array([e[i:i+n].max() for i in range(0, len(e), n)]); g = np.empty_like(pk); s = 0.0
    a, b = np.exp(-n/SR/att), np.exp(-n/SR/rel)
    for i, v in enumerate(pk): k = a if v > s else b; s = v+(s-v)*k; g[i] = 1 if s < thr else (s/thr)**(1/ratio-1)
    y = norm(x*np.interp(np.arange(len(x)), np.arange(len(g))*n, g))
    return norm(y*(1-up*.35) + up*np.tanh(3.5*y)*.5)
def sampler(x, sr=13000, b=10):                                          # in and out of twelve bits or fewer, held, not smoothed: its edges are the sound
    k = SR/sr; i = (np.arange(len(x))//k*k).astype(int); return bits(x[np.minimum(i, len(x)-1)], b)
def save(path, x, sr, peak=.9):
    y = norm(resample_poly(x, sr, SR) if SR % sr else x[::1] if sr == SR else resample_poly(x, 1, SR//sr))*peak
    p = OUT/path; p.parent.mkdir(parents=True, exist_ok=True); wavfile.write(p, sr, np.round(y*32767).astype(np.int16)); return len(y)
# ---- the pieces
def kick(hz=52, tau=.095, bite=.9, drv=3.4, d=.30):
    t = T(d); return fade(norm(np.tanh(drv*sin(hz*(1+2.6*np.exp(-t*52)), t)*np.exp(-t/tau)) + flt(nz(t), 1900)*np.exp(-t*170)*bite))
def snare(hz=182, tau=.05, air=.75, top=6200, body=.9, crack=.95, d=.22):
    t = T(d); n = nz(t)
    return fade(norm(np.tanh(3.0*(body*sin(hz*(1+.4*np.exp(-t*60)), t)*np.exp(-t*20) + bp(n, 900, top)*np.exp(-t/tau)*air + bp(n, 1500, 4200)*np.exp(-t*130)*crack + flt(n, 480)*np.exp(-t*40)*.8))))
def rim(d=.09):
    t = T(d); return fade(norm((sin(1650, t)+sin(540, t)*.8+.4*bp(nz(t), 1500, 5000))*np.exp(-t*70)))
def clap(d=.26):
    t = T(d); n = bp(nz(t), 800, 5200); e = sum(np.where(t >= a, np.exp(-np.maximum(t-a, 0)*w), 0) for a, w in ((0, 260), (.011, 260), (.023, 260), (.034, 24)))
    return fade(norm(np.tanh(1.6*n*e)))
def brush(d=.24):
    t = T(d); return fade(norm(bp(nz(t), 1400, 7000)*np.minimum(1, t/.02)*np.exp(-t*17)))
def hat(tau=.028, top=9500, d=.3):
    t = T(d); m = sum(np.sign(sin(f, t)) for f in (3170, 4210, 5330, 6470, 7510))*.12
    return fade(norm(bp(nz(t)+m, 5200, top)*np.exp(-t/tau)))
def ride(d=.8):
    t = T(d); m = sum(sin(f, t)*g for f, g in ((2410, .5), (3530, .6), (4870, .5), (6230, .4), (7390, .3)))
    return fade(norm(m*np.exp(-t*5)*.5 + bp(nz(t), 4000, 9000)*np.exp(-t*60)*.7 + bp(nz(t), 3500, 9000)*np.exp(-t*6)*.14), 80)
def shaker(d=.12):
    t = T(d); return fade(norm(bp(nz(t), 4500, 9000)*np.minimum(1, t/.025)*np.exp(-t*34)))
def tom(hz=96, d=.4):
    t = T(d); return fade(norm(np.tanh(1.4*sin(hz*(1+.35*np.exp(-t*22)), t)*np.exp(-t*9)) + flt(nz(t), 1500)*np.exp(-t*120)*.25))
def conga(hz=210, d=.3):
    t = T(d); return fade(norm(sin(hz*(1+.12*np.exp(-t*50)), t)*np.exp(-t*15) + bp(nz(t), 900, 3500)*np.exp(-t*110)*.4))
# ---- the breaks. X loud, x, o soft, . (a ghost). sw: how late the even sixteenths are. Written round: every tail that passes the end is at the beginning
V = {"X": 1.0, "x": .75, "o": .4, ".": .17}
def loop(name, bpm, steps, sw, tracks, rm, bus, tone, sr, grit=12):
    n = int(round(steps*SR*15/bpm)); six = n/steps; mix = np.zeros(n); lz = {}
    for snd, pat, g, late in tracks:
        one = snd()
        for i in range(steps):
            c = pat[i % len(pat)]
            if c == "-": continue
            x = one*V[c]*g
            at = int(i*six + (sw*six if i & 1 else 0) + late*.25*SR)
            np.add.at(mix, (at+np.arange(len(x))) % n, x)
    w = np.concatenate([mix]*3); w = room(w, rm[0]*.45, rm[1], rm[2]*.55); w = squash(sampler(norm(w), 16000, grit)); w = np.tanh(w*bus*1.7)/np.tanh(bus*1.7); w = norm(flt(w, tone, "low", 1))[n:2*n]
    k = save(f"loops/{name}_{bpm}.wav", np.roll(w, 60), sr); print("%-10s %3d bpm %2d steps %6d samples %5.2f s" % (name, bpm, steps, k, k/sr))
def loops():
    K, S, H = (lambda: kick(52, .105, .6)), (lambda: snare()), (lambda: hat(.030))
    OH = lambda: hat(.12, 9000, .5)
    # two bars at 12.9 kHz, the dull top of an old sampler; one bar at 22 kHz where the top matters
    loop("ollie", 88, 32, .17, [(K, "X------xx-X-----X--x----x-X----x", .95, .003), (S, "----X--.-.--X--.----X--.-.--X-..", .85, .012), (H, "x-o-x-o-x-o-x-o-", .42, .002), (OH, "-"*30+"x-", .3, 0)], (.35, 3500, .30), 1.6, 9000, 12000)
    loop("kickflip", 94, 16, .12, [(lambda: kick(56, .085, .9, 2.4), "X-x----x--X-----", 1, .002), (lambda: snare(205, .04, .8, 7600, .7, .9), "----X--.----X-.-", .9, .008), (lambda: hat(.022), "xoxoxoxoxoxoxoxo", .34, 0)], (.18, 5000, .22), 2.0, 11000, 22050)
    loop("manual", 78, 32, .24, [(lambda: kick(47, .15, .3, 1.7), "X-----x---X----oX-----x--xX-----", 1, .006), (rim, "----X-------X-------X-------X--o", .62, .016), (shaker, "x-ooX-oox-ooX-oo", .30, .004)], (.5, 2600, .35), 1.4, 7000, 11025, 11)
    loop("boardslide", 90, 16, .15, [(lambda: kick(50, .12, .7, 2.6), "X--x--x---X-----", 1, .003), (lambda: norm(snare(170, .06, .8, 5600, d=.26)+.6*clap()), "----X--.-.--X--.", .92, .012), (ride, "x-X-x-X-x-X-x-X-", .22, 0)], (.6, 4000, .42), 2.2, 9500, 22050)
    loop("nollie", 84, 32, .20, [(lambda: kick(49, .12, .4), "X--x------X-----X--x--x---X----x", .95, .004), (brush, "--o-X-o---o-X-o---o-X-o---o-X-oo", .72, .010), (ride, "X--xX-x-X--xX-x-", .20, 0), (lambda: hat(.03, 8000), "----x-------x---", .3, 0)], (.45, 4200, .30), 1.3, 9000, 12000)
    loop("grind", 96, 16, .08, [(lambda: kick(58, .10, 1.0, 3.6), "X-X----X--X--x--", 1, .001), (lambda: snare(190, .055, 1.0, 6800, .8, 1.0), "----X-------X--x", 1, .006), (lambda: hat(.040, 8500), "X-x-X-x-X-x-X-x-", .40, 0)], (.4, 4500, .40), 1.7, 8500, 22050, 10)
    loop("heelflip", 86, 32, .22, [(K, "X----x--x-X-----X----x----X-x---", .95, .004), (lambda: snare(196, .036, .7, 6500, .9, .6), "----X--.--.-X-.-----X--.-.--X---", .82, .013), (H, "x-xox-x-x-xox-xo", .34, .002), (conga, "---o--x----o--o----o--x----o-xo-", .34, .005), (lambda: conga(158), "------o-------x-------o-------x-", .34, .005)], (.4, 3500, .28), 1.6, 8800, 12000)
    loop("fakie", 72, 32, .28, [(lambda: kick(45, .17, .25, 1.6), "X------o--X-----X--------xX-----", 1, .008), (lambda: snare(160, .075, .6, 4200, .7, .2, .34), "--------X-------"+"--------X-----..", .85, .020), (lambda: hat(.022, 7500), "x-o-x-o-x-o-xoo-", .30, .003), (lambda: tom(88), "-"*29+"o-x", .4, 0)], (.8, 2200, .45), 1.3, 6000, 10000, 10)
# ---- the shots: 11025 Hz
def shots():
    def out(n, x, ms=60): save(f"fx/{n}.wav", fade(x, ms), 11025)
    def scr(path, secs):                                                 # a record of a horn and a voice, moved by a hand
        t = T(2.0); src = np.tanh(2*sum(2*((f*t) % 1)-1 for f in (233, 294, 349))/3)*.6 + bp(nz(t), 500, 3800)*.5
        q = T(secs); p = np.interp(q, *zip(*path))*SR; v = np.abs(np.gradient(p)); x = np.interp(p, np.arange(len(src)), src)
        return bp(x*np.minimum(1, v*3), 250, 4800)
    out("scratch", scr([(0, .1), (.10, .34), (.2, .1), (.27, .28), (.34, .1), (.5, .6)], .5), 30)
    out("chirp", scr([(0, .1), (.07, .3), (.12, .3), (.19, .1), (.26, .1), (.32, .3), (.38, .1), (.44, .32), (.5, .1), (.7, .7)], .7), 30)
    t = T(1.6); n = flt(nz(t), 3000)*.05*np.minimum(1, t/.3); i = R.integers(0, len(t), 60); c = np.zeros(len(t)); c[i] = R.standard_normal(60)
    out("needle", n + bp(c, 700, 4800)*3 + np.exp(-t*22)*sin(70, t)*.9 + bp(nz(t), 300, 3000)*np.exp(-t*30)*.5, 200)
    t = T(1.3); v = np.interp(t, [0, .15, 1.0, 1.3], [.2, 1, 3.2, .1]); ph = np.cumsum(v)/SR
    out("rewind", bp(np.tanh(sum(2*((f*ph) % 1)-1 for f in (311, 415, 523)))*(.6+.4*np.sin(2*np.pi*ph*7)), 300, 4500))
    t = T(1.7); r = bp(nz(t), 180, 1700)*(.55+.45*np.sign(np.sin(2*np.pi*11*t))*np.exp(-((t*11) % 1)*3)); out("wheels", (r+.4*flt(nz(t), 160))*np.sin(np.pi*t/1.7)**.7, 200)
    t = T(.9); pop = lambda a, h, g: np.where(t >= a, (sin(h, t-a)+bp(nz(t), 600, 4500)*.9)*np.exp(-np.maximum(t-a, 0)*55), 0)*g; out("pop", room(pop(0, 330, 1)+pop(.36, 190, .8)+pop(.385, 240, .7)+bp(nz(t), 200, 1500)*np.where(t > .4, .12, 0), .5, 3500, .3))
    t = T(1.5); g = np.zeros(len(t))
    for a in np.arange(.02, .62, .115): k = t >= a; g[k] += (np.sin(2*np.pi*2900*t[k])+.6*np.sin(2*np.pi*4300*t[k]))*np.exp(-(t[k]-a)*90)
    out("spray", g*.5 + bp(nz(t), 2400, 5200)*np.where(t > .72, np.minimum(1, (t-.72)/.03), 0)*np.where(t > 1.35, np.exp(-(t-1.35)*30), 1)*.7)
    t = T(2.0); c = np.zeros(len(t)); i = R.integers(0, len(t), 900); c[i] = R.standard_normal(900); out("fuse", (bp(nz(t), 2200, 5200)*.35+bp(c, 1200, 5000)*2.2)*np.linspace(.35, 1, len(t)), 20)
    t = T(2.4); out("boom", np.tanh(3*(sin(34+70*np.exp(-t*7), t)*np.exp(-t*1.9) + flt(nz(t), 900)*np.exp(-t*3.2)*2.2 + bp(nz(t), 500, 4000)*np.exp(-t*14))), 400)
    t = T(2.0); out("subdrop", np.tanh(1.6*sin(28+95*np.exp(-t*2.4), t)*np.exp(-t*1.1)), 300)
    t = T(2.4); x = np.zeros(len(t))
    for a, f in ((0, 1175), (.09, 1397), (.18, 1760), (.27, 2093), (.4, 2637)): k = t >= a; x[k] += (np.sin(2*np.pi*f*t[k])+.25*np.sin(2*np.pi*f*2.76*t[k])*np.exp(-(t[k]-a)*9))*np.exp(-(t[k]-a)*3)
    out("chimes", room(x, 1.2, 4500, .5), 300)
    t = T(.95); save("fx/crash.wav", fade(norm((bp(nz(t), 2800, 9500)+.3*sum(np.sign(sin(f, t)) for f in (2630, 3790, 5210)))*np.exp(-t*4.2)), 350), 22050, .95)
# ---- the kits: DUST soft and dull, BOOM hard
def drums():
    def out(n, x, secs, ms=30): save(f"drums/{n}.wav", fade(x[:int(secs*SR)], ms), 22050, .95)
    out("dust_snare", squash(sampler(flt(snare(168, .055, .7, 5200, .95, .6), 5600), 11000, 9)), .22); out("dust_rim", flt(rim(), 5000), .09, 10); out("dust_hat", sampler(hat(.07, 7600, .36), 16000, 8), .36, 60)
    out("dust_shake", shaker(), .12, 10); out("dust_brush", brush(), .24); out("dust_ride", ride(.7), .68, 200)
    out("boom_snare", squash(np.tanh(2.2*room(sampler(snare(196, .05, 1.0, 8200, .9, 1.4), 18000, 10), .16, 5000, .30)), up=.8), .24, 40); out("boom_clap", squash(room(sampler(clap(), 16000, 9), .18, 4500, .3)), .24, 40)
    out("boom_closed", hat(.024, 10000, .1), .08, 15); out("boom_open", hat(.14, 10000, .4), .38, 100); out("boom_conga", conga(196), .28)
if __name__ == "__main__":
    for w in sys.argv[2:] or ["loops", "shots", "drums"]: globals()[w]()
