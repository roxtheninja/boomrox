#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0
"""BOOMROX: the same eight bars in three directions, from open recordings (see samples/CREDITS.md), to choose the sound by ear.
usage: real_beats.py LIBRARIES OUTDIR (needs numpy, scipy, ffmpeg)"""
import re, sys, subprocess, pathlib, functools
import numpy as np
from scipy import signal as S
LIB = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2]); SR = 44100
rng = np.random.default_rng(7)
VD, WU, MB, VC, VZ = LIB/"sfzinstruments/virtuosity_drums/Samples", LIB/"sfzinstruments/gregsullivan.e-pianos/Wurlitzer EP200/Samples", LIB/"sfzinstruments/karoryfer.meatbass/Samples/pizz", LIB/"sgossner/vcsl", LIB/"owentyme/voice-zero/voices"
@functools.lru_cache(None)
def load(p):
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(b, np.float32).astype(float)
def lp(x, f, n=2): return S.sosfilt(S.butter(n, f, "low", fs=SR, output="sos"), x)
def hp(x, f, n=2): return S.sosfilt(S.butter(n, f, "high", fs=SR, output="sos"), x)
def bell(x, f, db, q=1.0):
    a = 10**(db/40); w = 2*np.pi*f/SR; al = np.sin(w)/(2*q); c = -2*np.cos(w)
    return S.lfilter(np.array([1+al*a, c, 1-al*a])/(1+al/a), np.array([1+al/a, c, 1-al/a])/(1+al/a), x)
def trim(x, thr=.02):
    i = np.argmax(np.abs(x) > thr*np.abs(x).max()); return x[max(0, i-20):]
def repitch(x, st):                       # a sampler's: faster is higher
    r = 2**(st/12); n = int(len(x)/r); return np.interp(np.arange(n)*r, np.arange(len(x)), x)
def env(x, hold, dec):
    t = np.arange(len(x))/SR; return x*np.where(t < hold, 1, np.exp(-(t-hold)/dec))
def comp(x, thr, ratio, att, rel, key=None):
    e = np.abs(key if key is not None else x); a, r = np.exp(-1/(att*SR/16)), np.exp(-1/(rel*SR/16)); n = len(e)//16+1
    k = np.pad(e, (0, n*16-len(e))).reshape(n, 16).max(1); g = np.empty(n); s = 0.
    for i, v in enumerate(k): s = v+(s-v)*(a if v > s else r); g[i] = min(1., (max(s, 1e-9)/thr)**(1/ratio-1)) if s > thr else 1.
    return x*np.interp(np.arange(len(x)), np.arange(n)*16, g)
def crush(x, rate, bits):                 # an old sampler: held steps, few bits
    k = np.floor(np.arange(len(x))*rate/SR)*SR/rate; y = np.interp(k, np.arange(len(x)), x); q = 2**(bits-1); return np.round(y*q)/q
def sat(x, d): return np.tanh(x*d)/np.tanh(d)
def norm(x, p=1.): return x*p/np.abs(x).max()
def f0(x, lo=35, hi=1200):
    x = x[int(.12*SR):int(.12*SR)+16384]*np.hanning(16384); c = np.fft.irfft(np.abs(np.fft.rfft(x, 65536))**2)[:SR//lo]; a = SR//hi
    n = np.arange(len(c)); c = c*(1+n/16384); m = c[a:].max(); i = a+np.argmax(c[a:] > .9*m)
    while i+1 < len(c) and c[i+1] > c[i]: i += 1
    return SR/i
hz2m = lambda f: 69+12*np.log2(f/440)
@functools.lru_cache(None)
def bank(kind):
    P = {"wurli": sorted(WU.glob("*mp.flac")), "bass": sorted(MB.glob("*_vl3_rr1.wav")), "piano": sorted(VC.glob("Chord*/Zithers/Upright Piano, Knight/Sustains/Player_vl1_rr1_*[2-5].wav")),
         "vibes": sorted(VC.glob("Idio*/Struck*/Vibraphone/Soft Mallets/*_v2_*.wav")), "guitar": sorted(VC.glob("Chord*/*/Strumstick/Finger/*vl1_rr*.wav"))}[kind]
    B = []; Q = []
    for p in P:                           # its name gives the note, its sound the octave the library counts from
        x = trim(load(p)); q = re.findall(r"(?:^|_)([a-gA-G])(#|b?)(-?\d)", p.stem)[0]; n = "C D EF G A B".index(q[0].upper())+(q[1] == "#")-(q[1] == "b")+12*int(q[2]); B.append([n, norm(x)]); Q.append(hz2m(f0(x))-n)
    off = 12*round(np.median(Q)/12); cents = [q-off for q in Q]; print(kind, "octave", off, "off by", " ".join("%.1f" % c for c in cents))
    return sorted(((b[0]+off+(c if abs(c) < .6 else 0), b[1]) for b, c in zip(B, cents)), key=lambda b: b[0])
def note(kind, m, dur, rel=.12, vel=1.):
    b = min(bank(kind), key=lambda q: abs(q[0]-m)); x = repitch(b[1], m-b[0]); n = int((dur+rel*3)*SR); x = np.pad(x[:n], (0, max(0, n-len(x)))); return env(x, dur, rel)*vel
def put(buf, x, t, g=1.):
    i = int(t*SR)
    if i < 0 or i >= len(buf): return
    x = x[:len(buf)-i]; buf[i:i+len(x)] += x*g
def drum(name, mics):                     # one hit, its microphones together
    o = 0
    for m, g in mics.items(): x = load(VD/m/name.split("_")[0]/("%s_%s.flac" % (m, name))); o = o+np.pad(x, (0, max(0, 60000-len(x))))[:60000]*g
    return trim(o)
def wow(x, depth, flut):                  # the tape's speed: slow, and trembling
    t = np.arange(len(x))/SR; d = depth*(np.sin(2*np.pi*.55*t)+.5*np.sin(2*np.pi*.23*t+1))+flut*np.sin(2*np.pi*6.3*t+.4*np.sin(2*np.pi*1.1*t)); return np.interp(np.arange(len(x))-(d+2*depth+flut)*SR, np.arange(len(x)), x)
def verb(x, t60, dark, pre=.02):
    n = int(t60*SR); h = rng.standard_normal(n)*np.exp(-6.9*np.arange(n)/n); h = hp(lp(h, dark), 220); h /= np.sqrt((h**2).sum()); return S.fftconvolve(np.pad(x, (int(pre*SR), 0)), h)[:len(x)]
def crackle(n, dens, hiss):
    o = lp(rng.standard_normal(n), 6500)*hiss; k = rng.random(n) < dens/SR; o += lp(hp(k*rng.standard_normal(n)*rng.random(n)**3, 700), 5200)*1.6; return o+lp(rng.standard_normal(n), 70)*hiss*6
BPM = 82; ST = 60/BPM/4; BARS = 8; N = int((BARS*16*ST+1.5)*SR)
def at(bar, st, swing, late=0): return bar*16*ST+st*ST+(ST*swing if st % 2 else 0)+late
CH = [([53, 57, 60, 64, 67], 41), ([52, 55, 59, 62, 67], 40), ([50, 53, 57, 60, 64], 38), ([48, 55, 59, 62, 64], 36)]          # Fmaj9 Em7 Dm9 Cmaj9
def drums(H, swing, pat, late=.012):
    b = {k: np.zeros(N) for k in H}
    for bar in range(BARS):
        for name, st, v in pat(bar):
            put(b[name], H[name], at(bar, st, swing, late if name in ("sn", "rim") else rng.normal(0, .003)), v*rng.uniform(.93, 1.05))
    return b
def pads(voices, cut, trem=0.):
    o = np.zeros(N)
    for bar in range(BARS):
        c, _ = CH[bar % 4]; n = int((16*ST+1.2)*SR); t = np.arange(n)/SR; a = np.minimum(1, t/.5)*np.where(t > 16*ST-.2, np.exp(-(t-16*ST+.2)/.35), 1); x = np.zeros(n)
        for m in c[:voices]+[c[2]+12]:
            f = 440*2**((m-69)/12)
            for d in (-7, 0, 6): p = f*2**(d/1200)*t+rng.random(); x += (2*(p % 1)-1)*.5+np.sin(2*np.pi*p)*.7
        put(o, x*a/8, bar*16*ST)
    t = np.arange(N)/SR; o = lp(o, cut, 4); ch = sum(np.interp(np.arange(N)-(.012+.004*np.sin(2*np.pi*f*t+p))*SR, np.arange(N), o) for f, p in ((.6, 0), (.47, 2), (.71, 4)))/2.2
    return (o*.5+ch*.7)*(1-trem*(.5+.5*np.sin(2*np.pi*t/(ST*4))))
def bassline(kind, pat, dec):
    o = np.zeros(N)
    for bar in range(BARS):
        r = CH[bar % 4][1]
        for st, iv, ln in pat(bar):
            m = r+iv
            if kind == "bass": x = note("bass", m, ln*ST, .06)
            else:
                t = np.arange(int((ln*ST+.2)*SR))/SR; f = 440*2**((m-69)/12); x = (np.sin(2*np.pi*f*t)+.35*np.sin(4*np.pi*f*t)*np.exp(-t/.25)+.12*np.sin(6*np.pi*f*t)*np.exp(-t/.12))*np.minimum(1, t/.006); x = env(x, ln*ST, .04)
            put(o, x, at(bar, st, .16, .006))
    return o
def voice(who, a, b, st):                 # a word or two, the record slowed down
    x = load(VZ/(who+".flac")); x = x[int(a*SR):int(b*SR)]; f = int(.012*SR); x = x.copy(); x[:f] *= np.linspace(0, 1, f); x[-f*3:] *= np.linspace(1, 0, f*3); return norm(hp(repitch(x, st), 220))
def phrases(who):                         # where it speaks, between two silences
    x = load(VZ/(who+".flac")); h = 441; e = np.sqrt(np.convolve(x**2, np.ones(1764)/1764, "same"))[::h]; on = e > .09*e.max(); o = []; i = 0
    while i < len(on):
        if on[i]:
            j = i
            while j < len(on) and on[j:j+9].any(): j += 1
            if .25 < (j-i)*.01 < 1.6: o.append((i*.01-.02, j*.01+.03))
            i = j
        i += 1
    return o
def master(dr, mu, ba, vo, tex, cut, drive, w, fl, duck):
    key = dr; mu = comp(mu, .05, duck, .004, .16, key=lp(key, 160)*1.0) if duck > 1 else mu
    x = dr+wow(mu+vo, w, fl)+ba; x = comp(x, .32, 2.6, .012, .14)*1.35; x = sat(x+tex, drive); x = lp(bell(x, 110, 1.5, .8), cut, 3); return x
def save(name, x):
    x = hp(x, 28); x = x[:N].copy(); f = int(1.2*SR); x[-f:] *= np.linspace(1, 0, f)**2; r = np.sqrt((x**2).mean()); x = x*.15/r; x = np.where(np.abs(x) > .7, np.sign(x)*(.7+.25*np.tanh((np.abs(x)-.7)/.25)), x)
    p = OUT/name; subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", str(p)], input=x.astype(np.float32).tobytes(), check=True)
    f, q = S.welch(x, SR, nperseg=8192); B = lambda a, b: 10*np.log10(q[(f >= a) & (f < b)].sum()/q.sum()); print(name, "peak %.2f" % np.abs(x).max(), "| <120 %.1f  120-500 %.1f  500-2k %.1f  2-5k %.1f  >5k %.1f dB" % tuple(B(*b) for b in ((20, 120), (120, 500), (500, 2000), (2000, 5000), (5000, 20000))))
def lofi_hit(x, st, thr, rate, bits, cut, dec): x = norm(repitch(x, st)); x = comp(x, thr, 5, .002, .08); x = sat(norm(x), 1.8); return norm(env(lp(crush(x, rate, bits), cut, 3), dec[0], dec[1]))
def kit(kind):
    if kind == "tape":
        k = lofi_hit(bell(drum("kick_snoff_vl3_rr1", {"kickmic": 1, "lofi": 1.5, "mid": .5}), 62, 5), -3, .2, 26000, 12, 2600, (.10, .09)); s = lofi_hit(bell(drum("snare_center_vl30", {"lofi": 1, "oh": .5, "snaremic": .3}), 190, 4), -3.5, .15, 22000, 12, 5200, (.10, .07))
        h = lofi_hit(drum("hh_closed_vl2_rr1", {"lofi": 1, "oh": .6}), -2, .3, 22000, 12, 6500, (.03, .035)); g = lofi_hit(drum("snare_center_vl10", {"lofi": 1, "oh": .4}), -3.5, .3, 22000, 12, 3500, (.04, .05)); o = lofi_hit(drum("hh_half_vl3_rr1", {"lofi": 1, "oh": .5}), -2, .3, 22000, 12, 6000, (.09, .08))
    elif kind == "mpc":
        k = lofi_hit(bell(drum("kick_snoff_vl4_rr1", {"kickmic": 1, "lofi": 2, "room": .3}), 70, 6), -1, .1, 26000, 12, 4500, (.09, .06)); s = lofi_hit(bell(drum("snare_rimshot_vl12", {"lofi": 1, "oh": .6, "snaremic": .8, "room": .4}), 210, 5), -2, .08, 26000, 12, 8500, (.12, .05))
        h = lofi_hit(drum("hh_closed_vl3_rr1", {"lofi": 1, "oh": .8}), -3, .2, 26000, 12, 9000, (.03, .03)); g = lofi_hit(drum("snare_center_vl24", {"lofi": 1, "snaremic": .5}), -2, .3, 26000, 12, 4500, (.04, .05)); o = lofi_hit(drum("hh_open_vl3_rr1", {"lofi": 1, "oh": .6}), -3, .2, 26000, 12, 8000, (.14, .06))
    else:
        k = lofi_hit(bell(drum("kick_snoff_vl2_rr1", {"kickmic": 1, "lofi": 1.5}), 55, 6), -4, .25, 20000, 12, 1300, (.12, .10)); s = lofi_hit(drum("snare_crossstick_vl12", {"lofi": 1, "oh": .6, "snaremic": .5}), -4, .2, 20000, 12, 4500, (.05, .06))
        h = lofi_hit(drum("ride_ride_vl2_rr1", {"lofi": 1, "oh": .4}), -4, .4, 20000, 12, 4200, (.05, .09)); g = lofi_hit(drum("snare_center_vl6", {"lofi": 1, "oh": .5}), -4, .4, 20000, 12, 2600, (.05, .05)); o = lofi_hit(drum("hh_pedal_vl3_rr1", {"lofi": 1, "oh": .5}), -3, .4, 20000, 12, 4500, (.05, .05))
    return {"k": k, "sn": s, "h": h, "g": g, "o": o}
def beat(b):
    e = [("k", 0, 1), ("k", 7, .7), ("k", 10, .9), ("sn", 4, 1), ("sn", 12, 1), ("g", 9, .5), ("g", 15, .35)]+[("h", s, .9 if s % 4 == 2 else .6) for s in range(0, 16, 2)]
    if b % 2: e = [q for q in e if q[:2] != ("k", 7)]+[("k", 3, .6), ("o", 14, .7)]
    if b % 4 == 3: e += [("k", 15, .6), ("g", 7, .4)]
    return e
def chords(kind, hits, st=0, rel=.25, strum=.012):
    o = np.zeros(N)
    for bar in range(BARS):
        for s, ln, v, sel in hits(bar):
            for i, m in enumerate([CH[bar % 4][0][j] for j in sel]): put(o, note(kind, m+st, ln*ST, rel, v*(1-.06*i)), at(bar, s, .16, i*strum+rng.uniform(0, .006)))
    return o
def rms(x, db): return x*10**(db/20)/max(1e-9, np.sqrt((x**2).mean()))
def sung(where, seq):
    o = np.zeros(N)
    for bar, st, x, g in seq: put(o, x, at(bar, st, .16), g)
    return o
def mixdown(kindname):
    H = kit(kindname); B = drums(H, {"tape": .2, "mpc": .16, "cloud": .26}[kindname], beat); print(kindname)
    if kindname == "tape":
        dr = comp(B["k"]*.95+B["sn"]*.75+B["g"]*.6+B["h"]*.22+B["o"]*.25, .3, 4, .004, .12); dr = rms(dr+verb(dr, .5, 3000)*.10, -17)
        ep = chords("wurli", lambda b: [(0, 7, .8, (0, 2, 3, 4)), (10, 5, .5, (1, 3, 4))] if b % 2 == 0 else [(0, 10, .8, (0, 1, 3, 4))]); mu = rms(lp(ep, 2600)+verb(ep, 1.6, 2500)*.35, -23)+rms(pads(4, 900), -24)
        ba = rms(lp(bassline("bass", lambda b: [(0, 0, 6), (7, 0, 2), (10, 7, 3), (14, 12, 1.6)] if b % 2 == 0 else [(0, 0, 7), (10, -5 if b % 4 == 1 else 2, 4)], .3), 900), -21)
        V = [voice("dvoice", *phrases("dvoice")[0], -4), voice("bill_mosley", *phrases("bill_mosley")[0], -4)]; vo = rms(lp(sung(0, [(1, 8, V[0], 1), (3, 10, V[1], .9), (5, 8, V[0], 1), (7, 10, V[1], .9)]), 2600), -26); vo = vo+verb(vo, 1.4, 2200)*.7
        return master(dr, mu, ba, vo, crackle(N, 9, .0022), 5200, 1.7, .0011, .00010, 2.2)
    if kindname == "mpc":
        dr = comp(B["k"]*1.0+B["sn"]*.85+B["g"]*.6+B["h"]*.26+B["o"]*.24, .22, 6, .003, .09); dr = rms(crush(sat(dr+verb(dr, .35, 5000)*.08, 1.4), 26000, 12), -15.5)
        src = chords("piano", lambda b: [(0, 8, .8, (0, 1, 2, 3, 4)), (8, 8, .5, (2, 3, 4))], 3, .3)+chords("vibes", lambda b: [(4, 6, .5, (4,)), (11, 5, .45, (3,))], 15, .6)+rms(pads(4, 1500), -27)*3
        src = wow(src+verb(src, 1.2, 3500)*.3, .0009, .0001); src = crush(repitch(np.pad(src, (0, SR)), -3)[:N], 22000, 12); bar = 16*ST*2**(3/12); o = np.zeros(N)       # sampled up a third, slowed down again, and cut
        for b in range(BARS):
            for s, frm, ln in (((0, 0, 6), (6, 0, 2), (8, 8, 5), (13, 4, 3)) if b % 2 == 0 else ((0, 0, 7), (7, 11, 3), (10, 0, 3), (13, 13, 3))):
                a = int((b*bar+frm*bar/16)*SR); x = src[a:a+int(ln*ST*SR*.96)].copy(); q = min(len(x), 220)
                if len(x): x[:q] *= np.linspace(0, 1, q); x[-q:] *= np.linspace(1, 0, q); put(o, x, at(b, s, .16))
        mu = rms(hp(lp(o, 3200), 170), -20)
        ba = rms(sat(bassline("sub", lambda b: [(0, 0, 5), (7, 0, 2), (10, 0, 3), (13, 7, 2)] if b % 2 == 0 else [(0, 0, 6), (7, 12, 1.5), (10, 5, 4)], .3), 1.3), -20.5)
        V = [voice("ben_gr", *phrases("ben_gr")[0], -3), voice("caprisha_page", *phrases("caprisha_page")[0], -5)]; c = V[0][:int(.16*SR)]*np.linspace(1, .2, int(.16*SR)); vo = rms(lp(sung(0, [(1, 12, c, 1), (1, 13, c, .8), (1, 14, V[0], 1), (3, 8, V[1], 1), (5, 12, c, 1), (5, 14, V[0], 1), (7, 8, V[1], 1)]), 3800), -24.5)
        return master(dr, mu, ba, vo+verb(vo, .6, 3000)*.25, crackle(N, 14, .0016), 8200, 2.0, .0005, .00006, 2.0)
    dr = comp(B["k"]*1.0+B["sn"]*.5+B["g"]*.4+B["h"]*.2+B["o"]*.2, .3, 4, .006, .16); dr = rms(dr+verb(dr, .9, 2600)*.18, -19)
    gt = chords("guitar", lambda b: [(0, 3, .7, (0,)), (3, 3, .5, (2,)), (6, 4, .6, (3,)), (10, 5, .55, (4,))] if b % 2 == 0 else [(0, 4, .7, (1,)), (6, 6, .55, (4,)), (12, 4, .4, (3,))], 0, .5); d = np.zeros(N); [put(d, lp(gt, 2200-400*k), 3*ST*k, .42**k) for k in range(1, 5)]
    mu = rms(pads(5, 1150, .22), -19.5)+rms(lp(gt+d, 2600)+verb(gt, 2.2, 2600)*.5, -25); mu = mu+verb(mu, 2.6, 2000)*.35
    ba = rms(lp(bassline("sub", lambda b: [(0, 0, 9), (10, 0, 5)] if b % 2 == 0 else [(0, 0, 11), (12, 7, 3)], .3), 500), -22)
    V = [voice("deanna_bovee", *phrases("deanna_bovee")[2], -3), voice("alana_jordan", *phrases("alana_jordan")[0], -4)]; vo = rms(lp(sung(0, [(1, 4, V[0], 1), (4, 8, V[1], .9), (6, 4, V[0], 1)]), 2400), -26); vo = vo+verb(vo, 2.6, 2200)*1.1
    rain = lp(hp(rng.standard_normal(N), 900), 4500)*.006; return master(dr, mu, ba, vo, crackle(N, 6, .0016)+rain, 4600, 1.5, .0016, .00012, 2.6)
if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for i, (k, n) in enumerate((("tape", "A-cinta.wav"), ("mpc", "B-sampler.wav"), ("cloud", "C-nube.wav"))):
        if len(sys.argv) < 4 or sys.argv[3] == k: save(n, mixdown(k))
