/* SPDX-License-Identifier: MPL-2.0 */
/* What lives behind BOOMROX's pages: a bench at sunset and the four who sit on it, one an engine; a boombox, a bomb, somebody on a board, a
 * record, a speaker, and a picture for each drum. Nothing here keeps time by itself: look_tick moves it, once a frame. */
#include "sprites.h"

static void spr(const sprite_t *s, int32_t x, int32_t y, uint16_t to, uint32_t t)      /* a picture, t 0..32 of the way to a colour */
{
    if (dry) { note4(x, y, s->w, (int32_t)t, to); note((uint32_t)(uintptr_t)s->d, 6u); return; }
    uint16_t p[16];
    for (uint32_t i = 0; i < s->n; i++) p[i + 1] = swap16(t ? mixc(s->p[i], to, t) : s->p[i]);
    const uint8_t *d = s->d;
    for (int32_t r = 0; r < s->h && y + r < (int32_t)cv_h; r++) {
        uint16_t *const o = y + r >= 0 ? &cv_px[(uint32_t)(y + r) * 240u] : 0;
        for (int32_t i = 0; i < s->w;) {
            const uint32_t b = *d++;
            int32_t a = x + i, z = a + (int32_t)(b & 15u) + 1;
            i += (int32_t)(b & 15u) + 1;
            if (!(b >> 4) || !o) continue;
            const uint16_t c = p[b >> 4];
            if (a < 0) a = 0;
            if (z > 240) z = 240;
            for (; a < z; a++) o[a] = c;
        }
    }
}
static void bubble(int32_t x, int32_t y, uint16_t c, uint32_t t) { lay(x, y - 1, c, t); lay(x - 1, y, c, t); lay(x + 1, y, c, t); lay(x, y + 1, c, t / 2u); }
/* a column of lamps, as on a tape deck: its foot at y1, h high, lit to v (0..1); heat_ 0..32 how bright its lower end is */
static void tube(int32_t cx, int32_t y1, int32_t hw, int32_t h, float v, uint32_t heat_, int off)
{
    const int32_t n = h / 5, on = (int32_t)(v * (float)n + 0.5f);
    for (int32_t i = 0; i < n; i++) box(cx - hw, y1 - 4 - i * 5, 2 * hw, 4, i < on && !off ? heat(heat_ + (uint32_t)i * 2u) : off ? DIM1 : DIM0);
}
static void record(int32_t cx, int32_t cy, int32_t r, float turn, uint16_t label, uint16_t mark)      /* a record that turns: two lights lie still on it, the label's mark goes round */
{
    if (dry) { note4(cx, cy, r, 1, label); note((uint32_t)(turn * 64.0f), mark); return; }
    circ(cx, cy, r, r, RAW(24, 18, 30));
    for (int32_t q = r - 3; q > r / 2; q -= 3) circ(cx, cy, q, 1, RAW(52, 38, 60));
    for (int32_t i = r / 2; i < r - 1; i++) for (int k = -1; k < 2; k++) { lay(cx + i * 3 / 4 + k, cy - i * 2 / 3, C_WHITE, k ? 7 : 14); lay(cx - i * 3 / 4 + k, cy + i * 2 / 3, C_WHITE, k ? 7 : 14); }
    circ(cx, cy, r * 2 / 5, r * 2 / 5, label);
    const float s = fm_sin_turns(FRAC(turn)), c = fm_sin_turns(FRAC(turn + 0.25f));
    for (int k = 0; k < 2; k++) { const float q = (float)r * (k ? -0.26f : 0.26f); cv_rect(cx + (int32_t)(q * c + 100.5f) - 101, cy + (int32_t)(q * s + 100.5f) - 101, k ? 2 : 3, k ? 2 : 3, mark); }
    cv_rect(cx - 1, cy - 1, 2, 2, C_BLACK);
}
static void woofer(int32_t cx, int32_t cy, int32_t r, uint32_t push, uint16_t c)      /* a speaker; push 0..32: how far its cone comes out */
{
    const int32_t in = r / 3 + (int32_t)(push * (uint32_t)r / 110u);
    circ(cx, cy, r, 2, c); circ(cx, cy, r - 2, r - 2, RAW(34, 20, 44)); circ(cx, cy, r - 4 > in ? r - 4 : in + 1, 1, RAW(92, 52, 96));
    circ(cx, cy, in, in, mixc(c, C_WHITE, push / 2u)); circ(cx - in / 4, cy - in / 4, in / 3, in / 3, mixc(c, C_WHITE, 16));
}

/* ---- the drums: a picture each. A hit throws it up, and lights it; the other kit is seen in another light ---- */
static void drum_shape(int t, int32_t cx, int32_t cy, int sharp, int off, uint32_t fl, int me)
{
    static const sprite_t *const S[NDR] = {&SP_D0, &SP_D1, &SP_D2, &SP_D3, &SP_D4, &SP_D5, &SP_D6, &SP_D7};
    const int32_t up = (int32_t)(fl * fl) / 180;
    if (off) { spr(S[t], cx - 13, cy - 12, C_BLACK, 20); return; }
    box(cx - 9 + up, cy + 15, 19 - 2 * up, 1, me ? C_BLACK : SUN(3, 14, 2));      /* its shadow */
    spr(S[t], cx - 13, cy - 11 - up, fl > 3u ? C_WHITE : sharp ? RAW(56, 198, 180) : C_BLACK, fl > 3u ? fl / 2u : sharp ? 9u : 0u);
}
/* the engines': a record that turns, waves, a speaker, a bomb; and tape for the layers */
static void emblem(int e, int32_t cx, int32_t cy, float r, uint32_t lit, uint16_t c)
{
    const int32_t n = (int32_t)(r + 0.5f);
    const uint16_t in = mixc(c, C_WHITE, lit);
    if (dry) { note4(cx, cy, n, e, c); note((uint32_t)(lk.rot * 64.0f), lit); return; }
    if (e == E_BREAK) {
        circ(cx, cy, n, 2, c); circ(cx, cy, n / 3, n / 3, in);
        const float a = lk.rot * 2.0f; cv_rect(cx + (int32_t)(r * 0.62f * fm_sin_turns(FRAC(a + 0.25f)) + 100.5f) - 101, cy + (int32_t)(r * 0.62f * fm_sin_turns(FRAC(a)) + 100.5f) - 101, 2, 2, in);
    } else if (e == E_PAD) {
        for (int k = 0; k < 3; k++)
            for (int32_t x = -n; x <= n; x++) cv_rect(cx + x, cy - n + 2 + k * (2 * n - 2) / 3 + (int32_t)(1.6f * fm_sin_turns(FRAC((float)x * 0.08f + lk.rot * (float)(2 + k) + (float)k * 0.3f + 8.0f)) + 10.5f) - 10, 1, 2, k & 1 ? in : c);
    } else if (e == E_BASS) {
        cv_rect(cx - n + 1, cy - n, 2 * n - 1, 1, c); cv_rect(cx - n + 1, cy + n, 2 * n - 1, 1, c); cv_rect(cx - n, cy - n + 1, 1, 2 * n - 1, c); cv_rect(cx + n, cy - n + 1, 1, 2 * n - 1, c);
        circ(cx, cy, n - 2, 1, c); circ(cx, cy, n / 4 + (int32_t)(lit >> 4), n / 4 + (int32_t)(lit >> 4), in);
    } else if (e == NENG) {
        cv_rect(cx - n - 1, cy - n + 2, 2 * n + 3, 1, c); cv_rect(cx - n - 1, cy + n - 2, 2 * n + 3, 1, c); cv_rect(cx - n - 2, cy - n + 3, 1, 2 * n - 5, c); cv_rect(cx + n + 2, cy - n + 3, 1, 2 * n - 5, c);
        for (int k = -1; k < 2; k += 2) circ(cx + k * n / 2, cy, n / 3, 1, in);
        cv_rect(cx - 1, cy, 3, 1, in);
    } else {
        circ(cx - 1, cy + 1, n - 1, n - 1, c); cv_rect(cx + n / 2 - 1, cy - n + 1, 3, 3, c); cv_rect(cx + n / 2 + 2, cy - n, 2, 1, c);
        cv_rect(cx + n / 2 + 4, cy - n - 1, 2, 2, lit > 8u ? C_WHITE : in); cv_rect(cx - n / 2, cy - n / 3, 2, 2, lit ? C_WHITE : C_BLACK);
    }
}

/* ---- LIVE: the bench. Each of the four nods as loud as an engine is: LOOPS, PADS, BASS, DRUMS. The boombox is the layers and the samples; the
 * bomb's fuse is the build-up, and its spark the kick ---- */
static void wall(int32_t y, int32_t h)       /* a sunset, h high */
{
    static const uint16_t SKY[5] = {RAW(43, 22, 69), RAW(107, 42, 99), RAW(196, 71, 95), RAW(245, 138, 75), RAW(255, 197, 107)};
    for (int i = 0; i < 4; i++) gr(0, y + h * i / 4, 240, h * (i + 1) / 4 - h * i / 4, lv_cut ? mixc(SKY[i], RAW(16, 14, 48), 25) : SKY[i], lv_cut ? mixc(SKY[i + 1], RAW(16, 14, 48), 25) : SKY[i + 1]);
}
static void draw_track(void)
{
    enum { GROUND = 64 };
    const uint32_t kick = (uint32_t)lk.flash[0] >> 3;
    const uint32_t now = plat_ms(), boom = now - lk.boom < 520u && lk.boom ? now - lk.boom : 0u;
    if (dry) { note((uint32_t)(int32_t)(lk.road * 32.0f), kick); note((uint32_t)bd_on << 8 | (uint32_t)lv_cut, boom); note((uint32_t)(int32_t)(bd_p * 64.0f), lv_mute); for (int i = 0; i < NLM; i++) note((uint32_t)(int32_t)(lk.lv[i] * 32.0f), 9u); return; }
    const uint16_t nc = RAW(16, 14, 48);
    const uint32_t nt = lv_cut ? 18u : 0u;                 /* CUT: night */
    wall(0, GROUND);
    if (lv_cut) for (uint32_t i = 0; i < 14u; i++) { const uint32_t q = (i + 3u) * 2654435761u; lay((int32_t)(q >> 24) * 240 / 256, 2 + (int32_t)(q >> 12 & 31u), C_WHITE, 12u + (q >> 8 & 15u)); }
    spr(&SP_SUN, 32, 25, lv_cut ? RAW(200, 200, 230) : nc, lv_cut ? 22u : 0u);
    { const float s = fm_sin_turns(FRAC(lk.rot * 2.0f)), c = fm_sin_turns(FRAC(lk.rot * 2.0f + 0.25f)); cv_rect(50 + (int32_t)(3.0f * c + 10.5f) - 10, 43 + (int32_t)(3.0f * s + 10.5f) - 10, 2, 2, C_WHITE); lay(50 + (int32_t)(12.0f * c + 20.5f) - 20, 43 + (int32_t)(12.0f * s + 20.5f) - 20, C_WHITE, 26); }
    spr(&SP_BACK, 0, 0, nc, nt);
    for (int32_t y = 11; y < 70; y++) { const int32_t w = 4 + (y - 11) / 3; for (int32_t x = 214 - w + (y & 1); x <= 214 + w; x += 2) if (BAY[y & 3][x & 3] < (lv_cut ? 9 : 4)) lay(x, y, ICE, lv_cut ? 13 : 9); }      /* the lamp's light */
    {                                        /* somebody goes by behind them, and jumps the third beat of every other bar */
        const float at = FRAC(lk.road * 0.125f);
        const int32_t x = (int32_t)(at * 330.0f) - 45;
        const float h = FRAC(at * 5.0f + 0.2f);
        const int air = h < 0.35f;
        spr(air ? &SP_OLLIE : &SP_RIDE, x, 31 - (air ? (int32_t)(14.0f * fm_sin_turns(h * 1.42857f)) : 0), RAW(58, 26, 72), 14u + nt / 3u);
    }
    /* two from the back of the bench to its front; who is muted sits in the dark, asleep */
    static const sprite_t *const B[4] = {&SP_B0, &SP_B1, &SP_B2, &SP_B3}, *const H[4][2] = {{&SP_H0a, &SP_H0b}, {&SP_H1a, &SP_H1b}, {&SP_H2a, &SP_H2b}, {&SP_H3a, &SP_H3b}};
    static const uint8_t X[4] = {73, 99, 133, 159}, Y[4] = {35, 35, 20, 35}, ORD[4] = {2, 0, 1, 3};
    for (int j = 0; j < 4; j++) {
        const int i = ORD[j], off = lv_mute >> i & 1u;
        const int32_t nod = off ? 3 : (int32_t)(fm_clampf(lk.lv[i] * 1.5f - 0.35f, 0.0f, 1.0f) * 3.4f);
        const uint32_t t = off ? 17u : nt;
        if (j == 1) spr(&SP_SEAT, 62, 58, nc, nt);
        spr(B[i], X[i], Y[i], nc, t);
        spr(H[i][off || nod > 1], X[i], Y[i] - 17 + nod, nc, t);
    }
    spr(&SP_DECK, 194, 72, nc, nt);
    {                                        /* the boombox */
        const int32_t x = 119, y = 56;
        const uint32_t v = (uint32_t)(fm_clampf(lk.lv[LM_LAY] > lk.lv[LM_FX] ? lk.lv[LM_LAY] * 1.3f : lk.lv[LM_FX], 0.0f, 1.0f) * 32.0f), u = v > kick / 2u ? v : kick / 2u;
        spr(&SP_BOX, x, y, nc, nt);
        woofer(x + 8, y + 17, 6, u, RAW(255, 138, 61)); woofer(x + 24, y + 17, 6, u, RAW(255, 138, 61));
    }
    {                                        /* the bomb: it swells as the fuse burns, and shakes at the end of it */
        const float p = bd_on ? bd_p : 0.0f;
        const int32_t sh = p > 0.5f ? (int32_t)(now / 40u % 3u) - 1 : 0, x = 7 + sh, y = 51;
        static const uint8_t F[13][2] = {{16, 1}, {17, 0}, {18, 0}, {19, 0}, {20, 1}, {21, 2}, {22, 3}, {23, 4}, {24, 4}, {25, 4}, {26, 3}, {27, 2}, {28, 1}};
        const int left = 12 - (int)(p * 12.0f);
        if (!boom) {
            spr(bd_on ? &SP_BOMB2 : &SP_BOMB, x, y, bd_on ? RAW(255, 60, 60) : nc, bd_on ? (uint32_t)(p * 20.0f) : nt / 2u);
            for (int i = 0; i <= left; i++) cv_rect(x + F[i][0], y + F[i][1] - 1, 1, 2, i & 1 ? ICE : RAW(178, 120, 90));
            const int32_t sx = x + F[left][0], sy = y + F[left][1] - 1;
            const uint32_t k = bd_on ? 20u + now / 30u % 3u * 6u : kick;
            if (k > 2u || st.playing) {
                star(sx, sy, RAW(255, 197, 107), 12u + k * 20u / 32u);
                for (int32_t i = 0; k > 14u && i < 6; i++) { static const int8_t Q[6][2] = {{5, -4}, {-4, -5}, {0, -7}, {6, 3}, {-5, 3}, {7, -1}}; lay(sx + Q[i][0], sy + Q[i][1], i & 1 ? RAW(255, 79, 121) : RAW(255, 197, 107), k); }
            }
        } else {                             /* and the drop */
            const int32_t r = 8 + (int32_t)boom / 12;
            const uint32_t t = 32u - boom / 17u;
            for (int k = 0; k < 16; k++) {
                const float s = fm_sin_turns(FRAC((float)k / 16.0f)), c = fm_sin_turns(FRAC((float)k / 16.0f + 0.25f)), a = (float)(k & 1 ? r : r * 3 / 4);
                line(18 + (int32_t)(a * 0.5f * c), 64 + (int32_t)(a * 0.5f * s), 18 + (int32_t)(a * c), 64 + (int32_t)(a * s), k & 1 ? RAW(255, 197, 107) : RAW(255, 79, 121));
            }
            if (boom < 260u) { circ(18, 64, r / 2, r / 2, boom < 90u ? C_WHITE : RAW(255, 197, 107)); }
            if (boom < 120u) wash(0, 0, 240, 83, C_WHITE, t / 3u);
        }
    }
}

/* ---- LOOPS: the pavement, a slab a slice; somebody rides over the one that sounds, and hops at each ---- */
static void gel(int32_t y0, int32_t h, const uint8_t *pk, float at, float lo, float hi, float now)      /* slabs in light lo..hi; now < 0: it does not play */
{
    (void)at;
    if (dry) { note((uint32_t)(int32_t)(lo * 8.0f), (uint32_t)(int32_t)(hi * 8.0f)); note((uint32_t)(int32_t)(now * 32.0f), 5u); return; }
    const int32_t top = y0 + h - 12;
    gr(0, y0, 240, h - 12, RAW(74, 34, 86), RAW(214, 92, 88));
    for (int32_t i = 0; i < 16; i++) {       /* the blocks behind, as high as their slice is loud */
        uint32_t p = 0;
        for (int j = 0; j < 14; j += 2) if (pk[i * 14 + j] > p) p = pk[i * 14 + j];
        const int32_t b = 4 + (int32_t)p * (h - 20) / 255, x = 8 + i * 14;
        const int lit = (float)i + 0.5f > lo && (float)i + 0.5f < hi;
        box(x, top - b, 13, b, lit ? RAW(255, 138, 61) : RAW(58, 26, 72));
        for (int32_t wy = top - b + 3; wy < top - 3; wy += 5) for (int32_t wx = x + 2; wx < x + 11; wx += 4) if ((uint32_t)(wx * 7 + wy * 13) % 5u < (lit ? 5u : 2u)) box(wx, wy, 2, 2, lit ? C_WHITE : RAW(255, 197, 107));
        box(x, top, 13, 12, lit ? RAW(255, 197, 107) : i & 4 ? RAW(44, 24, 58) : RAW(58, 34, 70));
        box(x + 13, top, 1, 12, RAW(24, 12, 34));
    }
    box(0, top, 240, 1, RAW(120, 62, 92));
    if (now >= 0.0f) {
        const float f = FRAC(now), u = f < 0.6f ? f / 0.6f : 1.0f;
        const int32_t x = 8 + (int32_t)(now * 14.0f), j = f < 0.6f ? (int32_t)(9.0f * fm_sin_turns(u * 0.5f)) : 0;
        box(x - 8 + j / 2, top + 5, 17 - j, 2, RAW(24, 12, 34));
        spr(j > 2 ? &SP_OLLIE : &SP_RIDE, x - 13, top - 31 - j + 2, 0, 0);
    }
}
