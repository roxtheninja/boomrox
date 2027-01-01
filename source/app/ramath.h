/* SPDX-License-Identifier: MPL-2.0 */
/* fm1-base's fastmath.h (Charles Vestal and others), the same arithmetic, for the sound's code: RAM code calls only RAM code, and a helper the compiler keeps
 * apart would otherwise be one in the flash. Used under its own names while engine.h and what it includes are read; RM_END gives the names back */
#pragma once
#include "fastmath.h"
static inline __attribute__((always_inline)) float rm_fabsf(float x) { fm_bits_t b; b.f = x; b.u &= 0x7FFFFFFFu; return b.f; }
static inline __attribute__((always_inline)) float rm_minf(float a, float b) { return a < b ? a : b; }
static inline __attribute__((always_inline)) float rm_maxf(float a, float b) { return a > b ? a : b; }
static inline __attribute__((always_inline)) float rm_clampf(float x, float lo, float hi) { return x < lo ? lo : x > hi ? hi : x; }
static inline __attribute__((always_inline)) float rm_floorf(float x)
{
    int32_t i = (int32_t)x;
    float f = (float)i;
    return f > x ? f - 1.0f : f;
}
static inline __attribute__((always_inline)) float rm_exp2_nf(int32_t n, float f)
{
    fm_bits_t b;
    float p;
    if (n < -126)
        return 0.0f;                 /* flush instead of a denormal */
    p = 1.534580891e-04f;            /* 2^f on [-0.5, 0.5]: degree 6, fitted (tools/fit_fastmath.py) */
    p = p * f + 1.339993158e-03f;
    p = p * f + 9.618488972e-03f;
    p = p * f + 5.550328776e-02f;
    p = p * f + 2.402264689e-01f;
    p = p * f + 6.931472057e-01f;
    p = p * f + 1.0f;
    b.f = p;
    b.i += n << 23;
    return b.f;
}
static PLAT_RAM_CODE float rm_exp2f(float x)
{
    float fl;
    if (x < -126.0f)
        return 0.0f;
    if (x > 127.0f)
        x = 127.0f;
    fl = rm_floorf(x + 0.5f);
    return rm_exp2_nf((int32_t)fl, x - fl);
}
static PLAT_RAM_CODE float rm_expf(float x)
{
    float n;
    if (x < -87.3f)
        return 0.0f;
    if (x > 88.7f)
        x = 88.7f;
    n = rm_floorf(x * FM_LOG2E + 0.5f);
    x = (x - n * 0.693145752f) - n * 1.42860677e-6f;      /* ln2 split: hi has 16 bits */
    return rm_exp2_nf((int32_t)n, x * FM_LOG2E);            /* |x log2e| <= 0.5 */
}
static PLAT_RAM_CODE float rm_log2f(float x)
{
    fm_bits_t b;
    float m, t, t2, p;
    int32_t e;
    b.f = x;
    if (b.i <= 0)
        return -127.0f;
    e = ((b.i >> 23) & 0xFF) - 127;
    b.i = (b.i & 0x007FFFFF) | 0x3F800000;     /* mantissa in [1, 2) */
    m = b.f;
    if (m > 1.41421356f) {                     /* centre on 1: m in [0.707, 1.414) */
        m *= 0.5f;
        e += 1;
    }
    /* log2(m) = 2/ln2 * atanh(t), t = (m-1)/(m+1), |t| <= 0.1716 */
    t = (m - 1.0f) / (m + 1.0f);
    t2 = t * t;
    p = 3.428278367e-01f;                       /* odd polynomial in t, fitted */
    p = p * t2 + 4.115337810e-01f;
    p = p * t2 + 5.770866525e-01f;
    p = p * t2 + 9.617966483e-01f;
    p = p * t2 + 2.885390082e+00f;
    return (float)e + p * t;
}
static PLAT_RAM_CODE float rm_logf(float x) { return rm_log2f(x) * FM_LN2; }
static PLAT_RAM_CODE float rm_powf(float x, float y)
{
    if (x <= 0.0f)
        return 0.0f;
    return rm_exp2f(y * rm_log2f(x));
}
static PLAT_RAM_CODE float rm_tanhf(float x)
{
    float a = rm_fabsf(x), e, r;
    if (a < 0.0004f)
        return x;                                /* tanh x = x - x^3/3: below float resolution here */
    if (a < 0.5f) {                              /* Taylor to x^13: the next term is 4e-8 at 0.5. No exp2, */
        float z = x * x;                         /* no divide: most clippers spend most samples here */
        return x * (1.0f + z * (-0.333333333f + z * (0.133333333f + z * (-0.0539682540f + z * (0.0218694885f +
                    z * (-0.00886323552f + z * 0.00359212803f))))));
    }
    if (a > 9.0f)
        return x > 0.0f ? 1.0f : -1.0f;
    e = rm_exp2f(2.0f * FM_LOG2E * a);
    r = 1.0f - 2.0f / (e + 1.0f);
    return x > 0.0f ? r : -r;
}
static PLAT_RAM_CODE float rm_sin_pi(float x)
{
    float x2 = x * x, p;
    p = 1.345176048e-10f;                      /* degree 13, fitted */
    p = p * x2 - 2.467706523e-08f;
    p = p * x2 + 2.752946668e-06f;
    p = p * x2 - 1.984015614e-04f;
    p = p * x2 + 8.333310417e-03f;
    p = p * x2 - 1.666666459e-01f;
    p = p * x2 + 9.999999946e-01f;
    return p * x;
}
static inline __attribute__((always_inline)) float rm_wrap_pi(float x)                /* to [-pi, pi), 2pi in three parts */
{
    float k = rm_floorf(x * (1.0f / FM_TWO_PI) + 0.5f);
    return ((x - k * 6.28125f) - k * 1.9353071693331003e-3f) - k * 1.0253131561401567e-11f;
}
static PLAT_RAM_CODE float rm_sinf(float x) { return rm_sin_pi(rm_wrap_pi(x)); }
static PLAT_RAM_CODE float rm_cosf(float x)
{
    float r = rm_wrap_pi(x) + 0.5f * FM_PI;          /* reduce first: adding pi/2 to a big x loses bits */
    if (r >= FM_PI)
        r -= FM_TWO_PI;
    return rm_sin_pi(r);
}
static PLAT_RAM_CODE float rm_tanf(float x)
{
    float a = rm_fabsf(x), c = (1.57079637f - a) - 4.37113883e-8f;
    return rm_sin_pi(x) / rm_sin_pi(c);
}
static PLAT_RAM_CODE float rm_sin_turns(float ph)
{
    float x = ph - rm_floorf(ph + 0.5f);          /* [-0.5, 0.5) */
    return rm_sin_pi(x * FM_TWO_PI);
}
static PLAT_RAM_CODE float rm_sqrtf(float x)
{
    fm_bits_t b;
    float y;
    if (x <= 0.0f)
        return 0.0f;
    b.f = x;
    b.u = 0x5F375A86u - (b.u >> 1);              /* 1/sqrt seed, then Newton x3 */
    y = b.f;
    y = y * (1.5f - 0.5f * x * y * y);
    y = y * (1.5f - 0.5f * x * y * y);
    y = y * (1.5f - 0.5f * x * y * y);
    return x * y;
}
static inline __attribute__((always_inline)) float rm_flush(float x) { return rm_fabsf(x) < 1e-20f ? 0.0f : x; }
static inline __attribute__((always_inline)) int32_t rm_clamp(int32_t v, int32_t lo, int32_t hi) { return v < lo ? lo : v > hi ? hi : v; }
#define clamp rm_clamp
#define fm_fabsf rm_fabsf
#define fm_minf rm_minf
#define fm_maxf rm_maxf
#define fm_clampf rm_clampf
#define fm_floorf rm_floorf
#define fm_exp2_nf rm_exp2_nf
#define fm_wrap_pi rm_wrap_pi
#define fm_flush rm_flush
#define fm_exp2f rm_exp2f
#define fm_expf rm_expf
#define fm_log2f rm_log2f
#define fm_sin_pi rm_sin_pi
#define fm_sinf rm_sinf
#define fm_cosf rm_cosf
#define fm_tanf rm_tanf
#define fm_sin_turns rm_sin_turns
#define fm_sqrtf rm_sqrtf
#define fm_logf rm_logf
#define fm_powf rm_powf
#define fm_tanhf rm_tanhf
