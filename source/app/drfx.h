/* SPDX-License-Identifier: GPL-3.0-only */
/* BOOMROX: what the drums go through, all of them together, whatever the kit. One at a time; to change it takes ten milliseconds and is not heard as a click.
 *   KNOCK    what is behind comes up between two hits, a round bottom, and the blow in front
 *   TAPE     pushed into the tape: round, a little duller, glued
 *   SAMPLER  twelve bits at eleven kilohertz and a hot input, as the old boxes did it
 *   ROOM     a small wooden room with a compressor on its microphones */
enum { DF_CLEAN, DF_KNOCK, DF_TAPE, DF_SAMPLER, DF_ROOM, NDF };
static const char *const DFN[NDF] = {"CLEAN", "KNOCK", "TAPE", "SAMPLER", "ROOM"};
static volatile uint8_t dr_fx;
#define DF_A 523
#define DF_B 709
static int16_t df_a[DF_A] PLAT_POOL, df_b[DF_B] PLAT_POOL;
static PLAT_RAM_CODE inline float df_soft(float x) { x = x > 3.0f ? 3.0f : x < -3.0f ? -3.0f : x; const float q = x * x; return x * (27.0f + q) / (27.0f + 9.0f * q); }
static PLAT_RAM_CODE void dr_press(float *l, float *r)
{
    static uint8_t now;
    static float w, lo, lo2, fast, slow, env, g = 1.0f, zl, zr, hl, hr, da, db;
    static uint32_t n, ia, ib;
    const uint8_t want = dr_fx;
    if (!now && !want) return;
    if (want != now) {
        w -= 0.0045f;
        if (w <= 0.0f) {
            w = 0.0f; now = want; lo = lo2 = fast = slow = env = zl = zr = hl = hr = da = db = 0.0f; g = 1.0f;
            if (now == DF_ROOM) { for (int i = 0; i < DF_A; i++) df_a[i] = 0; for (int i = 0; i < DF_B; i++) df_b[i] = 0; }
            if (!now) return;
        }
    } else if (w < 1.0f) w = w + 0.0045f > 1.0f ? 1.0f : w + 0.0045f;
    const float x = *l, y = *r, m = 0.5f * (x + y), a = fm_fabsf(m);
    float p = x, q = y;
    if (now == DF_KNOCK) {
        lo = flush(lo + (m - lo) * 0.030f); lo2 = flush(lo2 + (lo - lo2) * 0.030f);      /* under 105 Hz */
        fast = flush(fast + (a - fast) * (a > fast ? 0.25f : 0.003f)); slow = flush(slow + (a - slow) * (a > slow ? 0.006f : 0.0012f));
        if (!(n++ & 7u)) g += (0.60f / (fast + 0.035f) - g) * 0.35f;      /* the quiet things, brought up */
        const float hit = fast > slow ? (fast - slow) / (fast + 0.01f) : 0.0f, t = 0.85f + 0.75f * hit;
        p = x * t + 0.085f * df_soft((x - lo * 0.7f) * g) + lo2 * 0.5f;
        q = y * t + 0.085f * df_soft((y - lo * 0.7f) * g) + lo2 * 0.5f;
        p = 0.30f * df_soft(p * 3.4f); q = 0.30f * df_soft(q * 3.4f);
    } else if (now == DF_TAPE) {
        env = flush(env + (a - env) * (a > env ? 0.03f : 0.0006f));
        if (!(n++ & 7u)) g += (0.16f / (env + 0.07f) - g) * 0.08f;       /* slow, as a fader under a hand */
        lo = flush(lo + (m - lo) * 0.045f);
        const float k = 5.0f * g;
        zl = flush(zl + (df_soft((x + lo * 0.3f) * k) - zl) * 0.55f); zr = flush(zr + (df_soft((y + lo * 0.3f) * k) - zr) * 0.55f);
        p = zl * 0.235f; q = zr * 0.235f;
    } else if (now == DF_SAMPLER) {
        if (!(n++ & 1u)) { hl = (float)(int32_t)(df_soft(x * 7.0f) * 180.0f) * (1.0f / 180.0f); hr = (float)(int32_t)(df_soft(y * 7.0f) * 180.0f) * (1.0f / 180.0f); }
        zl = flush(zl + (hl - zl) * 0.80f); zr = flush(zr + (hr - zr) * 0.80f);
        p = zl * 0.20f; q = zr * 0.20f;
    } else if (now == DF_ROOM) {             /* two walls, each answering the other; the kick's lows stay out */
        lo = flush(lo + (m - lo) * 0.045f);
        const float in = m - lo, oa = (float)df_a[ia] * (1.0f / 16384.0f), ob = (float)df_b[ib] * (1.0f / 16384.0f);
        da = flush(da + (oa - da) * 0.62f); db = flush(db + (ob - db) * 0.52f);
        df_a[ia] = (int16_t)(fm_clampf(in * 1.6f + db * 0.62f, -1.9f, 1.9f) * 16384.0f);
        df_b[ib] = (int16_t)(fm_clampf(in * 1.6f - da * 0.62f, -1.9f, 1.9f) * 16384.0f);
        if (++ia >= DF_A) ia = 0;
        if (++ib >= DF_B) ib = 0;
        const float rm = fm_fabsf(da) + fm_fabsf(db);
        env = flush(env + (rm - env) * (rm > env ? 0.01f : 0.0006f));
        if (!(n++ & 7u)) g += (0.17f / (env + 0.07f) - g) * 0.1f;
        const float c = 1.25f * g;
        p = x * 1.06f + (da + 0.35f * db) * c; q = y * 1.06f + (db + 0.35f * da) * c;
    }
    *l = x + (p - x) * w; *r = y + (q - y) * w;
}
