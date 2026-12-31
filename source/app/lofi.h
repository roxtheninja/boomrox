/* SPDX-License-Identifier: MPL-2.0 */
/* LOFI: the whole mix goes through an old machine, just before the master's level (ENV, twice). Eight knobs and five machines ready made.
 * WOW and FLUTTER bend the pitch (a short line read at a moving place), CRUSH holds and rounds as an early sampler does, WARM bends
 * the peaks, DULL is a low-pass, AGE lets the tape fade here and there, MONO brings the sides in. All at 0: the sound untouched. */
enum { LO_WOW, LO_CRUSH, LO_WARM, LO_DULL, LO_FLUT, LO_AGE, LO_MONO, NLO };
#define NLOP 5
static const char *const LOPN[NLOP] = {"CLEAN", "CLOUD", "TAPE", "SAMPLER", "WORN"};
static const uint8_t LOP[NLOP][NLO] = {{0, 0, 0, 0, 0, 0, 0}, {25, 0, 30, 8, 12, 8, 10}, {45, 0, 55, 30, 28, 25, 25}, {8, 55, 45, 10, 0, 0, 40}, {70, 30, 60, 50, 45, 60, 60}};
static volatile uint8_t lo_p[NLO];
static void lofi_set(int k) { for (int i = 0; i < NLO; i++) lo_p[i] = LOP[k % NLOP][i]; }

#define LO_N 256u
static float lo_buf[LO_N][2] PLAT_POOL;
static void lofi_run(float *l, float *r)
{
    static float v[NLO], ph[3], d, dd, dip = 1.0f, dipd, dipt = 1.0f, z[2][2], h[2], hc, inc = 1.0f, q = 4096.0f, iq = 1.0f / 4096.0f, fk = 1.0f;
    static uint32_t w, n, on, rs = 0x5EED1234u;
    if (!(n++ & 31u)) {                      /* the hands, and the slow movements: every 1.5 ms, in a straight line between */
        float any = 0.0f;
        for (int i = 0; i < NLO; i++) { v[i] += ((float)lo_p[i] * 0.01f - v[i]) * 0.04f; if (!lo_p[i] && v[i] < 0.002f) v[i] = 0.0f; any += v[i]; }
        on = any > 0.0f;
        if (on) {
            ph[0] = FRAC(ph[0] + 0.55f * 32.0f / SR); ph[1] = FRAC(ph[1] + 0.23f * 32.0f / SR); ph[2] = FRAC(ph[2] + 6.3f * 32.0f / SR);
            const float to = 60.0f * v[LO_WOW] * v[LO_WOW] * (1.5f + fm_sin_turns(ph[0]) + 0.5f * fm_sin_turns(ph[1])) + 3.0f * v[LO_FLUT] * (1.0f + fm_sin_turns(ph[2]));
            dd = (to - d) * (1.0f / 32.0f);
            if (!(n & 2047u)) {              /* eleven times a second: the tape may fade a little */
                rs ^= rs << 13; rs ^= rs >> 17; rs ^= rs << 5;
                dipt = (rs & 7u) < 2u ? 1.0f - 0.55f * v[LO_AGE] * (float)(rs >> 8 & 255u) * (1.0f / 255.0f) : 1.0f;
            }
            dipd = (dipt - dip) * (0.06f / 32.0f);
            inc = 1.0f - 0.78f * v[LO_CRUSH]; if (v[LO_CRUSH] == 0.0f) inc = 1.0f;
            q = fm_exp2f(12.0f - 6.5f * v[LO_CRUSH]); iq = 1.0f / q;
            const float a = 6.2831853f * 20000.0f * fm_exp2f(-4.3f * v[LO_DULL] - 1.6f * v[LO_AGE] * (1.0f - dip)) / SR;
            fk = a / (1.0f + a);
        } else { d = 0.0f; dd = 0.0f; hc = 0.0f; }
    }
    lo_buf[w & (LO_N - 1u)][0] = *l; lo_buf[w & (LO_N - 1u)][1] = *r;
    w++;
    if (!on) return;
    d += dd; dip += dipd;
    const float back = d < 0.0f ? 0.0f : d > (float)(LO_N - 4u) ? (float)(LO_N - 4u) : d;
    const uint32_t i = (uint32_t)back; const float f = back - (float)i;
    const float *const a = lo_buf[(w - 1u - i) & (LO_N - 1u)], *const b = lo_buf[(w - 2u - i) & (LO_N - 1u)];
    float x[2] = {a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f};
    { const float m = 0.5f * (x[0] + x[1]), s = 0.5f * (x[0] - x[1]) * (1.0f - v[LO_MONO]); x[0] = m + s; x[1] = m - s; }
    if (v[LO_CRUSH] > 0.0f) {
        hc += inc;
        if (hc >= 1.0f) { hc -= 1.0f; for (int c = 0; c < 2; c++) h[c] = (float)(int32_t)(x[c] * q + 1024.5f * 64.0f) * iq - 1024.0f * 64.0f * iq; }
        const float m = v[LO_CRUSH] < 0.05f ? v[LO_CRUSH] * 20.0f : 1.0f;
        for (int c = 0; c < 2; c++) x[c] += (h[c] - x[c]) * m;
    }
    const float dr = 2.5f * v[LO_WARM], up = (1.0f + dr) * (1.0f - 0.38f * v[LO_WARM]);
    for (int c = 0; c < 2; c++) {
        float y = x[c] * up / (1.0f + dr * fm_fabsf(x[c])) * dip;
        if (v[LO_DULL] > 0.0f || v[LO_AGE] > 0.0f) { z[c][0] = flush(z[c][0] + (y - z[c][0]) * fk); z[c][1] = flush(z[c][1] + (z[c][0] - z[c][1]) * fk); y = z[c][1]; }
        x[c] = y;
    }
    *l = x[0]; *r = x[1];
}
