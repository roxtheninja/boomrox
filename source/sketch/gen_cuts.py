#!/usr/bin/env python3
"""Where the sixteen chops of each loop begin: on its notes, in their order, the most different ones, none in a silence. Prints CUTS for app/tools/samples.py."""
import pathlib, random, wave, numpy as np
R = pathlib.Path(__file__).resolve().parents[1] / "samples/loops"
def feat(x, sr, at, secs=.28):
    n = int(sr * secs); y = np.take(x, range(at, at + n), mode="wrap") * np.hanning(2 * n)[n // 4:n // 4 + n]
    S = np.abs(np.fft.rfft(y, 4 * n)); f = 70 * 2 ** (np.arange(0, 5 * 36) / 36); v = np.sqrt(np.interp(f, np.arange(len(S)) * sr / (4 * n), S)); v -= v.mean()
    return v / (np.linalg.norm(v) + 1e-9)
def onsets(x, sr, loud=.3):
    h, w = sr // 200, 512; n = len(x) // h; X = np.stack([np.abs(np.fft.rfft(np.take(x, range(i * h - w // 2, i * h + w // 2), mode="wrap") * np.hanning(w))) for i in range(n)])
    L = np.log1p(X / X.mean() * 3); d = np.maximum(0, np.roll(L, -1, 0) - np.roll(L, 2, 0)).sum(1); d = np.convolve(np.r_[d[-2:], d, d[:2]], np.ones(3) / 3, "same")[2:-2]
    rms = np.array([np.take(x, range(i * h, i * h + sr // 5), mode="wrap").std() for i in range(n)])
    c = [i for i in range(n) if d[i] == np.take(d, range(i - 8, i + 9), mode="wrap").max() and d[i] > .12 * np.percentile(d, 98) and rms[i] > loud * np.percentile(rms, 80)]
    out = []
    for i in c:                                # its foot: ten milliseconds before the rise, at a crossing of zero
        a = i * h - sr // 100; z = [k for k in range(a - 60, a + 60) if x[k % len(x)] <= 0 < x[(k + 1) % len(x)]]
        out.append((min(z, key=lambda k: abs(k - a)) if z else a, d[i] / np.percentile(d, 98)))
    out = [(max(0, a), min(1.2, s)) for a, s in out]
    return out if out[0][0] < len(x) / 32 or x[:sr // 5].std() < .3 * x.std() else [(0, 1.0)] + out      # the loop's own beginning
def choose(x, sr, loud=.3):                     # loud: how much of the loop's level a note must have
    o = onsets(x, sr, loud); cell = len(x) / 16; F = np.array([feat(x, sr, a) for a, _ in o]); M = F @ F.T; A = np.array([a for a, _ in o]); S = np.array([s for _, s in o]); N = len(o)
    def score(c):
        c = sorted(c); m = M[np.ix_(c, c)]; g = np.diff(A[c]) / cell
        return (2.5 - 3 * A[c[0]] / cell if A[c[0]] < .6 * cell else 0) + (.6 + .5 * S[c]).sum() - 12 * np.maximum(0, np.triu(m, 1) - .86).sum() - 2 * (np.triu(m, 1) > .88).sum() - 1.5 * np.maximum(0, np.diag(m, 1) - .7).sum() - 5 * np.maximum(0, .6 - g).sum()
    best = None; random.seed(1)
    for _ in range(10):
        c = random.sample(range(N), min(12, N)); s = score(c); T = 1.0
        for it in range(3000):
            T *= .998; n = c[:]; u = random.random(); out = [i for i in range(N) if i not in c]
            if u < .3 and len(n) > 6: n.pop(random.randrange(len(n)))
            elif u < .6 and len(n) < 16 and out: n.append(random.choice(out))
            elif out: n[random.randrange(len(n))] = random.choice(out)
            t = score(n)
            if t > s or random.random() < np.exp((t - s) / max(T, 1e-3)): c, s = n, t
        if best is None or s > best[0]: best = (s, sorted(c))
    return N, [int(A[i]) for i in best[1]], M[np.ix_(best[1], best[1])]
if __name__ == "__main__":
    for f in ("piano_83", "guitar_87", "keys_85", "vibes_82", "sax_80", "felt_87", "flute_89", "soul_86"):
        w = wave.open(str(R / (f + ".wav"))); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, w.getnchannels()).mean(1); sr = w.getframerate()
        n, c, M = choose(x, sr, .55 if f[:4] == "soul" else .3); cell = len(x) / 16; G = np.array([feat(x, sr, int(k * cell)) for k in range(16)]); g = G @ G.T
        al = lambda m: [(i + 1, i + 2) for i in range(len(m) - 1) if m[i, i + 1] > .85]; al2 = lambda m: int((np.triu(m, 1) > .9).sum())
        print("# %s: %d notes, %d cuts; neighbours alike: grid %s, cuts %s; pairs alike %d -> %d" % (f, n, len(c), al(g), al(M), al2(g), al2(M)))
        print("   ", c, "# in slices:", [round(a / cell, 2) for a in c])
