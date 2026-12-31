#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0
"""BOOMROX: four kits over the same cloud: two bars alone, then six with the music. usage: real_drums.py LIBRARIES OUTDIR [1-4, 31-39]"""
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
def rimkit(k):                            # six of the rim and the shaker: another sound, another pattern, another swing
    X = lambda st, m={"lofi": 1, "snaremic": .8}: repitch(drum("snare_crossstick_vl12", m), st)
    def kick(f, dec, cut, hold, knock=.7, st=0, drive=2., n="kick_snoff_vl3_rr1"): return hit(mix((lp(repitch(drum(n, {"kickmic": 1}), st), 2500), knock), (thump(f*2.2, f, .026, dec), 1)), .18, 22000, 12, cut, hold, .06, drive)
    def sh(cut, dec, thr=.3): return hit(shaker("D"), thr, 24000, 12, cut, dec, .03), hit(shaker("U"), thr, 24000, 12, cut, dec*.8, .03)
    if k == 1:                            # dry: nothing rings, the shaker only between the beats
        s = hit(mix((X(1), 1), (thump(420, 300, .006, .02), .5)), .08, 26000, 12, 9000, .035, .02, 2.6); d, u = sh(9000, .035, .15)
        return {"k": (kick(56, .09, 3500, .07, .9, 0, 2.8, "kick_snoff_vl4_rr1"), 1), "s": (s, .8), "d": (d, .3), "u": (u, .25)}, lambda b: [("k", 0, 1), ("k", 7, .75), ("k", 8, .95), ("s", 4, 1), ("s", 12, 1)]+[("u" if q % 8 == 6 else "d", q, 1) for q in (2, 6, 10, 14)]+[("k", 15, .6), ("s", 15, .3)]*(b % 2), .12, .004, lambda x: np.clip(comp(x, .2, 8, .004, .06)*2.0, -.8, .8), 9000
    if k == 2:                            # lazy: a lot of swing, the rim well behind, a long roll of shaker
        s = hit(mix((X(-3), 1), (hp(clap("SoloClap_vl2", -3), 600), .55), (thump(280, 200, .01, .05), .5)), .12, 24000, 12, 6500, .07, .05); d, u = sh(7000, .07)
        return {"k": (kick(50, .15, 2400, .14), 1), "s": (s, .75), "d": (d, .26), "u": (u, .2)}, lambda b: [("k", 0, 1), ("k", 3, .7), ("k", 10, .95), ("s", 4, 1), ("s", 12, 1), ("s", 7, .28)]+[("k", 13, .6), ("s", 9, .25)]*(b % 2)+[("d" if q % 2 == 0 else "u", q, 1.1 if q % 4 == 2 else .75) for q in range(16)], .36, .024, lambda x: sat(x*.8+comp(x, .06, 10, .002, .12)*1.3, 1.8), 7000
    if k == 3:                            # deep: half the time, a rim in a large room, a kick that stays
        s = X(-4); s = hit(mix((s, 1), (thump(260, 170, .012, .08), .6)), .15, 22000, 12, 6000, .08, .06); s = mix((np.pad(s, (0, 30000)), 1), (lp(verb(np.pad(s, (0, 30000)), 1.5, 3200), 3500), .33)); d, u = sh(5500, .09)
        return {"k": (kick(43, .30, 1800, .26, .45), 1), "s": (s, .85), "d": (d, .22), "u": (u, .15)}, lambda b: [("k", 0, 1), ("s", 8, 1), ("k", 11 if b % 2 else 6, .7)]+[("k", 14, .55)]*(b % 2)+[("d" if q % 4 == 0 else "u", q, 1 if q % 4 == 0 else .7) for q in range(0, 16, 2)], .20, .012, lambda x: sat(comp(x, .2, 4, .006, .2)*1.4, 1.5), 6500
    if k == 4:                            # dust: the whole of it through an old record
        M = {"room": 1, "lofi": 1.3, "oh": .6}; s = norm(mix((repitch(drum("snare_crossstick_vl12", {"lofi": 1, "oh": .8, "snaremic": .5}), -4), 1), (repitch(drum("snare_center_vl24", M), -5), .4))); g = norm(repitch(drum("snare_center_vl10", M), -4)); d, u = shaker("D"), shaker("U")
        return {"k": (env(norm(repitch(mix((drum("kick_snoff_vl4_rr1", {"kickmic": 1, "room": 1}), 1), (thump(105, 60, .02, .1), .5)), -4)), .18, .07), 1), "s": (env(s, .14, .06), .8), "g": (env(g, .07, .04), .3), "d": (env(repitch(norm(d), -4), .07, .04), .3), "u": (env(repitch(norm(u), -4), .06, .04), .24)}, lambda b: [("k", 0, 1), ("k", 2, .7), ("s", 4, 1), ("g", 7, 1), ("k", 10, 1), ("s", 12, 1), ("g", 15, .7)]+[("g", 9, .8), ("k", 11, .6)]*(b % 2)+[("d" if q % 4 == 0 else "u", q, 1 if q % 4 != 2 else .7) for q in range(0, 16, 2)], .24, .008, lambda x: sat(crush(comp(x, .1, 12, .0015, .15)*3, 15000, 9), 2.2), 4800
    if k == 5:                            # bossa: the rim walks, the shaker never stops
        s = hit(X(-1), .12, 24000, 12, 7500, .045, .035); d, u = sh(8000, .05)
        return {"k": (kick(52, .13, 2400, .10, .6), 1), "s": (s, .62), "d": (d, .26), "u": (u, .2)}, lambda b: [("k", 0, 1), ("k", 6, .6), ("k", 8, .95), ("k", 14, .6)]+[("s", q, v) for q, v in (((0, .8), (3, .9), (6, 1), (10, .9), (13, 1)) if b % 2 == 0 else ((2, .9), (5, 1), (8, .8), (12, 1), (15, .7)))]+[("d" if q % 4 in (0, 3) else "u", q, 1.1 if q % 4 == 0 else .7) for q in range(16)], .10, .006, lambda x: sat(x*.8+comp(x, .07, 8, .003, .1)*1.1, 1.6), 7500
    if k >= 7:                            # a rim and nothing of the snare: the stick across a drum with its wires off, or across the tom
        O = lambda st, v=9, m={"lofi": 1, "snaremic": .7}: hp(repitch(drum("snareoff_crossstick_vl%d" % v, m), st), 180)
        M = lambda st, m={"lofi": 1, "snaremic": .4, "oh": .3}: repitch(drum("ltom_crossstick_vl9", m), st)
    if k == 7:                            # dry: high wood, short, forward
        s = hit(mix((O(2), 1), (thump(520, 430, .005, .018), .45)), .09, 26000, 12, 8500, .035, .02, 2.2); g = hit(O(2, 7), .2, 26000, 12, 5000, .02, .015); d, u = sh(8000, .045, .2)
        return {"k": (kick(53, .12, 3000, .10, .8, 0, 2.6, "kick_snoff_vl4_rr1"), 1), "s": (s, .82), "g": (g, .3), "d": (d, .26), "u": (u, .19)}, lambda b: [("k", 0, 1), ("k", 7, .7), ("k", 10, .95), ("s", 4, 1), ("s", 12, 1), ("g", 15, .8)]+[("k", 3, .55), ("g", 9, .8)]*(b % 2)+[("d" if q % 4 == 0 else "u", q, 1 if q % 4 != 2 else .8) for q in range(0, 16, 2)]+[("u", 11, .6)], .22, .010, lambda x: np.clip(comp(x, .2, 7, .004, .07)*1.9, -.8, .8), 8000
    if k == 8:                            # fat: the tom's rim, low, a hollow piece of wood, lazy
        s = hit(mix((M(-3), 1), (O(-5), .7), (thump(310, 255, .008, .04), .6)), .10, 23000, 12, 5500, .07, .04, 2.2); g = hit(M(-3), .2, 23000, 12, 3200, .03, .02); d, u = sh(6500, .07)
        return {"k": (kick(47, .19, 2400, .17), 1), "s": (s, .85), "g": (g, .3), "d": (d, .24), "u": (u, .17)}, lambda b: [("k", 0, 1), ("k", 2, .65), ("k", 10, .95), ("s", 4, 1), ("s", 12, 1), ("g", 7, .9)]+[("k", 11, .6), ("g", 14, .7), ("g", 15, 1)]*(b % 2)+[("d" if q % 4 == 0 else "u", q, 1 if q % 4 == 0 else .7) for q in range(16) if q % 4 != 1], .30, .018, lambda x: sat(x*.8+comp(x, .06, 10, .002, .10)*1.3, 1.8), 6500
    if k == 9:                            # room: one click of wood, and a dark room behind it that dies slowly; the shaker sparse
        s = hit(mix((O(-1), 1), (thump(400, 330, .006, .025), .4)), .10, 24000, 12, 7000, .045, .025, 2.); s = np.pad(s, (0, 20000)); s = mix((s, 1), (env(lp(hp(verb(s, .7, 3000, .012), 250), 3000), .12, .09), .30)); g = hit(O(-1, 7), .2, 24000, 12, 4500, .02, .015); d, u = sh(7000, .06)
        return {"k": (kick(50, .16, 2800, .14, .7), 1), "s": (s, .85), "g": (g, .3), "d": (d, .25), "u": (u, .19)}, lambda b: [("k", 0, 1), ("k", 5 if b % 2 else 6, .7), ("k", 8 if b % 2 else 10, .95), ("s", 4, 1), ("s", 12, 1), ("g", 10 if b % 2 else 14, .8)]+[("d" if q % 8 == 2 else "u", q, 1) for q in (2, 6, 10, 14)]+[("u", 15, .6), ("u", 7, .5)], .26, .013, lambda x: sat(comp(x, .14, 7, .004, .10)*1.8, 1.7), 7000
    s = hit(mix((X(-2), .9), (hp(clap("Clap_rr2", -1), 450), .8), (thump(300, 215, .01, .04), .4)), .08, 26000, 12, 7500, .08, .03, 2.4); s = mix((s, 1), (gate(s, .35, 5000, .11), .35)); d, u = sh(8000, .05, .2)      # with a clap, and loud
    return {"k": (kick(48, .17, 3000, .14, .8, 0, 2.6, "kick_snoff_vl4_rr1"), 1), "s": (s, .85), "r": (hit(X(2), .2, 24000, 12, 7000, .03, .02), .32), "d": (d, .28), "u": (u, .2), "h": (hit(repitch(drum("hh_half_vl3_rr1", MIC), -2), .3, 24000, 12, 7000, .10, .04), .2)}, lambda b: [("k", 0, 1), ("k", 5, .7), ("k", 10, .95), ("s", 4, 1), ("s", 12, 1), ("r", 7, 1), ("r", 14, .8)]+[("k", 11, .65), ("h", 14, 1)]*(b % 2)+[("d" if q % 4 == 0 else "u", q, 1 if q % 4 != 1 else .6) for q in range(16) if q % 4 != 3], .26, .014, lambda x: np.clip(comp(x, .2, 8, .004, .09)*2.0, -.78, .78), 8000
def make(k):
    if k > 30: return rimkit(k-30)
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
NAMES = {1: "1-apretada", 2: "2-disco-viejo", 3: "3-rim-y-shaker", 4: "4-caja-gorda", 31: "rim-1-seca", 32: "rim-2-perezosa", 33: "rim-3-honda", 34: "rim-4-polvo", 35: "rim-5-bossa", 36: "rim-6-con-palmas", 37: "rim-7-solo-rim-seco", 38: "rim-8-solo-rim-gordo", 39: "rim-9-solo-rim-con-sala"}
if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for k in ([int(sys.argv[3])] if len(sys.argv) > 3 else NAMES):
        dr = kitmix(k); mu = cloud(dr); i = int(2*16*ST*SR); f = int(.03*SR); mu[:i-f] = 0; mu[i-f:i] *= np.linspace(0, 1, f)       # two bars alone
        x = dr+mu+crackle(N, 7, .0016)+lp(hp(rng.standard_normal(N), 900), 4500)*.004; x = sat(comp(x, .4, 2, .015, .15)*1.2, 1.5); save(NAMES[k]+".wav", x[:int((6*16*ST+1.2)*SR)] if k > 30 else x)
        c = lambda y: 20*np.log10(np.abs(y).max()/np.sqrt((y**2).mean())); print("   drums alone: crest %.1f dB" % c(dr[:i]))
