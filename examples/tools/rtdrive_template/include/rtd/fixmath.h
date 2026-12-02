//@[ q_add
#ifndef RTD_FIXMATH_H
#define RTD_FIXMATH_H

#include "rtd/types.h"

typedef int16_t q15_t;
//@[ q31
typedef int32_t q31_t;
//@]

#define Q15_MAX ((q15_t)32767)
#define Q15_MIN ((q15_t)-32768)
//@[ q31

#define Q31_MAX ((q31_t)INT32_MAX)
#define Q31_MIN ((q31_t)INT32_MIN)
//@]
//@[ q_macro

/* Constant from a real number in [-1, 1). */
#define Q15(x) ((q15_t)((x) >= 0.999969 ? 32767 : (x) * 32768.0))
//@]

q15_t q15_sat(int32_t x);
q15_t q15_add(q15_t a, q15_t b);
q15_t q15_sub(q15_t a, q15_t b);
//@[ q_mul
q15_t q15_mul(q15_t a, q15_t b);
//@]
//@[ q_negabs
q15_t q15_neg(q15_t a);
q15_t q15_abs(q15_t a);
//@]
//@[ q_div
/* a / b, saturated. Division by zero returns the signed maximum. */
q15_t q15_div(q15_t a, q15_t b);
//@]
//@[ q_clamp
q15_t q15_clamp(q15_t x, q15_t lo, q15_t hi);
//@]
//@[ q31
q31_t q31_sat(int64_t x);
q31_t q31_add(q31_t a, q31_t b);
q31_t q31_mul(q31_t a, q31_t b);
//@]
//@[ q_conv
q31_t q15_to_q31(q15_t a);
q15_t q31_to_q15(q31_t a);
//@]
//@[ q_sqrt
/* Square root of a non-negative Q15 value; negative input gives 0. */
q15_t q15_sqrt(q15_t a);
//@]

#endif
//@]
