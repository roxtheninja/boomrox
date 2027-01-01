/* SPDX-License-Identifier: MPL-2.0 */
/* BOOMROX: the loop, played by hand. The white keys are its sixteen slices (held, they loop), the black ones what is done to it while
 * they are down; REC writes both, a sixteenth at a time, and the break goes on under it. The way of playing is CHOPPAH's
 * (Laurens Profittlich, github.com/profikid/fm1-break-choppah); the code is ours. */
enum { KP_R8, KP_R16, KP_R32, KP_REV, KP_GLITCH, KP_HALF, KP_TAPE, KP_GATE, KP_RND, KP_DUB, NKP };
static volatile uint16_t brk_hand;               /* the black keys down, a bit each */
static volatile uint8_t brk_snap = 1;            /* a slice waits for: 0 nothing, 1 the next sixteenth, 2 the next eighth */
static volatile uint8_t brk_erase;               /* what the take has goes, as it passes */
static volatile uint8_t brk_ph;                  /* how far into it, 0..255 */
static volatile uint16_t brk_did;                /* the black keys at work, the take's too */
static volatile uint8_t brk_busy;                /* something sounds, though the song is stopped */
static uint32_t brk_off;                         /* sixteenths added to the clock's, after a slice, until the bar line */

/* how much of the break a key loops, in slices. The codes 1..8 are halves, as they were always saved */
#define NKL 10                                    /* 0: a chop lasts what its key does; for the others, one slice */
static const uint8_t KLO[NKL] = {0, 9, 10, 1, 2, 3, 4, 6, 8, 11};
static inline __attribute__((always_inline)) float klen(uint8_t c) { return c == 9 ? 0.125f : c == 10 ? 0.25f : c == 11 ? 8.0f : (float)(c < 1 ? 2 : c > 8 ? 8 : c) * 0.5f; }
#define KDEC(k) ((k)->decay & 15u)               /* the decay's byte: its high half is where in the slice the loop starts, sixteenths of it */
#define KSTART(k) ((k)->decay >> 4)
#define KCHOP(s) (kset[s].mode == KM_CHOP)
/* a loop of ours goes to the song's key by itself, the shortest way; PITCH is on top of that */
static inline __attribute__((always_inline)) int brk_auto(void)
{
    static const uint8_t MINOR[NSCALE] = {0, 5, 7, 0, 5, 9, 2};      /* from a scale's root to that of the minor with its notes, or nearly */
    return (sc_root + 2 + MINOR[sc_type] + 30 - BREAKS[st.scn].key) % 12 - 6;
}

/* where a key's chop begins: on a note of the loop (sketch/gen_cuts.py). A loop with fewer than sixteen of its own gives the last keys the first ones, an octave down */
static PLAT_RAM_CODE int cut_low(int k) { return k >= (int)BREAKS[st.scn].ncut; }
static PLAT_RAM_CODE float cut_at(int k) { return (float)((uint32_t)BREAKS[st.scn].cut[k & 15] * 2u % brk_len); }

static PLAT_RAM_CODE void bt_cell(btk_t *t, uint32_t p, uint16_t keep, uint16_t put) { t->c[p] = (uint16_t)((t->c[p] & keep) | put); }

/* The loop at the song's tempo and at its own pitch. The head runs at the pitch's speed; where the song's time says it should be goes at another. While the two are close
 * nothing is done: that is the record as it is. When they have drifted apart it jumps to where the sound is most like what it was about to read, near
 * the right place, and the two cross in ten milliseconds. hard: it goes exactly there (1: with the same crossing; 2: at once) */
#define BH_X 220
#define BH_L 40                                  /* what is compared: every third sample of so many */
static PLAT_RAM_CODE float brk_head(float tgt, float r, float fit, int dir, int hard)      /* fit: how fast tgt goes */
{
    static float p, q; static int32_t left; static float qr;
    const float len = (float)brk_len;
    if (hard > 1) { p = tgt; left = 0; }
    else if (hard) { q = p; qr = r * (float)dir; p = tgt; left = BH_X; }
    else if (!left) {
        float d = (p - tgt) * (float)dir;
        while (d > 0.5f * len) d -= len;
        while (d < -0.5f * len) d += len;
        const float away = fm_fabsf(r / fit - 1.0f), most = SR * brk_rate * (0.012f + 0.016f * (away > 1.0f ? 1.0f : away));
        if (d > most || d < -most) {             /* past it by so much: as much behind, so that it lasts */
            const int32_t n = (int32_t)brk_len, at = (int32_t)(p + 2.0f * len) % n, mid = (int32_t)(tgt + 2.0f * len - (d > 0.0f ? 0.5f : -0.5f) * most * (float)dir) % n, w = (int32_t)(most * 0.5f);
            int32_t ref[BH_L], best = 0;
            float top = -1e30f;
            for (int i = 0; i < BH_L; i++) ref[i] = brk_pcm[(at + i * 3) % n] >> 2;
            for (int pass = 0; pass < 2; pass++) {
                const int32_t mid_ = best;
                const int32_t wide = w > 42 ? w / 14 : 3, step = pass ? 1 : wide, lo = pass ? mid_ - wide : -w, hi = pass ? mid_ + wide : w;
                for (int32_t o = lo; o <= hi; o += step) {
                    float c = 0.0f, e = 1000.0f;
                    int32_t k = (mid + o + 2 * n) % n;
                    for (int i = 0; i < BH_L; i++) { const float v = (float)(brk_pcm[k] >> 2); c += v * (float)ref[i]; e += v * v; if ((k += 3) >= n) k -= n; }
                    const float m = c * fm_fabsf(c) / e;
                    if (m > top) { top = m; best = o; }
                }
            }
            q = p; qr = r * (float)dir; p = (float)((mid + best + 2 * n) % n) + (p - (float)(int32_t)p); left = BH_X;
        }
    }
    while (p >= len) p -= len;
    while (p < 0.0f) p += len;
    float x = brk_at(p);
    p += r * (float)dir;
    if (left) {
        while (q >= len) q -= len;
        while (q < 0.0f) q += len;
        const float w = (float)left * (1.0f / (float)BH_X);
        x += (brk_at(q) - x) * w;
        q += qr; left--;
    }
    return x;
}

static PLAT_RAM_CODE float break_frame(float spb)
{
    static uint32_t seen = ~0u, until, now, roll_t, half_t;
    static int8_t was_h = -1, pend = -1, hand = -1, seq = -1, src_was = -1, tail = -1;      /* tail: the chop that is going away */
    static uint8_t now_rev, roll_was, half_was, open_ = 1, glitch;
    static float env = 1.0f, skew, last, res, roll_p, half_p, ra = 1.0f, pr = 1.0f, og = 1.0f, rel = 1.0f;
    static int8_t tr_was = 99;
    static uint8_t hd_on;                        /* who had the head in the sample before: another one begins at its own place */
    const uint32_t len = brk_len, n16 = brk_n16, clock = (uint32_t)(song >> 32);
    const float cell = (float)len / 16.0f, src = (float)len / (float)n16;       /* a key's slice; a sixteenth */
    const float x = (float)(uint32_t)(song >> 8 & 0xFFFFFFu) / 16777216.0f * spb;
    const int play = st.playing;
    int jump = 0, step_new = 0, hit = 0;

    if (brk_fresh) {
        brk_fresh = 0; seen = ~0u; pend = hand = seq = tail = -1; was_h = st.slice; brk_off = 0; roll_was = half_was = 0; open_ = 1; brk_fx = 0; glitch = 0;
        if (play && was_h >= 0) pend = was_h;    /* a key already down when PLAY comes */
        jump = 1;
    }
    if (play && clock != seen) { seen = clock; step_new = 1; }

    /* ---- the hand: a press waits for the grid, unless it comes just after it; a tap plays its whole slice */
    const int8_t h = st.slice;
    static float down;                           /* how long its key has been: a chop that had to wait lasts as much all the same */
    if (h != was_h) { if (h >= 0) { pend = h; down = 0.0f; } was_h = h; }
    if (h >= 0) down += 1.0f;
    if (pend >= 0) {
        const uint32_t g = brk_snap == 2 ? 2u : 1u;
        const float gx = (float)(clock % g) * spb + x;
        if (!play || !brk_snap || gx < 0.4f * spb) {
            hand = pend; pend = -1; hit = jump = 1;
            held_pos = 0.0f; env = 1.0f; skew = play && brk_snap ? gx : 0.0f;
            const float s = klen(kset[hand].len) * (float)n16 / 16.0f;
            until = clock + (s <= 1.0f || (KCHOP(hand) && !kset[hand].len) ? 1u : (uint32_t)(s + 0.99f));
        }
    } else if (hand >= 0 && (h != hand || (KCHOP(hand) && kset[hand].len))) {
        const int free_ = KCHOP(hand) && !kset[hand].len;      /* as long as the key: let go, it goes, but for the shortest of taps */
        const float out = klen(kset[hand].len) * spb * (float)n16 / 16.0f, went = free_ ? held_pos / spb * 16.0f / (float)n16 : klen(kset[hand].len);
        if (free_ && (!play || btk.only) ? held_pos >= 0.06f * SR && held_pos >= down : !play ? held_pos >= out - 1.0f : step_new && (int32_t)(clock - until) >= 0) {
            if (play) {                          /* the break goes on from where the slice ended, until the bar line */
                brk_off = ((uint32_t)(cut_at(hand) / src + went * (float)n16 / 16.0f + 0.5f) % n16 + n16 - clock % n16) % n16;
                if (st.rec) { btk_t *t = &btk; const uint32_t n = t->bars * 16u; for (uint32_t p = clock % n; p < n && (t->c[p] & 31u) && !(t->c[p] & BT_HIT); p++) bt_cell(t, p, 0xFFC0u, 0); }
            }
            hand = -1; jump = 1;
        }
    }

    /* ---- the take */
    static uint16_t cellv;
    if (play && (step_new || hit)) {
        btk_t *t = &btk;
        const uint32_t p = clock % (t->bars * 16u);
        if (brk_erase) t->c[p] = 0;
        if (st.rec) {
            if (hand >= 0) bt_cell(t, p, 0xFFC0u, (uint16_t)((uint32_t)(hand + 1) | (hit ? BT_HIT : 0u)));
            if (brk_hand) bt_cell(t, p, 0xFFFFu, (uint16_t)(brk_hand << 6));
        }
        cellv = t->c[p];
    }
    if (!play) { cellv = 0; seq = -1; }
    if (step_new) {
        const int8_t s = (int8_t)((cellv & 31u) - 1);
        if (s < 0) {
            if (seq >= 0 && hand < 0) { brk_off = ((uint32_t)(cut_at(seq) / src + klen(kset[seq].len) * (float)n16 / 16.0f + 0.5f) % n16 + n16 - clock % n16) % n16; jump = 1; }
            seq = -1;
        } else if ((cellv & BT_HIT) || s != seq) {
            seq = s;
            if (hand < 0) { held_pos = 0.0f; env = 1.0f; skew = 0.0f; jump = 1; }
        }
        if (clock % 16u == 0u) brk_off = 0;      /* and back in place */
    }
    const uint32_t pads = brk_hand | (uint32_t)cellv >> 6;
    brk_did = (uint16_t)pads;
    if (step_new) {                              /* GLITCH: every sixteenth its own treatment, the same ones each bar */
        const uint32_t p = clock % 16u;
        glitch = pads >> KP_GLITCH & 1u ? (uint8_t)(1u + ((p * 0x9E3779B1u + 0x51ED270Bu) >> 28) % 6u) : 0;
    } else if (!(pads >> KP_GLITCH & 1u)) glitch = 0;
    else if (!play) glitch = 2;
    brk_fx = (pads >> KP_TAPE & 1u ? 1u << FX_TAPESTOP : 0u) | (pads >> KP_GATE & 1u ? 1u << FX_GATE16 : 0u) | (pads >> KP_DUB & 1u ? 1u << FX_DELAY : 0u) | (glitch == 3 ? 1u << FX_CRUSH : 0u);
    const int rev = (pads >> KP_REV & 1u) ^ (glitch == 4);
    const int half = (pads >> KP_HALF & 1u) || glitch == 5;
    int slice = hand >= 0 ? hand : seq >= 0 ? seq : play ? loop_slice : -1, going = 0;
    if (slice >= 0) tail = (int8_t)(KCHOP(slice) ? slice : -1);
    else if (tail >= 0 && (!play || btk.only)) { slice = tail; going = 1; }      /* nothing under it: it goes away in its own time */
    else tail = -1;
    if (slice >= 0 && KCHOP(slice)) {
        const float out = klen(kset[slice].len) * spb * (float)n16 / 16.0f;
        if (kset[slice].len) going = held_pos >= out;        /* a LENGTH is a length, however long the key was down */
        if (!going) rel = 1.0f;
        else {
            static uint8_t r_was = 255; static float rk_;
            if (r_was != KDEC(&kset[slice])) { r_was = KDEC(&kset[slice]); rk_ = fm_expf(-6.9f / (SR * 0.012f * fm_exp2f(0.6f * (float)r_was))); }
            rel *= rk_;
            if (rel < 0.0007f) { rel = 0.0f; if (slice == tail && hand < 0 && seq < 0) { tail = -1; slice = -1; src_was = -1; } }
        }
    }
    if (slice != src_was) { if (hand < 0 && seq < 0 && slice >= 0) { held_pos = 0.0f; env = 1.0f; skew = 0.0f; } src_was = (int8_t)slice; jump = 1; }

    { const int tr = VS(V_BREAK).tr + brk_auto(); if (tr != tr_was) { tr_was = (int8_t)tr; pr = fm_exp2f((float)tr / 12.0f); } }
    ra = pr * brk_rate;                          /* pr: its pitch; ra: its samples to one of ours */
    if (step_new) {                              /* the loop goes on under it all */
        const uint32_t s = (clock + brk_off) % n16;
        now = vary_pick(s, n16, pads >> KP_RND & 1u ? 100u : st.vary); now_rev = vary_rev;
        if (rev) { now ^= 1u; now_rev ^= 1u; }
        open_ = !btk.only;
    }
    if (!play && slice < 0) { brk_busy = fm_fabsf(res) > 0.0002f; res += jump ? last : 0.0f; res *= 0.985f; last = 0.0f; return res; }
    brk_busy = 1;

    /* ---- where it is read */
    uint32_t roll = pads >> KP_R32 & 1u || glitch == 1 ? 3u : pads >> KP_R16 & 1u ? 2u : pads >> KP_R8 & 1u ? 1u : glitch == 2 ? 4u : play && slice < 0 ? vary_roll : 0u;
    const keyset_t *k = slice >= 0 ? &kset[slice] : 0;
    static int8_t k_pitch; static float k_ra = 1.0f;
    if (k) { const int8_t t = (int8_t)(k->pitch - (cut_low(slice) ? 12 : 0)); if (t != k_pitch) { k_pitch = t; k_ra = fm_exp2f((float)t / 12.0f); } }
    const float start = k ? cut_at(slice) + (float)KSTART(k) * 0.0625f * cell : 0.0f;
    if (roll && roll != roll_was) { roll_t = play ? (uint32_t)x : 0u; roll_p = k ? start : (float)(now % n16) * src; jump = 1; }
    if (!roll && roll_was) jump = 1;
    roll_was = (uint8_t)roll;
    if (half && !half_was && !k) { half_t = 0; half_p = (float)(now % n16) * src + x * ra; }
    if (half != half_was) jump = 1;
    half_was = (uint8_t)half;

    float b;
    if (roll || (half && !k)) hd_on = 0;
    if (roll) {                                  /* the same start, again and again */
        static const float PART[5] = {1.0f, 2.0f, 1.0f, 0.5f, 0.25f};
        const float part = spb * PART[roll], y0 = (float)roll_t, y = y0 - (float)(int)(y0 / part) * part;
        const float r = (k ? k_ra : 1.0f) * ra * (half ? 0.5f : 1.0f), L = src * PART[roll] > part * r ? src * PART[roll] : part * r;
        roll_t++;
        b = read_way(roll_p, L, y * r, k ? (k->mode == KM_REVERSE) ^ rev : rev) * fm_clampf(y / 24.0f, 0.0f, 1.0f) * fm_clampf((part - y) / 24.0f, 0.0f, 1.0f);
        brk_key = (uint8_t)((uint32_t)(roll_p / cell) & 15u); brk_ph = (uint8_t)(y * 255.0f / part);
        if (k) held_pos += 1.0f;
    } else if (k) {                              /* a slice, as its key says */
        const float L = klen(k->len), out = spb * (float)n16 / 16.0f * L, lsrc = cell * L;
        brk_key = (uint8_t)slice; brk_src = (uint8_t)((uint32_t)(start / src) % n16);
        float at = held_pos;
        const int chop = k->mode == KM_CHOP;
        int back = (k->mode == KM_REVERSE) ^ rev;
        if (k->mode != KM_ONESHOT && !chop) {    /* the first time round is shorter by as much as the press was late: then it is on the grid */
            const float per = out - skew;
            if (held_pos >= per && skew > 0.0f) { held_pos -= per; skew = 0.0f; }
            const float period = k->mode == KM_PINGPONG ? 2.0f * out : out;
            while (held_pos >= period) held_pos -= period;
            at = held_pos;
            if (k->mode == KM_PINGPONG && at >= out) { at -= out; back ^= 1; }
        }
        const float r = k_ra * ra * (half ? 0.5f : 1.0f), y = at * r, g = fm_clampf(at / 32.0f, 0.0f, 1.0f);
        brk_ph = (uint8_t)(fm_clampf(at / out, 0.0f, 1.0f) * 255.0f);
        if (chop) {                              /* the record goes on from there, past the slice and round again, in the song's time */
            const float fit = src / spb * (half ? 0.5f : 1.0f), y2 = at * fit;
            float p = back ? start + cell - y2 : start + y2;
            while (p >= (float)len) p -= (float)len;
            while (p < 0.0f) p += (float)len;
            b = brk_head(p, r, fit, back ? -1 : 1, held_pos < 1.0f ? 2 : hd_on != 1 + back) * rel;
            hd_on = (uint8_t)(1 + back);
        } else
        if (k->mode == KM_ONESHOT) b = y < lsrc ? brk_at(back ? start + lsrc - y : start + y) * fm_clampf((lsrc - y) / 64.0f, 0.0f, 1.0f) : 0.0f;
        else if (L >= 1.0f) {                    /* round and round its piece, as long as the song's time says */
            const float fit = lsrc / out, y2 = at * fit;
            static float a_was;
            b = brk_head(back ? start + lsrc - y2 : start + y2, r, fit, back ? -1 : 1, held_pos < 1.0f ? 2 : hd_on != 3 + back || (at < a_was && k->mode != KM_PINGPONG));
            a_was = at; hd_on = (uint8_t)(3 + back);
        } else {
            b = read_way(start, lsrc, y, back);
            const float left = out - at;
            if (left < 32.0f && held_pos + 33.0f > out) b *= fm_clampf(left / 32.0f, 0.0f, 1.0f);
        }
        b *= g;
        if (KDEC(k) && !chop) {                           /* 1: two seconds ... 10: a tick */
            static uint8_t d_was; static float dk_;
            if (d_was != KDEC(k)) { d_was = (uint8_t)KDEC(k); dk_ = 1.0f / (2.0f * fm_exp2f(-0.5f * (float)(d_was - 1)) * SR); }
            env = flush(env - env * dk_);
        }
        b *= env;
        held_pos += 1.0f;
    } else if (half) {                           /* the loop at half its speed, from where it was */
        const float y = half_p + (float)half_t++ * 0.5f * ra * (rev ? -1.0f : 1.0f) + (rev ? (float)len * 16.0f : 0.0f);
        b = brk_at(y);
        brk_key = (uint8_t)((uint32_t)(y / cell) & 15u); brk_src = (uint8_t)((uint32_t)(y / src) % n16); brk_ph = 0;
    } else {
        const uint32_t at = now % n16;
        brk_src = (uint8_t)at; brk_key = (uint8_t)(at * 16u / n16);
        brk_ph = (uint8_t)((n16 > 16u ? (float)(at & 1u) * 0.5f + x / spb * 0.5f : x / spb) * 255.0f);
        static uint32_t at_was;
        const float fit = src / spb;
        if (!open_ && og < 0.0005f) { og = 0.0f; b = 0.0f; hd_on = 0; }      /* the chops alone: nobody hears the loop, and it is not worked out */
        else {
        b = brk_head(((float)at + (now_rev ? 1.0f - x / spb : x / spb)) * src, ra, fit, now_rev ? -1 : 1, hd_on != 5 + now_rev || (at != at_was && at != (at_was + 1u) % n16));
        hd_on = (uint8_t)(5 + now_rev);
        }
        at_was = at;
        og += ((open_ ? 1.0f : 0.0f) - og) * 0.02f;
        b *= og;
    }
    if (jump) res = last - b;                    /* a cut: the step it would make is let go in a few milliseconds */
    res *= 0.97f;
    if (res < 0.0002f && res > -0.0002f) res = 0.0f;
    last = b + res;
    return last;
}
