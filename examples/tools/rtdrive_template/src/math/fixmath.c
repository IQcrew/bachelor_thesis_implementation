//@[ q_add
#include "rtd/fixmath.h"

q15_t q15_sat(int32_t x)
{
    if (x > Q15_MAX) {
        return Q15_MAX;
    }
    if (x < Q15_MIN) {
        return Q15_MIN;
    }
    return (q15_t)x;
}

q15_t q15_add(q15_t a, q15_t b)
{
    return q15_sat((int32_t)a + b);
}

q15_t q15_sub(q15_t a, q15_t b)
{
    return q15_sat((int32_t)a - b);
}
//@[ q_mul

//@[ ..q_mul_round
q15_t q15_mul(q15_t a, q15_t b)
{
    return q15_sat(((int32_t)a * b) >> 15);
}
//@]
//@[ q_mul_round..q_mul_fix
q15_t q15_mul(q15_t a, q15_t b)
{
    /* round to nearest */
    return (q15_t)(((int32_t)a * b + 0x4000) >> 15);
}
//@]
//@[ q_mul_fix
q15_t q15_mul(q15_t a, q15_t b)
{
    /* round to nearest; -1 * -1 does not fit and has to saturate */
    return q15_sat(((int32_t)a * b + 0x4000) >> 15);
}
//@]
//@]
//@[ q_negabs

q15_t q15_neg(q15_t a)
{
    return (a == Q15_MIN) ? Q15_MAX : (q15_t)-a;
}

q15_t q15_abs(q15_t a)
{
    return (a < 0) ? q15_neg(a) : a;
}
//@]
//@[ q_div

q15_t q15_div(q15_t a, q15_t b)
{
    if (b == 0) {
        return (a < 0) ? Q15_MIN : Q15_MAX;
    }
    return q15_sat(((int32_t)a * 32768) / b);
}
//@]
//@[ q_clamp

q15_t q15_clamp(q15_t x, q15_t lo, q15_t hi)
{
    if (x < lo) {
        return lo;
    }
    return (x > hi) ? hi : x;
}
//@]
//@[ q31

q31_t q31_sat(int64_t x)
{
    if (x > Q31_MAX) {
        return Q31_MAX;
    }
    if (x < Q31_MIN) {
        return Q31_MIN;
    }
    return (q31_t)x;
}

q31_t q31_add(q31_t a, q31_t b)
{
    return q31_sat((int64_t)a + b);
}

q31_t q31_mul(q31_t a, q31_t b)
{
    return q31_sat(((int64_t)a * b) >> 31);
}
//@]
//@[ q_conv

q31_t q15_to_q31(q15_t a)
{
    return (q31_t)((uint32_t)(uint16_t)a << 16);
}

//@[ ..q_conv_round
q15_t q31_to_q15(q31_t a)
{
    return (q15_t)(a >> 16);
}
//@]
//@[ q_conv_round
q15_t q31_to_q15(q31_t a)
{
    return q15_sat((int32_t)(((int64_t)a + 0x8000) >> 16));
}
//@]
//@]
//@[ q_sqrt

q15_t q15_sqrt(q15_t a)
{
    uint32_t x;
    uint32_t res = 0;
    uint32_t bit = 1u << 30;

    if (a <= 0) {
        return 0;
    }
    x = (uint32_t)a << 15;
    while (bit > x) {
        bit >>= 2;
    }
    while (bit != 0) {
        if (x >= res + bit) {
            x -= res + bit;
            res = (res >> 1) + bit;
        } else {
            res >>= 1;
        }
        bit >>= 2;
    }
    return (q15_t)res;
}
//@]
//@]
