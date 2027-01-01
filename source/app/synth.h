/* SPDX-License-Identifier: MPL-2.0 */
/* BOOMROX's PADS: soft ones that swim, two with something struck on top, and a few keys. Some are recordings, a few notes each (samples/tones); the others are ROXTECH's machine of struck FM, a sine bent by two others, with
 * the ratios of real keys: whole numbers, and a hair off them where a sound should swim. A note of a chord is a voice, which only knows whether it is
 * held; what sounds are the hits it strikes, a pool of HIT_N: the cost has a ceiling whatever is played.
 *   LOOSE is how much of a hand there is in it: how evenly the notes of a chord fall, how hard, how long, a hair out of tune. Past a third a note may
 * also go to another of the scale. Each sound has its own dice (mt_dice), so a loop comes round the same; VARY is how often one is thrown again. */
#define HIT_N 14                                 /* hits at once, two of them only to let one go */
#define MT_CTL 32                                /* samples between two looks at the voices and at the envelopes */

typedef struct {
    const char *name;
    float r1, r2, i1, i2;                    /* the two benders: how many times the note, and how much (radians) */
    float di, da;                            /* how fast the bending goes, and the sound (seconds) */
    float ring, sus;                         /* the first bender heard by itself; what stays while the key is down */
    uint8_t div, oct;                        /* struck again, so many a sixteenth (0: once); hits in a hundred an octave up */
    float wide, att, rel, tone, vib, trem, hz, gain;
    uint8_t set;                             /* a recorded one: its set, and one more; 0: made here */
    uint8_t top;                             /* what plays over it, in time: TP_ */
} preset_t;
#define ATT 0.004f
#define REL 0.0006f
#define DAMP 0.0005f                              /* nothing stays, but the key's end is the sound's too */
enum { TP_STRUM = 1, TP_EP = 2, TP_PIANO = 4, TP_VIBES = 8 };
static const preset_t PRE[] = {
    /* name          r1     r2     i1    i2    di     da    ring   sus   div oct wide  att     rel     tone   vib     trem   Hz     gain */
    {"CLOUD",          1.00f, 2.00f, 0.00f,0.00f, 1.50f, 3.00f, 0.00f, 0.9f, 0, 0, 0.9f, 0.00030f,0.00010f,0.80f,0.003f, 0.08f, 0.21f, 1.60f, 1 + TS_CLOUD, 0},
    {"CLOUD+STRUM",    1.00f, 2.00f, 0.00f,0.00f, 1.50f, 3.00f, 0.00f, 0.9f, 0, 0, 0.9f, 0.00030f,0.00010f,0.80f,0.003f, 0.08f, 0.21f, 1.60f, 1 + TS_CLOUD, TP_STRUM},
    {"CLOUD+EP",       1.00f, 2.00f, 0.00f,0.00f, 1.50f, 3.00f, 0.00f, 0.9f, 0, 0, 0.9f, 0.00030f,0.00010f,0.80f,0.003f, 0.08f, 0.21f, 1.60f, 1 + TS_CLOUD, TP_EP},
    {"FULL CLOUD",     1.00f, 2.00f, 0.00f,0.00f, 1.50f, 3.00f, 0.00f, 0.9f, 0, 0, 0.9f, 0.00030f,0.00010f,0.80f,0.003f, 0.08f, 0.21f, 1.60f, 1 + TS_CLOUD, TP_STRUM | TP_EP},
    {"WAVY PAD",       1.00f, 2.00f, 0.00f,0.00f, 1.80f, 3.00f, 0.00f, 0.9f, 0, 0, 1.0f, 0.00022f,0.00008f,0.62f,0.010f, 0.24f, 0.33f, 1.60f, 1 + TS_CLOUD, 0},
    {"WAVY+VIBES",     1.00f, 2.00f, 0.00f,0.00f, 1.80f, 3.00f, 0.00f, 0.9f, 0, 0, 1.0f, 0.00022f,0.00008f,0.62f,0.010f, 0.24f, 0.33f, 1.60f, 1 + TS_CLOUD, TP_VIBES},
    {"WARM TAPE",      1.00f, 2.00f, 0.00f,0.00f, 1.60f, 3.00f, 0.00f, 0.9f, 0, 0, 0.9f, 0.00035f,0.00012f,0.80f,0.006f, 0.05f, 0.45f, 1.60f, 1 + TS_WARM, 0},
    {"TAPE+PIANO",     1.00f, 2.00f, 0.00f,0.00f, 1.60f, 3.00f, 0.00f, 0.9f, 0, 0, 0.9f, 0.00035f,0.00012f,0.80f,0.006f, 0.05f, 0.45f, 1.60f, 1 + TS_WARM, TP_PIANO},
    {"TAPE+STRUM",     1.00f, 2.00f, 0.00f,0.00f, 1.60f, 3.00f, 0.00f, 0.9f, 0, 0, 0.9f, 0.00035f,0.00012f,0.80f,0.006f, 0.05f, 0.45f, 1.60f, 1 + TS_WARM, TP_STRUM},
    {"CHOIR",          1.00f, 2.00f, 0.00f,0.00f, 1.50f, 3.00f, 0.00f, 0.9f, 0, 0, 0.9f, 0.00025f,0.00012f,0.75f,0.004f, 0.06f, 0.30f, 1.60f, 1 + TS_AAH, 0},
    {"CHOIR+EP",       1.00f, 2.00f, 0.00f,0.00f, 1.50f, 3.00f, 0.00f, 0.9f, 0, 0, 0.9f, 0.00025f,0.00012f,0.75f,0.004f, 0.06f, 0.30f, 1.60f, 1 + TS_AAH, TP_EP},
    {"SUNSET",         1.003f,4.009f, 1.60f,0.35f, 2.40f, 1.80f, 0.00f, 0.8f, 0, 0, 1.0f, 0.00016f,0.00007f,0.80f,0.003f, 0.10f, 0.17f, 1.24f, 0, 0},
    {"HAZE",           0.501f,3.004f, 0.90f,0.60f, 2.00f, 2.00f, 0.00f, 0.7f, 0, 0, 1.0f, 0.00014f,0.00005f,0.50f,0.004f, 0.22f, 0.12f, 1.40f, 0, 0},
    {"LOW CLOUD",      0.502f,1.003f, 1.20f,0.70f, 2.20f, 2.00f, 0.00f, 0.8f, 0, 0, 0.8f, 0.00016f,0.00006f,0.38f,0.003f, 0.12f, 0.15f, 1.55f, 0, 0},
    {"BREATH",         1.00f, 2.00f, 0.35f,0.20f, 0.60f, 0.90f, 0.00f, 0.8f, 0, 0, 0.6f, 0.00060f,0.00025f,0.70f,0.004f, 0.10f, 4.60f, 1.55f, 0, 0},
    {"WURLITZER",      1.00f, 2.00f, 0.00f,0.00f, 0.45f, 3.00f, 0.00f, DAMP, 0, 0, 0.5f, ATT,    REL,    1.00f, 0.000f, 0.14f, 4.60f, 1.3f, 1 + TS_WURLI, 0},
    {"DUSTY EP",       1.00f, 2.00f, 0.00f,0.00f, 0.20f, 3.00f, 0.00f, DAMP, 0, 0, 0.4f, ATT,    REL,    0.45f, 0.008f, 0.06f, 0.60f, 1.3f, 1 + TS_WURLI, 0},
    {"FELT PIANO",     1.00f, 2.00f, 0.00f,0.00f, 0.14f, 3.00f, 0.00f, DAMP, 0, 0, 0.5f, 0.0040f,0.0004f,0.80f, 0.002f, 0.00f, 0.50f, 1.4f, 1 + TS_PIANO, 0},
    {"VIBES",          1.00f, 2.00f, 0.00f,0.00f, 0.12f, 3.00f, 0.00f, 0.0f, 0, 0, 0.8f, ATT,    REL,    1.00f, 0.000f, 0.24f, 5.00f, 1.2f, 1 + TS_VIBES, 0},
    {"STRUM",          1.00f, 2.00f, 0.00f,0.00f, 0.05f, 3.00f, 0.00f, DAMP, 0, 0, 0.5f, ATT,    0.0005f,0.90f, 0.003f, 0.00f, 0.40f, 1.4f, 1 + TS_STRUM, 0},
};
#define NPRE ((uint32_t)(sizeof PRE / sizeof PRE[0]))
#define CUR_INST (st.pad)
static uint32_t pad_heal;                        /* how often their sum was not a number */
static volatile float pad_lvl;                   /* how loud they are now, for the picture */
static float lfo_pos, vib_mul = 1.0f;

/* ---- the dice ---- */
typedef struct { uint8_t div; int8_t semi, up; float r1, r2, bite, da, pan, vel, cent; } dice_t;
static uint32_t mt_rs = 0x5EED1986u;             /* the hand's own luck: never the same */
static PLAT_RAM_CODE uint32_t mt_rnd(void) { mt_rs ^= mt_rs << 13; mt_rs ^= mt_rs >> 17; mt_rs ^= mt_rs << 5; return mt_rs; }
static PLAT_RAM_CODE float hs_u(uint32_t *h) { *h = *h * 1664525u + 1013904223u; uint32_t x = *h; x ^= x >> 15; x *= 0x2C1B3C6Du; x ^= x >> 13; return (float)(x >> 8) * (1.0f / 16777216.0f); }
static PLAT_RAM_CODE dice_t mt_dice(uint32_t pad, uint32_t h, int32_t deg)      /* h: the sound's own number. The same one, the same sound */
{
    static const uint8_t DG[4] = {2, 4, 7, 5};       /* degrees up: the note stays in the scale */
    const preset_t *p = &PRE[pad];
    const float s = (float)shape[SH_SCAT] * 0.01f, w = s > 0.35f ? s - 0.35f : 0.0f;
    float r[8];
    for (int i = 0; i < 8; i++) r[i] = hs_u(&h);
    dice_t d = {0, 0, 0, p->r1, p->r2, 1.0f, 1.0f, 0.0f, 1.0f, (r[7] - 0.5f) * 0.16f * s};
    d.vel = 1.0f - 0.55f * s * r[0];
    d.bite = fm_exp2f((d.vel - 1.0f + 0.25f * s) * 1.6f);      /* struck softer, it is duller */
    d.da = fm_exp2f((r[1] - 0.6f) * 0.9f * s);
    if (r[2] < 0.45f * w) d.semi = (int8_t)(sc_semi(deg + DG[(uint32_t)(r[3] * 3.99f)]) - sc_semi(deg)); else if (r[2] > 1.0f - 0.3f * w) d.up = 12;
    d.pan = (r[4] - 0.5f) * 1.1f * p->wide;
    return d;
}

/* ---- a voice: a note held ---- */
typedef struct {
    uint8_t on, gate, pn;                        /* pn, nt: the preset and the note it was struck as */
    int8_t nt;
    float env, att, rel, rel0;
    uint32_t idx, age, seed, id;                /* seed: its dice; id: no two alike */
    int32_t due, deg;
    dice_t d;
} voice_t;
static voice_t vo[NVOICES];
typedef struct {
    uint8_t on, v;
    uint32_t id;                                 /* the voice's, when it struck: a voice that is another note by now is not its own */
    uint32_t p, p1, p2, q, q1, q2;               /* phases, a turn is 2^32, and their steps (the q: with the vibrato) */
    float f, f1, f2;                             /* the steps as they are */
    float i1, i2, k1, i1t, i2t;                  /* the bending now, in table places; how it falls a look; its floor */
    float di1, di2;
    const uint8_t *d; adpcm_t ad, back; uint32_t n, lp; float ph, st, si, s0, s1;      /* a recorded one: where it is, where it comes round to, its steps */
    uint8_t top; float a, ka, amp, g, dg, sus, ring, l, r, was;             /* was: how open its voice was when it left */
} hit_t;
static hit_t hit[HIT_N];
static uint8_t gact[HIT_N], nact;                /* the hits that sound */
#define SN_N 1024
static float mt_sin[SN_N];                       /* in RAM, beside the code */
static void mt_init(void) { for (int i = 0; i < SN_N; i++) mt_sin[i] = PLAT_FAR(fm_sin_turns)((float)i / (float)SN_N); }
static uint8_t v_new;                            /* the chord changed: look at once */
static float att_mul = 1.0f, rel_mul = 1.0f;

static PLAT_RAM_CODE void mt_strike(int vi)
{
    voice_t *v = &vo[vi];
    const preset_t *p = &PRE[v->pn];
    int k = -1, busy = 0, low = -1;
    const int most = guard >= 2 ? HIT_N / 2 : HIT_N - 2;
    for (int i = 0; i < HIT_N; i++) {
        if (!hit[i].on) { if (k < 0) k = i; continue; }
        busy++;
        if (hit[i].ka > 0.7f && (low < 0 || hit[i].g < hit[low].g)) low = i;
    }
    if (busy >= most && low >= 0) { hit[low].ka = 0.6f; hit[low].sus = 0.0f; }      /* full: the faintest one leaves, in a few milliseconds */
    if (k < 0) return;
    hit_t *h = &hit[k];
    ram_zero(h, sizeof *h);
    int32_t nt = v->nt + v->d.semi + 12 * st.oct + v->d.up;
    while (nt > 88) nt -= 12;
    const float hz = 440.0f * fm_exp2f(((float)nt - 69.0f + v->d.cent) * (1.0f / 12.0f)), u = 1.0f / SR;
    const float bite = v->d.bite * fm_exp2f(((float)shape[SH_BITE] - 50.0f) * 0.035f), t = 1.0f / (hz + 1.0f);
    float r1 = v->d.r1, r2 = v->d.r2;
    while (hz * r1 > 7000.0f) r1 *= 0.5f;
    while (hz * r2 > 7000.0f) r2 *= 0.5f;
    float i1 = p->i1 * bite, i2 = p->i2 * bite;
    const float m1 = 9000.0f * t / r1, m2 = 9000.0f * t / r2;      /* no more than what still fits under the top of the band */
    if (i1 > m1) i1 = m1;
    if (i2 > m2) i2 = m2;
    if (i1 > 9.0f) i1 = 9.0f;
    if (i2 > 9.0f) i2 = 9.0f;
    h->f = hz * u; h->f1 = h->f * r1; h->f2 = h->f * r2;
    h->i1 = i1 * (float)SN_N * 0.15915494f; h->i2 = i2 * (float)SN_N * 0.15915494f;
    h->sus = p->sus; h->i1t = h->i1 * (p->sus > 0.01f ? 0.45f : 0.12f); h->i2t = h->i2 * (p->sus > 0.01f ? 0.35f : 0.05f);
    const float len = fm_exp2f(((float)shape[SH_DEC] - 50.0f) * 0.05f) * v->d.da * (guard >= 1 ? 0.6f : 1.0f), c = (float)MT_CTL * u;
    h->k1 = fm_exp2f(-1.4427f * c / (p->di * (0.5f + 0.5f * len)));
    h->ka = fm_exp2f(-1.4427f * c / fm_clampf(p->da * len, 0.008f, 3.0f));
    h->a = 1.0f; h->ring = p->ring;
    uint32_t again = v->seed + v->idx * 31u;     /* a strike of a roll: a little louder or softer, and elsewhere, the same each time round */
    const float acc = v->d.div ? 0.72f + 0.28f * hs_u(&again) : 1.0f, pan = fm_clampf(v->d.pan + (v->d.div ? (hs_u(&again) - 0.5f) * 0.6f : 0.0f), -0.85f, 0.85f);
    h->amp = p->gain * v->d.vel * acc;
    h->l = 1.0f - pan; h->r = 1.0f + pan;
    if (p->set) {                                /* the recording nearest to the note */
        int z = TFIRST[p->set - 1];
        while (z + 1 < TFIRST[p->set] && nt * 2 > TONE[z].nt + TONE[z + 1].nt) z++;
        h->d = TONE[z].d; h->n = TONE[z].n; h->lp = TONE[z].lp; h->st = fm_clampf(hz * TONE[z].st, 0.0f, 3.0f);
        if (h->lp) { uint32_t at = v->seed % (h->n - h->lp); if (at > 400u) at = 400u; for (uint32_t i = 0; i < at; i++) (void)ad_next(&h->ad, h->d); }      /* no two notes of a chord from the same place */
    }
    h->v = (uint8_t)vi; h->id = v->id; h->on = 2;               /* 2: new, the next look starts its envelope */
}
/* what plays over a pad while its chord is held: two bars of a strummed string or of a key, on the chord's own notes from the lowest up. In time with the song; stopped, from when the chord began */
typedef struct { uint8_t at, notes, vel; } tstep_t;       /* a sixteenth of 32; a bit a note; 0..100 */
static const tstep_t TPS[4][10] = {
    {{0, 1, 70}, {3, 4, 50}, {6, 8, 60}, {10, 16, 55}, {16, 2, 70}, {22, 16, 55}, {28, 8, 40}},                     /* the string: one note at a time, and the echo answers */
    {{0, 29, 80}, {20, 26, 60}},                                                                                    /* the electric piano: two chords */
    {{4, 16, 55}, {7, 8, 45}, {14, 4, 40}, {20, 16, 55}, {22, 8, 50}, {27, 2, 45}},                                 /* the piano */
    {{2, 16, 60}, {8, 8, 45}, {18, 4, 50}, {21, 16, 60}, {29, 8, 40}}};                                             /* the vibraphone */
static const struct { uint8_t set; int8_t oct; float gain; } TPV[4] = {{TS_STRUM, 0, 1.35f}, {TS_WURLI, 0, 0.62f}, {TS_PIANO, 12, 1.0f}, {TS_VIBES, 12, 0.9f}};
static PLAT_RAM_CODE void top_hit(int set, int32_t nt, float amp, float pan)
{
    int k = -1, busy = 0;
    for (int i = 0; i < HIT_N; i++) { if (hit[i].on) busy++; else if (k < 0) k = i; }
    if (k < 0 || busy >= (guard >= 2 ? HIT_N / 2 : HIT_N - 1)) return;      /* the pad goes first */
    hit_t *h = &hit[k];
    ram_zero(h, sizeof *h);
    int z = TFIRST[set];
    while (z + 1 < TFIRST[set + 1] && nt * 2 > TONE[z].nt + TONE[z + 1].nt) z++;
    h->d = TONE[z].d; h->n = TONE[z].n; h->st = fm_clampf(440.0f * fm_exp2f((float)(nt - 69) * (1.0f / 12.0f)) * TONE[z].st, 0.0f, 3.0f);
    h->a = 1.0f; h->ka = 1.0f; h->amp = amp; h->l = 1.0f - pan; h->r = 1.0f + pan; h->top = 1; h->id = ~0u; h->on = 2;
}
static PLAT_RAM_CODE void top_look(float spb)
{
    static uint32_t was = ~0u; static float t; static uint32_t of;
    int32_t c[6]; int n = 0; uint32_t id = 0; const preset_t *p = 0;
    for (int i = 0; i < NVOICES && n < 6; i++) if (vo[i].on && vo[i].gate) {      /* the chord, from the lowest up */
        int j = n++;
        while (j && c[j - 1] > vo[i].nt) { c[j] = c[j - 1]; j--; }
        c[j] = vo[i].nt; p = &PRE[vo[i].pn]; if (vo[i].id > id) id = vo[i].id;
    }
    if (!n || !p->top) { was = ~0u; of = 0; return; }
    uint32_t at;
    if (st.playing) at = (uint32_t)(song >> 32) & 31u;
    else { if (of != id) { of = id; t = 0.0f; was = ~0u; } at = (uint32_t)t & 31u; t += (float)MT_CTL / spb; }
    if (at == was) return;
    was = at;
    for (int k = 0; k < 4; k++) if (p->top >> k & 1u)
        for (int i = 0; i < 10 && TPS[k][i].vel; i++) if (TPS[k][i].at == at)
            for (int b = 0; b < 5; b++) if (TPS[k][i].notes >> b & 1u)
                top_hit(TPV[k].set, c[b % n] + (b >= n ? 12 : 0) + TPV[k].oct + 12 * st.oct, TPV[k].gain * (float)TPS[k][i].vel * 0.01f, (k ? -0.25f : 0.30f) + 0.06f * (float)b);
}
/* every MT_CTL samples: who is struck now, and how each hit moves until the next look */
static PLAT_RAM_CODE void v_list(float spb)
{
    for (int i = 0; i < NVOICES; i++) {
        voice_t *v = &vo[i];
        if (!v->on) continue;
        if (v->gate) v->rel = v->rel0 * rel_mul;
        const float way = fm_clampf((v->gate ? fm_clampf(v->att * att_mul, 0.0f, 0.03f) : v->rel) * (float)MT_CTL, 0.0f, 1.0f);
        v->env += ((v->gate ? 1.0f : 0.0f) - v->env) * way;
        if (!v->gate && v->env < 0.005f) { v->on = 0; continue; }
        v->age += MT_CTL;
        if (v->idx == ~0u) {                     /* struck: a chord's notes one after another, by a hair */
            if ((v->due -= MT_CTL) > 0) continue;
            v->idx = 0; v->age = 0;
            mt_strike(i);
            continue;
        }
    }
    top_look(spb);
    int n = 0;
    const float soft = att_mul < 1.0f ? fm_clampf(0.02f * att_mul * (float)MT_CTL, 0.004f, 1.0f) : 1.0f;      /* ATTACK to the right: the blow is softened */
    for (int k = 0; k < HIT_N; k++) {
        hit_t *h = &hit[k];
        if (!h->on) continue;
        const voice_t *v = &vo[h->v];
        const int mine = v->id == h->id;
        if (!mine && h->sus > 0.0f) { h->ka = h->ka < 0.93f ? h->ka : 0.93f; }
        if (h->on == 1) {
            if (h->g < 0.0015f && h->a * h->amp < 0.004f && !(h->sus > 0.01f && mine && v->on && v->gate)) { h->on = 0; continue; }
            h->a *= h->ka;
        } else h->on = 1;
        const float ve = !mine ? h->a * h->was : v->on ? h->was = v->env : 0.0f, e = h->sus > 0.0f ? h->a * (1.0f - h->sus) * ve + h->sus * ve : h->a;
        h->dg = (h->amp * e - h->g) * soft * (1.0f / (float)MT_CTL);
        h->di1 = (h->i1t - h->i1) * (1.0f - h->k1) * (1.0f / (float)MT_CTL);
        h->di2 = (h->i2t - h->i2) * (1.0f - h->k1) * (1.4f / (float)MT_CTL);
        const float w = vib_mul * 4294967296.0f;
        h->q = (uint32_t)(h->f * w); h->q1 = (uint32_t)(h->f1 * w); h->q2 = (uint32_t)(h->f2 * w);
        h->si = h->st * vib_mul;
        if (h->d && !h->lp && h->ad.pos >= h->n) { h->on = 0; continue; }
        gact[n++] = (uint8_t)k;
    }
    nact = (uint8_t)n;
}
/* the hits' sum, from RAM: out of the way of the flash cache's misses. It calls nothing */
static PLAT_RAM_CODE void v_sum(float *out)
{
    float pl = 0.0f, pr = 0.0f, tl = 0.0f, tr = 0.0f;
    for (uint32_t k = 0; k < nact; k++) {
        hit_t *h = &hit[gact[k]];
        if (h->d) {
            h->ph += h->si;
            while (h->ph >= 1.0f) {
                h->ph -= 1.0f; h->s0 = h->s1;
                if (h->lp) { if (h->ad.pos == h->lp) { h->back.pred = h->ad.pred; h->back.idx = h->ad.idx; h->back.pos = h->ad.pos; } else if (h->ad.pos >= h->n) { h->ad.pred = h->back.pred; h->ad.idx = h->back.idx; h->ad.pos = h->back.pos; } }      /* (field by field: a struct would call memcpy, from RAM) */
                h->s1 = h->ad.pos < h->n ? (float)ad_next(&h->ad, h->d) * (1.0f / 28000.0f) : 0.0f;
            }
            const float s = (h->s0 + (h->s1 - h->s0) * h->ph) * h->g;
            h->g += h->dg;
            if (h->top) { tl += s * h->l; tr += s * h->r; } else { pl += s * h->l; pr += s * h->r; }
            continue;
        }
        const float m = mt_sin[h->p1 >> 22], x = mt_sin[((h->p >> 22) + (uint32_t)(int32_t)(m * h->i1 + mt_sin[h->p2 >> 22] * h->i2)) & (SN_N - 1u)];
        const float s = (x + m * h->ring) * h->g;
        h->p += h->q; h->p1 += h->q1; h->p2 += h->q2;
        h->i1 += h->di1; h->i2 += h->di2; h->g += h->dg;
        pl += s * h->l; pr += s * h->r;
    }
    out[0] = pl; out[1] = pr; out[2] = tl; out[3] = tr;
}
static PLAT_RAM_CODE void mt_quiet(void) { for (int i = 0; i < NVOICES; i++) vo[i].on = 0; for (int i = 0; i < HIT_N; i++) hit[i].on = 0; nact = 0; }
static void mt_hush(void) { for (int i = 0; i < HIT_N; i++) if (hit[i].on) hit[i].ka = 0.8f; }      /* STOP: in a few milliseconds, without a click */
