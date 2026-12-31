/* SPDX-License-Identifier: MPL-2.0
 * Copyright (C) 2026 Charles Vestal */
/* BOOMROX: the screen while the firmware is written, in place of felucca-bsp's loader/ldr_screen.c, whose states, timing
 * and panel setup these are; only the picture is ours (GPL-3.0 with the rest of BOOMROX, 2026).
 * The street's windows light up block by block and a skater grinds a rail towards a bomb as the app area is written
 * (ldr_progress), with the bar in the rail and its percentage. "INSTALLING", "DO NOT UNPLUG", "DO NOT POWER OFF". Until the host starts the
 * install, a short piece of light sweeps along the rail (the loader waits, alive). Mid-install, a host silent for 2 s
 * turns the lines to "USB LOST", "RECONNECT THE CABLE" (a paused install is not a safe one to cut), the picture kept; the
 * host's next frame turns them back. At the end: "DONE", "RESTARTING", the only lines without the power warning.
 * Drawn only when something changes, and then only the few dots that do: about 3 KB a step at most.
 * Part of loader.c's single unit; whole numbers only; every buffer is in RAM (the SPI DMA reads RAM only). */
#ifndef LDR_SCREEN_TEST                             /* (tests/ldr_screen_test.c brings a model of the panel) */
#include "../boards/fm1/fm1_lcd_hw.h"
#endif
#include "../boards/fm1/fm1_lcd_init.h"

#define SCR_RGB(r, g, b) ((uint16_t)((r) >> 3 << 11 | (g) >> 2 << 5 | (b) >> 3))
#define SCR_BG SCR_RGB(20u, 9u, 30u)               /* the night */
#define SCR_FG SCR_RGB(255u, 246u, 226u)            /* cream */
#define SCR_HI SCR_RGB(255u, 145u, 66u)
#define SCR_SOFT SCR_RGB(214u, 130u, 140u)
#define SCR_BAR SCR_RGB(255u, 176u, 72u)
#define SCR_TRACK SCR_RGB(74u, 34u, 84u)           /* the rail ahead */
#define SCR_LOGO_Y 8u
#define SCR_BIG_Y 60u
#define SCR_SMALL_Y 90u
#define SCR_POWER_Y 110u
#define SCR_TUBE_Y 178u                             /* the street */
#define SCR_TUBES 14u
#define SCR_TUBE_W 12u
#define SCR_TUBE_H 40u
#define SCR_DROP_Y 182u
#define SCR_DROP_W 16u
#define SCR_DROP_H 16u
#define SCR_BAR_X 30u
#define SCR_BAR_Y 198u
#define SCR_BAR_W 180u
#define SCR_BAR_H 4u
#define SCR_PC_Y 212u
#define SCR_ROWS 21u                                /* the tallest line: 5x7 glyphs at 3x */
#define SCR_LOST_POLLS 4000u                        /* 2 s of loader.c's 0.5 ms USB polls without a frame */
#define SCR_SWEEP_POLLS 200u                        /* a sweep step every 100 ms of polls, before the install */
#define SCR_SWEEP_W 24u
#define SCR_SWEEP_STEP 6u

static uint16_t scr_strip[240u * SCR_ROWS];         /* one line of text, byte-swapped (the panel takes MSB first) */
static uint8_t scr_small[14];                      /* 14: a gamma curve (fm1_lcd_init.h) */
static uint32_t scr_shown;                          /* bar pixels drawn */
static uint32_t scr_lit;                            /* blocks lit */
static uint32_t scr_pc;                             /* the percentage drawn */
static uint32_t scr_quiet;                          /* polls since the host's last frame */
static uint32_t scr_wait, scr_sweep;                /* polls waiting; the sweep's x in the bar + 1 (0: none) */
static uint8_t scr_on, scr_armed;                   /* armed: an install has started */
static uint8_t scr_state;                           /* 0 updating, 1 USB lost, 2 done */

/* 5x7 glyphs, a row a byte (bit 4 = left) */
static const struct { char c; uint8_t rows[7]; } SCR_FONT[] = {
    { '0', { 0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E } },
    { '1', { 0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E } },
    { '2', { 0x0E, 0x11, 0x01, 0x02, 0x04, 0x08, 0x1F } },
    { '3', { 0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E } },
    { '4', { 0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02 } },
    { '5', { 0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E } },
    { '6', { 0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E } },
    { '7', { 0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08 } },
    { '8', { 0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E } },
    { '9', { 0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C } },
    { '%', { 0x18, 0x19, 0x02, 0x04, 0x08, 0x13, 0x03 } },
    { 'A', { 0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11 } },
    { 'B', { 0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E } },
    { 'C', { 0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E } },
    { 'D', { 0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E } },
    { 'E', { 0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F } },
    { 'F', { 0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10 } },
    { 'G', { 0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F } },
    { 'H', { 0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11 } },
    { 'I', { 0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E } },
    { 'L', { 0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F } },
    { 'N', { 0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11 } },
    { 'O', { 0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E } },
    { 'P', { 0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10 } },
    { 'R', { 0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11 } },
    { 'S', { 0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E } },
    { 'T', { 0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04 } },
    { 'U', { 0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E } },
    { 'W', { 0x11, 0x11, 0x11, 0x15, 0x15, 0x15, 0x0A } },
};

static void scr_cmd(uint8_t c)
{
    fm1_lcd_send_cmd(c);
    fm1_lcd_wait();
    fm1_lcd_deselect();
}

static void scr_data(const void *p, uint32_t n)     /* n > 0 */
{
    fm1_lcd_send_data(p, n);
    fm1_lcd_wait();
    fm1_lcd_deselect();
}

static void scr_window(uint32_t x0, uint32_t y0, uint32_t x1, uint32_t y1)
{
    scr_small[0] = (uint8_t)(x0 >> 8); scr_small[1] = (uint8_t)x0;
    scr_small[2] = (uint8_t)(x1 >> 8); scr_small[3] = (uint8_t)x1;
    scr_cmd(0x2A);
    scr_data(scr_small, 4);
    scr_small[4] = (uint8_t)(y0 >> 8); scr_small[5] = (uint8_t)y0;
    scr_small[6] = (uint8_t)(y1 >> 8); scr_small[7] = (uint8_t)y1;
    scr_cmd(0x2B);
    scr_data(scr_small + 4, 4);
    scr_cmd(0x2C);
}

static uint16_t scr_swap(uint16_t c) { return (uint16_t)((c >> 8) | (c << 8)); }

static void scr_fill(uint32_t x, uint32_t y, uint32_t w, uint32_t h, uint16_t c)
{
    uint32_t i, n = w * h, k = 240u * SCR_ROWS;
    for (i = 0; i < k && i < n; i++)
        scr_strip[i] = scr_swap(c);
    scr_window(x, y, x + w - 1u, y + h - 1u);
    for (; n; n -= k) {
        if (k > n)
            k = n;
        scr_data(scr_strip, k * 2u);
    }
}

/* one line, centred in a box of cols characters (or its own length if longer), the box cleared: a shorter line put
 * over a longer one of the same box leaves nothing behind; scale <= 3 */
static void scr_text(uint32_t y, const char *s, uint32_t scale, uint32_t cols, uint16_t c)
{
    uint32_t len = 0, i, r, b, sx, sy, x0, w, pad;
    while (s[len])
        len++;
    if (cols < len)
        cols = len;
    w = cols * 6u * scale - scale;
    x0 = (240u - w) / 2u;
    pad = (cols - len) * 6u * scale / 2u;
    for (i = 0; i < w * 7u * scale; i++)
        scr_strip[i] = scr_swap(SCR_BG);
    for (i = 0; i < len; i++) {
        const uint8_t *g = 0;
        uint32_t f;
        for (f = 0; f < sizeof SCR_FONT / sizeof SCR_FONT[0]; f++)
            if (SCR_FONT[f].c == s[i])
                g = SCR_FONT[f].rows;
        if (!g)
            continue;                               /* a space */
        for (r = 0; r < 7u; r++)
            for (b = 0; b < 5u; b++)
                if (g[r] & (0x10u >> b))
                    for (sy = 0; sy < scale; sy++)
                        for (sx = 0; sx < scale; sx++)
                            scr_strip[(r * scale + sy) * w + pad + (i * 6u + b) * scale + sx] = scr_swap(c);
    }
    scr_window(x0, y, x0 + w - 1u, y + 7u * scale - 1u);
    scr_data(scr_strip, w * 7u * scale * 2u);
}

/* the big line, the small one, and the power warning under it but at the end: 19 small characters fit (226 px) */
static void scr_lines(const char *big, const char *small, uint32_t warn)
{
    scr_text(SCR_BIG_Y, big, 3, 10, SCR_FG);        /* "INSTALLING", "USB LOST", "DONE" */
    scr_text(SCR_SMALL_Y, small, 2, 19, SCR_HI);    /* "DO NOT UNPLUG", "RECONNECT THE CABLE", "RESTARTING" */
    scr_text(SCR_POWER_Y, warn ? "DO NOT POWER OFF" : "", 2, 19, SCR_SOFT);
}

/* ---- the picture ---- */
static uint16_t scr_mix(uint16_t a, uint16_t b, uint32_t t)     /* t of b over a, 0..32 */
{
    uint32_t x = (a | (uint32_t)a << 16) & 0x07E0F81Fu, y = (b | (uint32_t)b << 16) & 0x07E0F81Fu;
    uint32_t m = (x + ((y - x) * t >> 5)) & 0x07E0F81Fu;
    return (uint16_t)(m | m >> 16);
}
static const uint8_t SCR_DOT[4][4] = { { 0, 8, 2, 10 }, { 12, 4, 14, 6 }, { 3, 11, 1, 9 }, { 15, 7, 13, 5 } };
/* a dot of a shade: t 0..256 between two colours in eight steps, the steps in a 4 x 4 pattern */
static uint16_t scr_shade(uint16_t a, uint16_t b, uint32_t t, uint32_t x, uint32_t y)
{
    return scr_mix(a, b, (t * 8u + SCR_DOT[y & 3u][x & 3u] * 16u + 8u) >> 8 << 2);
}

/* the name in Bangers (Copyright 2010 The Bangers Project Authors, SIL Open Font License 1.1), and the bomb: 2 bits a dot */
#define SCR_LOGO_W 148u
#define SCR_LOGO_H 33u
#define SCR_SIGN_N 40u
static const uint8_t SCR_SIGN[] = {
    0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,13,14,0,0,0,0,0,0,0,0,44,14,0,0,0,0,0,0,0,0,4,14,
    0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,208,63,0,0,0,0,0,0,0,0,248,63,0,
    0,0,0,0,0,0,9,125,0,40,0,0,0,0,0,64,47,31,0,40,0,0,0,0,0,208,255,11,0,0,0,0,0,233,175,245,255,3,0,0,
    0,0,224,255,255,255,255,11,0,0,0,0,253,255,255,255,255,47,0,0,0,64,255,255,255,255,255,47,0,0,0,208,255,255,255,255,255,11,0,0,
    0,244,255,255,255,255,255,2,0,0,0,252,7,253,255,255,255,0,0,0,0,254,1,244,255,255,255,2,0,0,0,255,0,240,255,255,255,3,0,0,
    64,255,0,240,255,255,255,7,0,0,128,255,1,244,255,255,255,11,0,0,128,255,7,253,255,255,255,15,0,0,192,255,255,255,255,255,255,15,0,0,
    192,255,255,255,255,255,255,15,0,0,192,255,255,255,255,255,255,15,0,0,128,255,255,255,255,255,255,15,0,0,128,255,255,255,255,255,255,11,0,0,
    64,255,255,255,255,255,255,11,0,0,0,255,255,255,255,255,255,7,0,0,0,254,255,255,255,255,255,2,0,0,0,252,255,255,255,255,255,1,0,0,
    0,244,255,255,255,255,191,0,0,0,0,224,255,255,255,255,47,0,0,0,0,128,255,255,255,255,11,0,0,0,0,0,253,255,255,255,2,0,0,0,
    0,0,228,255,255,111,0,0,0,0,0,0,64,249,191,6,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0 };
static const uint8_t SCR_LOGO[] = {
    0,0,0,84,1,0,0,0,64,1,0,0,0,0,5,0,0,0,0,0,0,80,10,0,0,0,0,0,0,0,84,0,0,0,0,0,0,0,64,234,
    255,111,0,0,0,249,111,0,0,0,228,191,1,0,0,84,6,160,255,15,0,84,170,22,0,0,144,255,11,0,0,1,0,0,0,244,255,255,255,2,
    0,208,255,255,1,0,64,255,255,11,0,253,255,7,244,255,11,228,255,255,191,0,0,248,255,63,0,228,2,184,1,0,244,255,255,255,7,0,248,255,
    255,7,0,224,255,255,31,0,254,255,7,248,255,11,253,255,255,255,1,64,255,255,191,64,254,3,253,111,0,248,255,255,255,15,0,254,255,255,11,0,
    248,255,255,47,0,255,255,7,253,255,7,254,255,255,255,3,208,255,255,255,241,255,3,254,127,0,248,255,255,255,31,128,255,255,255,15,0,254,255,255,
    127,64,255,255,3,254,255,7,254,255,255,255,3,244,255,255,255,242,255,7,255,47,0,248,255,255,255,31,224,255,255,255,31,128,255,255,255,127,128,255,
    255,3,255,255,7,254,255,255,255,3,253,255,255,255,226,255,135,255,15,0,252,191,144,255,31,248,255,255,255,31,208,255,255,255,191,192,255,255,66,255,
    255,3,255,111,149,255,3,255,255,255,255,211,255,199,255,11,0,252,127,0,255,15,253,255,255,255,31,240,255,255,255,191,208,255,255,130,255,255,66,255,
    31,0,254,131,255,255,255,255,211,255,215,255,3,0,253,127,0,255,11,254,255,239,255,47,248,255,191,255,191,224,255,255,209,255,255,66,255,31,0,255,
    210,255,255,255,255,195,255,251,255,1,0,253,63,208,255,71,255,191,65,255,47,253,255,7,252,191,224,255,255,225,255,255,130,255,15,128,255,225,255,111,
    224,255,195,255,255,255,0,0,254,127,249,255,194,255,47,0,254,31,254,191,0,244,191,244,255,255,240,255,255,129,255,15,224,191,244,255,7,192,255,131,
    255,255,127,0,0,254,255,255,255,208,255,11,0,253,95,255,63,0,244,191,244,255,255,244,255,255,193,255,11,253,127,248,255,1,192,255,67,255,255,63,
    0,0,255,255,255,127,240,255,3,0,253,159,255,31,0,244,127,248,255,255,248,255,255,193,255,155,255,47,253,191,0,128,255,66,255,255,31,0,0,255,
    255,255,11,244,255,1,0,254,223,255,11,0,244,127,252,255,191,252,255,255,209,255,255,255,11,254,63,0,192,255,66,255,255,15,0,64,255,255,255,2,
    248,255,0,0,254,219,255,3,0,244,63,253,255,127,253,255,255,208,255,255,255,2,255,47,0,192,255,2,255,255,7,0,64,255,255,255,11,252,191,0,
    0,254,235,255,2,0,248,63,254,175,127,254,254,255,224,255,255,191,64,255,15,0,208,255,1,255,255,3,0,128,255,91,253,31,253,127,0,0,255,251,
    255,1,0,252,47,255,159,191,255,253,191,224,255,255,31,128,255,11,0,208,255,0,255,255,2,0,128,255,11,224,63,253,47,0,64,255,247,255,0,0,
    253,95,255,223,255,191,253,191,240,255,255,15,192,255,7,0,224,191,128,255,255,3,0,192,255,7,208,127,254,47,0,128,255,246,191,0,0,254,143,255,
    203,255,127,254,191,244,255,253,47,192,255,7,0,244,127,192,255,255,3,0,192,255,7,208,191,254,31,0,208,255,249,191,0,0,255,199,255,203,255,63,
    254,191,244,255,248,63,208,255,3,0,248,63,224,255,255,7,0,208,255,3,224,191,255,31,0,224,191,248,127,0,128,255,211,255,199,255,47,254,127,244,
    255,248,191,208,255,3,0,253,31,240,255,255,11,0,208,255,2,248,191,255,31,0,244,127,252,127,0,208,255,226,255,211,255,31,255,127,248,191,244,255,
    224,255,2,0,254,15,248,255,255,11,0,224,255,150,255,191,255,31,0,253,47,252,191,0,244,255,240,255,210,255,15,255,127,252,191,240,255,225,255,3,
    128,255,7,253,255,255,15,0,240,255,255,255,127,255,63,64,255,31,252,255,1,253,127,244,255,210,255,75,255,63,252,127,224,255,226,255,11,228,255,2,
    254,255,255,31,0,240,255,255,255,47,255,255,250,255,7,252,255,235,255,47,248,255,225,255,71,255,63,253,127,224,255,211,255,175,254,255,64,255,175,255,
    31,0,244,255,255,255,15,255,255,255,255,2,248,255,255,255,11,252,255,224,255,66,255,63,253,63,208,255,219,255,255,255,127,192,255,143,255,47,0,248,
    255,255,255,3,254,255,255,191,0,248,255,255,255,2,253,191,224,255,65,255,63,254,47,192,255,223,255,255,255,31,208,255,139,255,63,0,248,255,255,191,
    0,253,255,255,47,0,244,255,255,191,0,254,127,224,255,128,255,47,255,47,128,255,159,255,255,255,7,240,255,135,255,127,0,252,255,255,31,0,252,255,
    255,11,0,224,255,255,47,0,255,63,240,191,128,255,47,255,31,64,255,95,255,255,255,1,248,255,130,255,191,0,253,255,191,1,0,244,255,255,1,0,
    192,255,255,7,64,255,47,240,127,128,255,91,255,31,64,191,1,254,255,47,0,253,255,129,255,111,0,254,255,26,0,0,144,255,27,0,0,0,254,127,
    0,64,255,31,240,63,128,90,128,111,1,0,6,0,244,255,6,0,254,191,128,191,1,0,85,21,0,0,0,0,85,1,0,0,0,84,5,0,0,0,
    0,0,0,0,0,64,1,0,0,0,0,64,21,0,0,85,106,64,6,0,0 };

static void scr_logo(void)                          /* the bomb and the name, 21 rows at a time */
{
    uint32_t r0, r, x;
    for (r0 = 0; r0 < SCR_SIGN_N; r0 += SCR_ROWS) {
        uint32_t n = SCR_SIGN_N - r0 < SCR_ROWS ? SCR_SIGN_N - r0 : SCR_ROWS;
        for (r = 0; r < n; r++) {
            uint32_t y = r0 + r, ly = y - (SCR_SIGN_N - SCR_LOGO_H) / 2u;      /* (the name's row: past its end above it too) */
            uint16_t *o = &scr_strip[r * 236u];
            for (x = 0; x < 236u; x++)
                o[x] = scr_swap(SCR_BG);
            for (x = 0; x < SCR_SIGN_N; x++) {
                uint32_t i = y * SCR_SIGN_N + x, a = SCR_SIGN[i >> 2] >> (2u * (i & 3u)) & 3u;
                if (a)
                    o[20u + x] = scr_swap(scr_mix(SCR_BG, y < 11u || (x > 26u && y < 20u) ? SCR_HI : SCR_FG, a == 3u ? 32u : a * 11u));
            }
            for (x = 0; ly < SCR_LOGO_H && x < SCR_LOGO_W; x++) {
                uint32_t i = ly * SCR_LOGO_W + x, a = SCR_LOGO[i >> 2] >> (2u * (i & 3u)) & 3u;
                if (a)
                    o[67u + x] = scr_swap(scr_mix(SCR_BG, scr_shade(SCR_RGB(255u, 206u, 110u), SCR_RGB(255u, 79u, 121u), ly * 256u / SCR_LOGO_H, x, y), a == 3u ? 32u : a * 11u));
            }
        }
        scr_window(2, SCR_LOGO_Y + r0, 237, SCR_LOGO_Y + r0 + n - 1u);
        scr_data(scr_strip, n * 236u * 2u);
    }
}

static uint32_t scr_hash(uint32_t i) { return (i + 1u) * 2654435761u; }
static void scr_tube(uint32_t i, uint32_t lit)      /* a block of flats: dark, or with its windows lit */
{
    uint32_t top = scr_hash(i) >> 27, x, y;         /* (0..31: its height is its own) */
    top = top > 26u ? top - 8u : top;
    for (y = 0; y < SCR_TUBE_H; y++)
        for (x = 0; x < SCR_TUBE_W; x++) {
            uint16_t c = SCR_BG;
            if (y == top)
                c = lit ? SCR_RGB(214u, 82u, 100u) : SCR_RGB(96u, 48u, 104u);
            else if (y > top) {
                c = lit ? scr_shade(SCR_RGB(122u, 44u, 96u), SCR_RGB(66u, 26u, 74u), (y - top) * 256u / (SCR_TUBE_H - top), x, y) : SCR_RGB(44u, 20u, 58u);
                if ((y - top) % 5u >= 2u && (y - top) % 5u <= 3u && x % 4u >= 1u && x % 4u <= 2u && y + 2u < SCR_TUBE_H) {
                    uint32_t h = scr_hash(i * 31u + (y - top) / 5u * 7u + x / 4u) >> 30;
                    c = !lit ? SCR_RGB(58u, 28u, 72u) : h == 0u ? SCR_RGB(84u, 34u, 84u) : h == 1u ? SCR_FG : SCR_BAR;
                }
            }
            scr_strip[y * SCR_TUBE_W + x] = scr_swap(c);
        }
    scr_window(10u + i * 16u, SCR_TUBE_Y - SCR_TUBE_H, 9u + i * 16u + SCR_TUBE_W, SCR_TUBE_Y - 1u);
    scr_data(scr_strip, SCR_TUBE_W * SCR_TUBE_H * 2u);
}

static const char SCR_DROP[SCR_DROP_H][SCR_DROP_W + 1u] = {      /* the skater: c cap, f face, h hoodie, t trousers, w shoes, b board, o wheels */
    "................",
    "......ccccc.....",
    "......cccccc....",
    "......ffff......",
    "......ffff......",
    ".h...hhhhh......",
    ".ffhhhhhhhhh....",
    ".....hhhh..hhff.",
    ".....hhhh.......",
    ".....tttttt.....",
    "....ttt..ttt....",
    "....tt....tt....",
    "...www....www...",
    ".b............b.",
    "..bbbbbbbbbbbb..",
    "...oo......oo..." };
static void scr_drop(uint32_t from, uint32_t to)    /* it goes from here to there: one picture of both places */
{
    uint32_t w = to - from + SCR_DROP_W, x, y;      /* (to >= from; 196 x 16 at most) */
    for (y = 0; y < SCR_DROP_H; y++)
        for (x = 0; x < w; x++) {
            char k = x >= to - from ? SCR_DROP[y][x - (to - from)] : '.';
            scr_strip[y * w + x] = scr_swap(k == 'c' ? SCR_RGB(255u, 79u, 121u) : k == 'f' ? SCR_RGB(196u, 122u, 84u) : k == 'h' ? SCR_HI : k == 't' ? SCR_RGB(60u, 190u, 176u) : k == 'w' ? SCR_FG : k == 'b' ? SCR_BAR : k == 'o' ? SCR_SOFT : SCR_BG);
        }
    scr_window(from, SCR_DROP_Y, from + w - 1u, SCR_DROP_Y + SCR_DROP_H - 1u);
    scr_data(scr_strip, w * SCR_DROP_H * 2u);
}

static const char SCR_BOMB[16][17] = {              /* what waits at the end: b body, l its light, f fuse, s spark */
    "..............s.",
    "...........ff..s",
    "..........f..s..",
    ".........f......",
    "........bbb.....",
    ".......bbbb.....",
    "....bbbbbbb.....",
    "..bbbbbbbbbb....",
    "..bllbbbbbbbb...",
    ".bbllbbbbbbbb...",
    ".bbbbbbbbbbbb...",
    ".bbbbbbbbbbbb...",
    ".bbbbbbbbbbbb...",
    "..bbbbbbbbbb....",
    "..bbbbbbbbbb....",
    "....bbbbbb......" };
static void scr_scene(void)                         /* what does not move: the street, the bomb at the end */
{
    uint32_t i, x, y;
    for (i = 0; i < SCR_TUBES; i++)
        scr_tube(i, 0);
    scr_fill(4, SCR_TUBE_Y + 1u, 232, 1, SCR_HI);
    for (y = 0; y < 16u; y++)
        for (x = 0; x < 16u; x++) {
            char k = SCR_BOMB[y][x];
            scr_strip[y * 16u + x] = scr_swap(k == 'b' ? SCR_FG : k == 'l' ? SCR_SOFT : k == 'f' ? SCR_SOFT : k == 's' ? SCR_HI : SCR_BG);
        }
    scr_window(216, SCR_BAR_Y + SCR_BAR_H - 16u, 231, SCR_BAR_Y + SCR_BAR_H - 1u);
    scr_data(scr_strip, 512);
}

/* the waiting sweep: a piece of the empty bar, one step on */
static void scr_sweep_step(void)
{
    if (scr_sweep)
        scr_fill(SCR_BAR_X + scr_sweep - 1u, SCR_BAR_Y, SCR_SWEEP_W, SCR_BAR_H, SCR_TRACK);
    scr_sweep = scr_sweep && scr_sweep + SCR_SWEEP_STEP <= SCR_BAR_W - SCR_SWEEP_W + 1u ? scr_sweep + SCR_SWEEP_STEP : 1u;
    scr_fill(SCR_BAR_X + scr_sweep - 1u, SCR_BAR_Y, SCR_SWEEP_W, SCR_BAR_H, SCR_BAR);
}

static void scr_percent(uint32_t pc)                /* "0%" .. "100%" */
{
    char t[5], *p = t;
    if (pc >= 100u)
        *p++ = '1';
    if (pc >= 10u)
        *p++ = (char)('0' + pc / 10u % 10u);
    *p++ = (char)('0' + pc % 10u);
    *p++ = '%';
    *p = 0;
    scr_text(SCR_PC_Y, t, 2, 4, SCR_FG);
}

static void ldr_screen_init(void)
{
    uint32_t i, k;
    fm1_lcd_hw_init();                              /* pins, backlight on, SPI1 */
    fm1_delay_ms(20);
    for (i = 0; i < sizeof FM1_LCD_INIT; i += 2u + FM1_LCD_INIT[i + 1u]) {   /* the panel's setup */
        const uint8_t *c = &FM1_LCD_INIT[i];
        if (c[0] == FM1_LCD_INIT_WAIT) {
            fm1_delay_ms(c[2]);
            continue;
        }
        scr_cmd(c[0]);
        for (k = 0; k < c[1]; k++)                  /* to RAM first: the SPI DMA reads RAM only */
            scr_small[k] = c[2u + k];
        if (c[1])
            scr_data(scr_small, c[1]);
    }
    scr_fill(0, 0, 240, 240, SCR_BG);
    scr_logo();
    scr_scene();
    scr_lines("INSTALLING", "DO NOT UNPLUG", 1);
    scr_fill(SCR_BAR_X, SCR_BAR_Y, SCR_BAR_W, SCR_BAR_H, SCR_TRACK);
    scr_drop(SCR_BAR_X - 14u, SCR_BAR_X - 14u);
    scr_percent(0);
    scr_cmd(0x29);                                  /* DISPON */
    scr_on = 1;
}

/* the bar and the percentage only grow: a resumed install starts below what is shown and keeps it */
static void ldr_screen_progress(uint32_t done, uint32_t total)
{
    uint32_t px, pc;
    if (!scr_on || !total)
        return;
    if (!scr_armed && scr_sweep)                    /* the install starts: the sweep goes */
        scr_fill(SCR_BAR_X + scr_sweep - 1u, SCR_BAR_Y, SCR_SWEEP_W, SCR_BAR_H, SCR_TRACK);
    scr_armed = 1;
    px = done >= total ? SCR_BAR_W : done * SCR_BAR_W / total;     /* < 2^32: total <= 2 MiB */
    pc = done >= total ? 100u : done * 100u / total;
    if (px > scr_shown) {
        scr_fill(SCR_BAR_X + scr_shown, SCR_BAR_Y, px - scr_shown, SCR_BAR_H, SCR_BAR);
        scr_drop(SCR_BAR_X - 14u + scr_shown, SCR_BAR_X - 14u + px);
        scr_shown = px;
        for (; scr_lit < SCR_TUBES && scr_lit * SCR_BAR_W < px * SCR_TUBES; scr_lit++)
            scr_tube(scr_lit, 1);
    }
    if (pc > scr_pc) {
        scr_percent(pc);
        scr_pc = pc;
    }
}

/* a frame from the host (cheap: called for each one) */
static void ldr_screen_heard(void)
{
    scr_quiet = 0;
    if (scr_state == 1u) {
        scr_state = 0;
        scr_lines("INSTALLING", "DO NOT UNPLUG", 1);
    }
}

/* one USB poll (0.5 ms) without a frame: before the install the sweep steps; an install whose host stays silent 2 s is
 * shown lost, once */
static void ldr_screen_tick(void)
{
    if (!scr_on)
        return;
    if (!scr_armed) {
        if (++scr_wait >= SCR_SWEEP_POLLS) {
            scr_wait = 0;
            scr_sweep_step();
        }
        return;
    }
    if (scr_state || ++scr_quiet < SCR_LOST_POLLS)
        return;
    scr_state = 1;
    scr_lines("USB LOST", "RECONNECT THE CABLE", 1);
}

/* written and verified: the app starts next */
static void ldr_screen_done(void)
{
    if (!scr_on)
        return;
    ldr_screen_progress(1, 1);
    scr_state = 2;
    scr_lines("DONE", "RESTARTING", 0);
}
