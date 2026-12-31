#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0
"""BOOMROX: four kits over the same cloud: two bars alone, then six with the music. usage: real_drums.py LIBRARIES OUTDIR [1-4]"""
from real_beats import *
import real_beats as R
t_ = lambda d: np.arange(int(d*SR))/SR
def thump(f1, f2, bend, dec, d=.6): t = t_(d); return np.sin(2*np.pi*(f2*t+(f1-f2)*bend*(1-np.exp(-t/bend))))*np.exp(-t/dec)*np.minimum(1, t/.0015)
def mix(*L):                              # layers, each (sound, level), all from the same instant
    n = max(len(x) for x, _ in L); return sum(np.pad(norm(x), (0, n-len(x)))*g for x, g in L)
def clap(n, st): return repitch(trim(load(next((VC/"Idiophones/Struck Idiophones/Claps").glob(n+".wav"))), .1), st)
def hit(x, thr, rate, bits, cut, hold, dec, drive=1.8): x = comp(norm(x), thr, 6, .003, .07); x = crush(sat(norm(x), drive), rate, bits); return norm(env(lp(x, cut, 3), hold, dec))
def ring_(st, m={"lofi": 1, "oh": .6, "snaremic": .6}, n="snare_center_vl34"): return repitch(drum(n, m), st)
def shaker(u): return repitch(trim(load(VD/("perc/close/shaker/LShaker_Shake1%s_rr2_Close.wav" % u))), -2)
MIC = {"lofi": 1, "oh": .6}
def gate(x, t60, dark, hold):             # a room that is cut short
    n = int((hold+.05)*SR)+len(x); y = np.pad(x, (0, n)); return env(verb(y, t60, dark, .004), hold, .012)[:n]
def make(k):
    if k == 1:
        kick = hit(mix((hp(drum("kick_snoff_vl4_rr1", {"kickmic": 1, "room": .3}), 70), .8), (thump(150, 54, .022, .10), 1)), .15, 26000, 12, 6000, .07, .05, 2.4)
        s = drum("snare_rimshot_vl12", {"lofi": 1, "oh": .5, "snaremic": .8}); s = mix((repitch(s, -1), 1), (hp(clap("SoloClap_vl3", -2), 500), .45), (thump(260, 185, .01, .05), .5)); s = hit(mix((s, 1), (gate(s, .3, 6000, .07), .35)), .1, 26000, 12, 9000, .085, .03, 2.2)
        hh = hit(repitch(drum("hh_closed_vl3_rr1", MIC), -1), .25, 26000, 12, 9500, .022, .02); op = hit(drum("hh_open_vl3_rr1", MIC), .25, 26000, 12, 9000, .13, .03); gh = hit(repitch(drum("snare_center_vl24", MIC), -1), .3, 26000, 12, 4500, .03, .03)
        H = {"k": (kick, 1), "s": (s, .82), "h": (hh, .22), "o": (op, .2), "g": (gh, .3)}
        P = lambda b: [("k", 0, 1), ("k", 7, .8), ("k", 10, .95)]+[("s", 4, 1), ("s", 12, 1), ("g", 15, .7)]+[("h", q, 1 if q % 4 == 2 else .65) for q in range(0, 16, 2)] if b % 2 == 0 else [("k", 0, 1), ("k", 3, .75), ("k", 10, .95), ("k", 11, .6), ("s", 4, 1), ("s", 12, 1), ("g", 9, .6), ("o", 14, 1)]+[("h", q, 1 if q % 4 == 2 else .65) for q in range(0, 14, 2)]
        bus = lambda x: np.clip(comp(x, .3, 5, .005, .07)*1.8, -.8, .8); return H, P, .17, .010, bus, 9000
    if k == 2:
        M = {"room": 1.2, "oh": .8, "lofi": 1.2}; kick = norm(repitch(mix((drum("kick_snoff_vl4_rr1", {"kickmic": .9, "room": 1.2, "lofi": 2}), 1), (thump(110, 62, .02, .09), .45)), -4)); s = norm(repitch(drum("snare_center_vl34", M), -4)); hh = norm(repitch(drum("hh_34_vl3_rr1", {"oh": 1, "lofi": 1}), -4)); gh = norm(repitch(drum("snare_center_vl24", M), -4)); op = norm(repitch(drum("hh_half_vl3_rr1", {"oh": 1, "lofi": 1}), -4))
        H = {"k": (env(kick, .22, .08), 1), "s": (env(s, .28, .1), .85), "h": (env(hh, .12, .06), .3), "o": (env(op, .25, .08), .32), "g": (env(gh, .1, .05), .32)}
        P = lambda b: [("k", 0, 1), ("k", 2, .7), ("s", 4, 1), ("g", 7, .8), ("g", 9, .7), ("k", 10, 1), ("s", 12, 1), ("g", 15, .6)]+[("h", q, 1 if q % 4 == 0 else .7) for q in range(0, 16, 2)] if b % 2 == 0 else [("k", 0, 1), ("k", 2, .7), ("s", 4, 1), ("g", 7, .8), ("k", 10, 1), ("k", 11, .7), ("s", 13, 1), ("g", 15, .7), ("o", 10, 1)]+[("h", q, .8) for q in range(0, 10, 2)]
        bus = lambda x: sat(crush(comp(x, .1, 12, .0015, .16)*3.2, 18000, 10), 2.2); return H, P, .22, .006, bus, 6000
    if k == 3:
        kick = hit(mix((lp(drum("kick_snoff_vl3_rr1", {"kickmic": 1}), 1500), .7), (thump(105, 48, .03, .17), 1)), .2, 22000, 12, 2200, .16, .07, 2.0)
        s = hit(mix((repitch(drum("snare_crossstick_vl12", {"lofi": 1, "snaremic": .8}), -2), 1), (hp(clap("SoloClap_vl2", -1), 700), .5), (thump(330, 230, .008, .035), .4)), .12, 24000, 12, 7000, .06, .04, 2.0)
        H = {"k": (kick, 1), "s": (s, .7), "d": (hit(shaker("D"), .3, 24000, 12, 7500, .06, .03), .2), "u": (hit(shaker("U"), .3, 24000, 12, 7500, .05, .03), .14), "h": (hit(repitch(drum("hh_pedal_vl3_rr1", MIC), -2), .3, 24000, 12, 7000, .03, .03), .2)}
        P = lambda b: [("k", 0, 1), ("k", 6, .75), ("k", 10 if b % 2 else 9, .9), ("s", 4, 1), ("s", 12, 1), ("h", 2, 1), ("h", 14, 1)]+[("s", 15, .35)]*(b % 2)+[("d" if q % 4 == 0 else "u", q, 1 if q % 4 == 0 else .7) for q in range(16) if q % 4 != 1]
        bus = lambda x: sat(x*.8+comp(x, .06, 10, .002, .10)*1.3, 1.7); return H, P, .24, .012, bus, 7500
    kick = hit(mix((drum("kick_snon_vl4_rr2", {"kickmic": 1, "lofi": 1}), .55), (thump(130, 46, .028, .22), 1)), .2, 22000, 12, 3500, .2, .08, 2.6)
    s = mix((repitch(drum("snare_center_vl34", {"lofi": 1, "oh": .8, "snaremic": .5}), -5), 1), (clap("Clap_rr3", -3), .7), (thump(210, 150, .02, .09), .7)); s = hit(mix((s, 1), (gate(s, .6, 4500, .20), .5)), .08, 22000, 12, 7000, .20, .035, 2.4)
    H = {"k": (kick, 1), "s": (s, .85), "h": (hit(repitch(drum("hh_closed_vl2_rr1", MIC), -3), .3, 22000, 12, 8000, .03, .03), .22), "o": (hit(repitch(drum("hh_half_vl3_rr1", MIC), -3), .3, 22000, 12, 7000, .16, .05), .2)}
    P = lambda b: [("k", 0, 1), ("k", 5 if b % 2 else 3, .7), ("k", 10, .9), ("s", 4, 1), ("s", 12, 1)]+[("o", 14, .9)]*(b % 2)+[("h", q, v) for q, v in ((0, .7), (2, 1), (3, .5), (6, 1), (8, .7), (10, 1), (11, .5), (14, 1-(b % 2)))]
    return H, P, .28, .016, lambda x: np.clip(comp(x, .25, 6, .008, .12)*1.7, -.75, .75), 7000
def cloud(dr):                            # three parts of the cloud, one of the tape; the drums keep their own top
    gt = chords("guitar", lambda b: [(0, 3, .7, (0,)), (3, 3, .5, (2,)), (6, 4, .6, (3,)), (10, 5, .55, (4,))] if b % 2 == 0 else [(0, 4, .7, (1,)), (6, 6, .55, (4,)), (12, 4, .4, (3,))], 0, .5); d = np.zeros(N); [put(d, lp(gt, 2200-400*q), 3*ST*q, .42**q) for q in range(1, 5)]
    ep = chords("wurli", lambda b: [(0, 9, .8, (0, 2, 3, 4))] if b % 2 == 0 else [(4, 8, .6, (1, 3, 4))])
    mu = rms(pads(5, 1300, .2), -20)+rms(lp(gt+d, 2800)+verb(gt, 2.2, 2600)*.5, -26.5)+rms(lp(ep, 2400)+verb(ep, 1.6, 2500)*.4, -27); mu = hp(mu+verb(mu, 2.6, 2000)*.3, 130)
    ba = rms(lp(bassline("bass", lambda b: [(0, 0, 8), (10, 0, 4)] if b % 2 == 0 else [(0, 0, 8), (9, 7, 2), (12, 12, 3)], .3), 800), -23)+rms(lp(bassline("sub", lambda b: [(0, 0, 8), (10, 0, 4)] if b % 2 == 0 else [(0, 0, 8), (9, 7, 2), (12, 12, 3)], .3), 300), -24)
    vo = rms(lp(sung(0, [(3, 4, voice("deanna_bovee", *phrases("deanna_bovee")[2], -3), 1), (6, 8, voice("alana_jordan", *phrases("alana_jordan")[0], -4), .9)]), 2400), -27); vo = vo+verb(vo, 2.6, 2200)*1.1
    k = lp(dr, 150); mu = comp(mu, .04, 2.2, .004, .18, key=k); ba = comp(ba, .06, 2.0, .003, .10, key=k); return lp(wow(mu+vo, .0015, .00012), 4600, 2)+ba
def kitmix(k):
    H, P, swing, late, bus, cut = make(k); dr = np.zeros(N); g = np.random.default_rng(3)
    for b in range(BARS):
        for n, st, v in P(b): put(dr, H[n][0], at(b, st, swing, late if n == "s" else 0 if n == "k" else g.normal(0, .003)), H[n][1]*v*g.uniform(.95, 1.03))
    dr = lp(bus(dr), cut, 2); return rms(dr, -16.5)
NAMES = {1: "1-apretada", 2: "2-disco-viejo", 3: "3-rim-y-shaker", 4: "4-caja-gorda"}
if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for k in ([int(sys.argv[3])] if len(sys.argv) > 3 else NAMES):
        dr = kitmix(k); mu = cloud(dr); i = int(2*16*ST*SR); f = int(.03*SR); mu[:i-f] = 0; mu[i-f:i] *= np.linspace(0, 1, f)       # two bars alone
        x = dr+mu+crackle(N, 7, .0016)+lp(hp(rng.standard_normal(N), 900), 4500)*.004; x = sat(comp(x, .4, 2, .015, .15)*1.2, 1.5); save(NAMES[k]+".wav", x)
        c = lambda y: 20*np.log10(np.abs(y).max()/np.sqrt((y**2).mean())); print("   drums alone: crest %.1f dB" % c(dr[:i]))
