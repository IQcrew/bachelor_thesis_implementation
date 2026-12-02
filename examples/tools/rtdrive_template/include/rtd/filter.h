//@[ filt_ma
#ifndef RTD_FILTER_H
#define RTD_FILTER_H

#include "rtd/fixmath.h"

#define MA_LEN 8u

typedef struct {
    q15_t buf[MA_LEN];
    int32_t sum;
    uint32_t pos;
} ma_filter_t;

void ma_init(ma_filter_t *f);
q15_t ma_step(ma_filter_t *f, q15_t x);
//@[ filt_iir

/* y += alpha * (x - y) */
typedef struct {
    q15_t alpha;
    q31_t state;
} lp_filter_t;

void lp_init(lp_filter_t *f, q15_t alpha);
q15_t lp_step(lp_filter_t *f, q15_t x);
//@]
//@[ audio_biquad

/* Direct form 1 biquad, coefficients in Q14; a0 is 1. */
typedef struct {
    q15_t b0, b1, b2, a1, a2;
    q15_t x1, x2, y1, y2;
} biquad_t;

void biquad_init(biquad_t *f, q15_t b0, q15_t b1, q15_t b2, q15_t a1, q15_t a2);
q15_t biquad_step(biquad_t *f, q15_t x);
//@]

#endif
//@]
