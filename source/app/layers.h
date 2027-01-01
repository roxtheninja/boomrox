/* SPDX-License-Identifier: MPL-2.0 */
/* BOOMROX's LAYERS: four textures that play by themselves under the rest, each with a level, a mute and seven knobs of its own. They follow the kick, and are
 * silent when the song is.
 *   VINYL   dust: clicks and pops when they please, the hiss of the groove and the low turn of the plate, once every 1.8 s
 *   TAPE    hiss, the hum of the motor, and a WOW that PADS feel too
 *   RAIN    on the street and, drop by drop, on something that rings
 *   STREET  the cars of an avenue far away, that come and go
 * Looked at every LY_CTL samples; between two looks everything goes in straight lines, and a layer at 0 costs nothing. */
enum { LY_VINYL, LY_TAPE, LY_RAIN, LY_STREET, NLY };
#define LY_CTL 32
static volatile uint8_t ly_v[NLY], ly_mute, ly_vol = 70;       /* the levels; a bit a layer: silent; the mixer's level of the four together */
enum { LP_A, LP_B, LP_C, LP_REV, LP_ECHO, LP_PAN, LP_PUMP, NLP };       /* VINYL: TONE DUST TURN; TAPE: TONE HUM WOW; RAIN: TONE DROPS SIZE; STREET: TONE WIDTH TRAFFIC */
static const uint8_t LY_DEF[NLY][NLP] = {{50, 50, 50, 0, 0, 50, 30}, {50, 30, 30, 0, 0, 50, 30}, {50, 50, 50, 30, 0, 50, 20}, {50, 50, 50, 40, 0, 50, 20}};
static volatile uint8_t ly_p[NLY][NLP];
static void ly_reset(int i) { for (int k = 0; k < NLP; k++) ly_p[i][k] = LY_DEF[i][k]; }
static void ly_init(void) { for (int i = 0; i < NLY; i++) { ly_v[i] = 0; ly_reset(i); } ly_mute = 0; ly_vol = 70; }
static struct {
    float g[NLY], dg[NLY], lv[NLY];              /* the gains, on their way; as they are asked for, gliding */
    float pop, dust, turn, th, th2, gv, hum, dr, da, dk, size, c0, c1, c2, q, car, to, mk;       /* the click now, how often, the plate; the tape; the drop; the filters; the cars */
    float v1, v2, vb, n1l, n1r, t1l, t1r, w1l, w1r, b1l, b2l, b1r, b2r, f, df;
    uint32_t rs, r2, hp, hq, dp, dq, seen;
    float pl[NLY], pr[NLY], rv[NLY], ec[NLY];    /* where each stands, and what it sends to the reverb and the echo */
    float wet, arv, aec;                         /* how much of the channel's effects is on; what the four send, on the whole */
    uint8_t on, busy;
} ly = {.seen = ~0u, .rs = 0x1986u, .r2 = 0x5EEDu, .q = 0.8f, .mk = 1.0f};
static volatile float ly_wow;                    /* TAPE's WOW, as PADS hear it: a factor's distance from 1 */
static inline __attribute__((always_inline)) uint32_t ly_hash(uint32_t h) { h ^= h >> 15; h *= 0x2C1B3C6Du; h ^= h >> 12; h *= 0x297A2D39u; return h ^ h >> 15; }
static uint32_t ly_inc(float note) { return (uint32_t)(440.0f * PLAT_FAR(fm_exp2f)((note - 69.0f) * (1.0f / 12.0f)) / SR * 4294967296.0f); }
static PLAT_RAM_CODE float ly_x(int i, int k, float by) { return fm_exp2f((float)((int)ly_p[i][k] - 50) * by); }       /* a knob as a factor: 1 in the middle */
static inline __attribute__((always_inline)) float ly_now(int i) { static const float K[NLY] = {5.0f, 12.0f, 9.0f, 5.0f}; return fm_sqrtf(fm_clampf(ly.g[i] * K[i], 0.0f, 1.0f)); }       /* how loud it is at the moment, 0..1: for the screen */
static PLAT_RAM_CODE void ly_look(float spb)
{
    const int run = st.playing && guard < 2 && !(lv_mute >> LM_LAY & 1u);
    int any = 0;
    for (int i = 0; i < NLY; i++) {
        const float to = run && !(ly_mute >> i & 1u) ? (float)ly_v[i] * (float)ly_vol * (0.01f / 70.0f) : 0.0f;
        ly.lv[i] += (to - ly.lv[i]) * 0.03f;
        if (ly.lv[i] < 0.0005f && to == 0.0f) ly.lv[i] = 0.0f;
        any |= ly.lv[i] > 0.0f;
        const float pan = (float)((int)ly_p[i][LP_PAN] - 50) * 0.02f, base = 0.014f;
        const float to4[4] = {pan < 0.0f ? 1.0f : 1.0f - pan, pan > 0.0f ? 1.0f : 1.0f + pan, (float)ly_p[i][LP_REV] * base, (float)ly_p[i][LP_ECHO] * 0.02f};
        ly.pl[i] += (to4[0] - ly.pl[i]) * 0.05f; ly.pr[i] += (to4[1] - ly.pr[i]) * 0.05f; ly.rv[i] += (to4[2] - ly.rv[i]) * 0.05f; ly.ec[i] += (to4[3] - ly.ec[i]) * 0.05f;
    }
    ly.on = (uint8_t)any;
    {
        float s = 1e-6f, rv = 0.0f, ec = 0.0f;
        for (int i = 0; i < NLY; i++) { s += ly.lv[i]; rv += ly.lv[i] * ly.rv[i]; ec += ly.lv[i] * ly.ec[i]; }
        ly.arv = rv / s; ly.aec = ec / s;
        const int flat = st.djf[T_LAY] == 50 && eq_v[T_LAY][0] == 50 && eq_v[T_LAY][1] == 50 && eq_v[T_LAY][2] == 50;
        const float to = flat ? fm_clampf(fx_act[T_LAY], 0.0f, 1.0f) : 1.0f;
        ly.wet += (to - ly.wet) * 0.05f;
        if (to == 0.0f && ly.wet < 0.001f) ly.wet = 0.0f;
    }
    if (!any) { for (int i = 0; i < NLY; i++) ly.g[i] = ly.dg[i] = 0.0f; ly.seen = ~0u; ly_wow = 0.0f; return; }
    (void)spb;
    const float c = (float)LY_CTL / SR;
    /* the plate turns 33 and a third times a minute; the tape's motor slips slower than that, and a little faster */
    ly.turn = FRAC(ly.turn + c * 0.5556f); ly.th = FRAC(ly.th + c * 0.41f);
    ly.hum = FRAC(ly.hum + c * 2.7f);
    const float wow = (float)ly_p[LY_TAPE][LP_C] * 0.01f * ly_now(LY_TAPE);
    ly_wow = wow * wow * (0.0085f * fm_sin_turns(ly.th) + 0.0016f * fm_sin_turns(ly.hum));
    ly.dust = fm_exp2f(((float)ly_p[LY_VINYL][LP_B] - 50.0f) * 0.07f) * 14.0f / SR;      /* clicks a sample */
    ly.th2 = (float)ly_p[LY_TAPE][LP_B] * 0.006f;
    ly.gv = 0.6f + 0.4f * fm_sin_turns(ly.turn) * (float)ly_p[LY_VINYL][LP_C] * 0.02f;
    ly.c0 = fm_clampf(0.42f * ly_x(LY_VINYL, LP_A, 0.04f), 0.06f, 0.95f); ly.c1 = fm_clampf(0.30f * ly_x(LY_TAPE, LP_A, 0.045f), 0.04f, 0.95f); ly.c2 = fm_clampf(0.34f * ly_x(LY_RAIN, LP_A, 0.045f), 0.04f, 0.95f);
    ly.hq = (uint32_t)(100.0f / SR * 4294967296.0f);
    ly.da *= ly.dk;
    if (ly.da < 0.02f) {                     /* the next drop, when it pleases */
        ly.da = 0.0f; ly.r2 = ly_hash(ly.r2 + 77u);
        const float u = (float)(ly.r2 & 0xFFFFu) * (1.0f / 65536.0f), many = fm_exp2f(((float)ly_p[LY_RAIN][LP_B] - 50.0f) * 0.07f) * 9.0f * c;
        if (u < many) {
            const float big = ly_x(LY_RAIN, LP_C, 0.03f), v = (float)(ly.r2 >> 16 & 255u) * (1.0f / 255.0f), hz = fm_clampf((900.0f + 1900.0f * v) / big, 200.0f, 7000.0f);
            ly.dq = (uint32_t)(hz / SR * 4294967296.0f); ly.dp = 0; ly.da = 0.35f + 0.65f * (float)(ly.r2 >> 24) * (1.0f / 255.0f);
            ly.dk = fm_expf(-c / (0.012f * big));
        }
    }
    {                                        /* the cars: each comes in a few seconds, passes and goes */
        ly.car += (ly.to - ly.car) * 0.9f * c;
        ly.seen++;
        if (!(ly.seen & 1023u)) { ly.r2 = ly_hash(ly.r2 + 5u); ly.to = (float)(ly.r2 & 255u) * (1.0f / 255.0f) < 0.15f + 0.007f * (float)ly_p[LY_STREET][LP_C] ? 1.0f : 0.12f; }      /* a throw every second and a half */
    }
    const float cut = fm_clampf((0.045f + 0.075f * ly.car) * ly_x(LY_STREET, LP_A, 0.045f), 0.012f, 0.8f);
    ly.q = fm_clampf(0.9f * ly_x(LY_STREET, LP_B, 0.03f), 0.25f, 1.6f); ly.mk = fm_sqrtf(1.0f / (cut * ly.q));
    ly.df = (cut - ly.f) * (0.05f / (float)LY_CTL);
    float duck[NLY];                             /* PUMP: how far each gives way to the kick */
    for (int i = 0; i < NLY; i++) { const float p = (float)ly_p[i][LP_PUMP]; duck[i] = 1.0f - fm_clampf(duck_env * 0.044f * p, 0.0f, p * 0.015f > 0.97f ? 0.97f : p * 0.015f); }
    const float to[NLY] = {duck[0] * 0.32f, duck[1] * 0.11f, duck[2] * 0.11f, (0.35f + 0.65f * ly.car) * duck[3] * ly.mk * 0.055f};
    for (int i = 0; i < NLY; i++) ly.dg[i] = (to[i] * ly.lv[i] - ly.g[i]) * (0.35f / (float)LY_CTL);
}
/* one sample: o[0], o[1] the sum, o[2], o[3] what of it goes to the reverb, o[4] to the echo. From RAM; it calls nothing */
static PLAT_RAM_CODE void ly_sum(float *o)
{
    float l = 0.0f, r = 0.0f, wl = 0.0f, wr = 0.0f, e = 0.0f;
    ly.rs = ly.rs * 1664525u + 1013904223u;
    const float n0 = (float)(int32_t)ly.rs * (1.0f / 2147483648.0f), n1 = (float)(int32_t)(ly.rs << 13) * (1.0f / 2147483648.0f);
    if (ly.lv[LY_VINYL] > 0.0f) {
        ly.g[LY_VINYL] += ly.dg[LY_VINYL];
        const uint32_t h = (ly.rs ^ ly.rs >> 15) * 0x2C1B3C6Du;
        if ((float)(h >> 8) * (1.0f / 16777216.0f) < ly.dust) { const float a = (float)(h & 255u) * (1.0f / 255.0f); ly.pop = (h & 256u ? 1.0f : -1.0f) * (0.25f + 2.6f * a * a * a * a); }
        const float k = ly.pop + n0 * 0.030f * ly.gv;
        ly.pop *= 0.72f;
        ly.v1 += (k - ly.v1) * ly.c0; ly.v2 += (ly.v1 - ly.v2) * 0.10f;      /* neither the very top nor the lows */
        ly.vb += (n1 - ly.vb) * 0.012f;
        const float s = (ly.v1 - ly.v2 + ly.vb * 0.55f * ly.gv) * ly.g[LY_VINYL], x = s * ly.pl[LY_VINYL], y = s * ly.pr[LY_VINYL];
        l += x; r += y; wl += x * ly.rv[LY_VINYL]; wr += y * ly.rv[LY_VINYL]; e += s * ly.ec[LY_VINYL];
    }
    if (ly.lv[LY_TAPE] > 0.0f) {
        ly.g[LY_TAPE] += ly.dg[LY_TAPE];
        ly.n1l += (n0 - ly.n1l) * ly.c1; ly.n1r += (n1 - ly.n1r) * ly.c1;
        ly.t1l += (ly.n1l - ly.t1l) * 0.06f; ly.t1r += (ly.n1r - ly.t1r) * 0.06f;
        ly.hp += ly.hq;
        const float h = (mt_sin[ly.hp >> 23] + 0.6f * mt_sin[ly.hp >> 22]) * ly.th2;
        const float x = (ly.n1l - ly.t1l + h) * ly.g[LY_TAPE] * ly.pl[LY_TAPE], y = (ly.n1r - ly.t1r + h) * ly.g[LY_TAPE] * ly.pr[LY_TAPE];
        l += x; r += y; wl += x * ly.rv[LY_TAPE]; wr += y * ly.rv[LY_TAPE]; e += (x + y) * 0.5f * ly.ec[LY_TAPE];
    }
    if (ly.lv[LY_RAIN] > 0.0f) {
        ly.g[LY_RAIN] += ly.dg[LY_RAIN];
        ly.w1l += (n0 - ly.w1l) * ly.c2; ly.w1r += (n1 - ly.w1r) * ly.c2;
        ly.dr += (ly.da - ly.dr) * 0.08f; ly.dp += ly.dq;
        const float d = mt_sin[ly.dp >> 22] * ly.dr * 0.7f;
        const float x = (ly.w1l * 0.5f + d) * ly.g[LY_RAIN] * ly.pl[LY_RAIN], y = (ly.w1r * 0.5f + d) * ly.g[LY_RAIN] * ly.pr[LY_RAIN];
        l += x; r += y; wl += x * ly.rv[LY_RAIN]; wr += y * ly.rv[LY_RAIN]; e += (x + y) * 0.5f * ly.ec[LY_RAIN];
    }
    if (ly.lv[LY_STREET] > 0.0f) {
        ly.g[LY_STREET] += ly.dg[LY_STREET]; ly.f += ly.df;
        const float f = ly.f, q = ly.q;
        ly.b2l += f * ly.b1l; ly.b1l += f * (n0 - ly.b2l - q * ly.b1l);
        ly.b2r += f * ly.b1r; ly.b1r += f * (n1 - ly.b2r - q * ly.b1r);
        const float x = ly.b1l * ly.g[LY_STREET] * ly.pl[LY_STREET], y = ly.b1r * ly.g[LY_STREET] * ly.pr[LY_STREET];
        l += x; r += y; wl += x * ly.rv[LY_STREET]; wr += y * ly.rv[LY_STREET]; e += (x + y) * 0.5f * ly.ec[LY_STREET];
    }
    o[0] = l; o[1] = r; o[2] = wl; o[3] = wr; o[4] = e;
}
