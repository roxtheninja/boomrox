/* SPDX-License-Identifier: MPL-2.0 */
/* MemCard bass: four lines of your own (loops of up to 40 notes and 16 bars, as the pads' are) and eight sounds (BOOMROX: SUB, SQUARE and REESE are MemCard's; UPRIGHT, MOOG, 808, DUSTY and ORGAN its own). Included by engine.h before bass_frame. */
#define NBU 4
#define NBASSX (NBASSL + NBU)                    /* the factory lines, then yours */
#define BU_STEPS 32
#define BU_NONE 127
enum { BF_ACC = 1, BF_SLIDE = 2, BF_RAW = 4 };   /* RAW: a note from outside the scale, kept as it was played */
#define BNOTE(k) ((int32_t)((k) & 255) - 24)      /* a note: semitones from the root of the key, -24..24 */
#define BFLAG(k) ((uint32_t)(k) >> 8 & 7u)
#define BKEY(n, f) (((n) + 24) | (int32_t)(f) << 8)
static ptk_t bul[NBU];
static volatile uint8_t bu_fix;                  /* a bit a line: it stays in the key instead of following the pads */
enum { BS_SUB, BS_UPRIGHT, BS_MOOG, BS_808, BS_SQUARE, BS_REESE, BS_DUSTY, BS_ORGAN, NBS };
static const char *const BSN[NBS] = {"SUB", "UPRIGHT", "MOOG", "808", "SQUARE", "REESE", "DUSTY", "ORGAN"};
static volatile uint8_t bs_snd;
static volatile uint8_t bs_seq = 1;              /* the line plays; 0: only the keys */
static volatile uint8_t bs_hfl;                  /* its flags */
static volatile int8_t bs_hand = BU_NONE;        /* the note held on the keys, as a line has it */
enum { BP_CUT, BP_RES, BP_ENV, BP_DEC, NBP };
static volatile uint8_t bs_p[NBP] = {45, 40, 50, 40};

static void bass_user_init(void)
{
    memset(bul, 0, sizeof bul);
    for (int i = 0; i < NBU; i++) bul[i].bars = 2;
    bu_fix = 15; bs_snd = BS_SUB; bs_seq = 1; bs_hand = BU_NONE;
    bs_p[BP_CUT] = 45; bs_p[BP_RES] = 40; bs_p[BP_ENV] = 50; bs_p[BP_DEC] = 40;
}
static int bu_empty(int i)
{
    for (int k = 0; k < PT_EV; k++) if (bul[i].e[k].len) return 0;
    return 1;
}

/* as they are saved: three bytes a note */
typedef struct { struct { uint8_t at, len, nf; } e[PT_EV]; uint8_t bars, org; } bsv_t;
static void bl_pack(bsv_t *o, const ptk_t *t)
{
    memset(o, 0, sizeof *o);
    for (int i = 0; i < PT_EV; i++) if (t->e[i].len) { o->e[i].at = t->e[i].at; o->e[i].len = t->e[i].len; o->e[i].nf = (uint8_t)((uint32_t)(t->e[i].key & 63) | (BFLAG(t->e[i].key) & 3u) << 6); }
    o->bars = t->bars; o->org = t->x[0];
}
static void bl_unpack(ptk_t *t, const bsv_t *o)
{
    memset(t, 0, sizeof *t);
    t->bars = o->bars == 1 || o->bars == 2 || o->bars == 4 || o->bars == 8 || o->bars == 16 ? o->bars : 2;
    t->x[0] = (uint8_t)(o->org % t->bars);
    for (int i = 0; i < PT_EV; i++) if ((o->e[i].nf & 63u) <= 48u) { t->e[i].at = o->e[i].at; t->e[i].len = o->e[i].len; t->e[i].key = (int32_t)(o->e[i].nf & 63u) | (int32_t)(o->e[i].nf >> 6) << 8; }
}
static PLAT_RAM_CODE inline float bs_blep(float t, float dt)
{
    if (t < dt) { float x = t / dt; return x + x - x * x - 1.0f; }
    if (t > 1.0f - dt) { float x = (t - 1.0f) / dt; return x * x + x + x + 1.0f; }
    return 0.0f;
}
static PLAT_RAM_CODE inline float bs_saw(float t, float dt) { return 2.0f * t - 1.0f - bs_blep(t, dt); }

/* All but SUB: a sine keeps the lows, always in the middle and always the same, and over it goes what gives the sound its name, in the mids,
 * where a kick leaves room and a small speaker hears it. CUTOFF, RESO, ENVEL and DECAY mean on each what they do to the ear: how open, how
 * sharp, how far the note opens it, how long that takes. hit: a new note (not a slide) */
/* a sine from SYNTH's table, any x over -4 turns, a straight line between its places */
static PLAT_RAM_CODE inline float bs_sin(float x) { const float p = x * (float)SN_N + 4.0f * (float)SN_N; const int k = (int)p; const float a = mt_sin[k & (SN_N - 1)]; return a + (mt_sin[(k + 1) & (SN_N - 1)] - a) * (p - (float)k); }
static PLAT_RAM_CODE float bs_osc(float inc, int hit, int acc)
{
    static float p1, p2, p3, sub, fe, a1, a2, a3, s1, s2, t1, t2, kd = 0.999f, amp = 0.8f, dep, dr = 1.0f, held, gl, body = 1.0f, kb = 1.0f;       /* body: a string that has been let go of, or a drum */
    static uint32_t tick, cnt;
    static int was = -1;
    const int snd = bs_snd;
    if (hit) { body = 1.0f; fe = acc ? 1.45f : 1.0f; tick = 0; p1 = 0.97f; p2 = 0.4f; p3 = 0.1f; sub = 0.0f; }      /* every note begins the same way: on its sixteenth, not when its wave comes round */
    if (was != snd) { was = snd; s1 = s2 = t1 = t2 = held = 0.0f; tick = 0; }
    const float f = snd == BS_DUSTY ? 2.0f * inc : inc;      /* an octave up */
    if (!(tick++ & 15u)) {
        kd = fm_expf(-16.0f / (SR * 0.04f * fm_exp2f((float)bs_p[BP_DEC] * 0.045f)));
        /* it breathes by itself, over eight bars: a hand on the knob, a little */
        const float sw = st.playing ? fm_sin_turns(FRAC((float)((uint32_t)(song >> 32) & 127u) / 128.0f + 0.75f)) : 0.0f, res = (float)bs_p[BP_RES];
        const float open = (float)bs_p[BP_CUT] * 0.062f + fe * (float)bs_p[BP_ENV] * 0.042f + 0.45f * sw;
        float hz = 70.0f * fm_exp2f(open), r = 1.9f - res * (acc ? 0.0180f : 0.0174f);
        if (snd == BS_UPRIGHT) { hz = 260.0f * fm_exp2f(open * 0.55f); r = 1.4f; }
        else if (snd == BS_808) { hz = 2600.0f; r = 1.4f; dep = fm_clampf(0.05f * fm_exp2f(open * 0.5f), 0.03f, 0.5f); }
        else if (snd == BS_ORGAN) { hz = 200.0f * fm_exp2f(open * 0.7f); r = 1.4f; }
        kb = snd == BS_UPRIGHT || snd == BS_808 ? fm_expf(-16.0f / (SR * (snd == BS_808 ? 0.30f : 0.16f) * fm_exp2f((float)bs_p[BP_DEC] * 0.03f))) : 1.0f;
        float g = fm_tanf(3.14159265f * fm_clampf(hz, 40.0f, 9000.0f) / SR);
        a1 = 1.0f / (1.0f + g * (g + r)); a2 = g * a1; a3 = g * a2;
        gl = g / (1.0f + g);
        dr = snd == BS_808 ? 1.7f + 0.01f * res : snd == BS_DUSTY ? 1.6f : 1.15f;
        fe *= kd; body *= kb;
        amp += ((acc ? 1.15f : 0.85f) - amp) * 0.3f;
    }
    p1 += f; if (p1 >= 1.0f) p1 -= 1.0f;
    sub += inc; if (sub >= 1.0f) sub -= 1.0f;
    const float low = bs_sin(sub);
    float x;
    if (snd == BS_UPRIGHT) {                 /* a string and the wood it stands on */
        static const uint8_t *d; static adpcm_t ad; static uint32_t n; static float st, ph, s0, s1;
        if (hit) {                           /* a double bass, recorded: the note nearest */
            int z = TFIRST[TS_BASS];
            while (z + 1 < TFIRST[TS_BASS + 1] && inc * SR * TONE[z].st * (float)SR * (1.0f / 11025.0f) > 1.19f) z++;
            d = TONE[z].d; n = TONE[z].n; st = TONE[z].st * SR; ph = s0 = s1 = 0.0f; ad = (adpcm_t){0, 0, 0};
        }
        ph += fm_clampf(inc * st, 0.0f, 3.0f);
        while (d && ph >= 1.0f) { ph -= 1.0f; s0 = s1; s1 = ad.pos < n ? (float)ad_next(&ad, d) * (1.0f / 28000.0f) : 0.0f; }
        x = 1.4f * (s0 + (s1 - s0) * ph) * (0.35f + 0.65f * body);
    } else if (snd == BS_808) {              /* a drum that has a note, pushed until a small speaker hears it */
        x = bs_sin(low * (0.12f + 0.7f * dep) + 4.0f) * body;
    } else if (snd == BS_REESE) {
        const float d2 = f * 1.013f, d3 = f * 2.0f * 0.993f;
        p2 += d2; if (p2 >= 1.0f) p2 -= 1.0f;
        p3 += d3; if (p3 >= 1.0f) p3 -= 1.0f;
        x = 0.5f * (bs_saw(p1, f) + bs_saw(p2, d2)) + 0.35f * bs_saw(p3, d3);
    } else if (snd == BS_ORGAN) {            /* two drawbars over the low one */
        x = 0.5f * bs_sin(p1 * 2.0f) + (0.1f + 0.004f * (float)bs_p[BP_RES]) * bs_sin(p1 * 3.0f);
    } else if (snd == BS_SQUARE) x = 0.55f * (bs_saw(p1, f) - bs_saw(FRAC(p1 + 0.5f), f));
    else if (snd == BS_DUSTY) {               /* few bits, few samples: an old machine */
        if (++cnt >= 3u) { cnt = 0; held = (float)(int)((0.6f * (bs_saw(p1, f) - bs_saw(FRAC(p1 + 0.27f), f)) + 0.3f * low) * 5.0f + 8.5f) * 0.2f - 1.6f; }
        x = held;
    } else x = bs_saw(p1, f) * 0.95f;
    float v3 = x - s2, v1 = a1 * s1 + a2 * v3, v2 = s2 + a2 * s1 + a3 * v3;
    s1 = flush(2.0f * v1 - s1); s2 = flush(2.0f * v2 - s2);
    s1 = fm_clampf(s1, -3.0f, 3.0f);
    x = v2;
    if (snd == BS_MOOG) { t1 = flush(t1 + (x - t1) * fm_clampf(gl * 1.8f, 0.0f, 1.0f)); x = t1; }      /* a third pole: rounder */
    {
        static hot_t hot = {.g = 1.0f, .k = 1.0f, .mk = 1.0f};
        x *= dr * amp;
        hot_run(&hot, &x, 0, DT_BASS, 1.3f);
        x *= 0.98f;
    }
    t2 = flush(t2 + (x - t2) * 0.030f);       /* the lows of the voice go: they are the sine's */
    const float two = snd == BS_808 || snd == BS_ORGAN ? 0.0f : 0.18f * (2.0f * low * low - 1.0f);      /* an octave over the sine, as tape would add: what a small speaker can say of it */
    return (x - t2) * 1.15f + ((snd == BS_808 ? 0.95f : 0.68f) * low + two) * amp * body;
}
