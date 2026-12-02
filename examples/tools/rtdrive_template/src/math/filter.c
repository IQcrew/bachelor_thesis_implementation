//@[ filt_ma
#include "rtd/filter.h"

#include <string.h>

void ma_init(ma_filter_t *f)
{
    memset(f, 0, sizeof(*f));
}

q15_t ma_step(ma_filter_t *f, q15_t x)
{
    f->sum += x - f->buf[f->pos];
    f->buf[f->pos] = x;
    f->pos = (f->pos + 1u) % MA_LEN;
    return (q15_t)(f->sum / (int32_t)MA_LEN);
}
//@[ filt_iir

void lp_init(lp_filter_t *f, q15_t alpha)
{
    f->alpha = alpha;
    f->state = 0;
}

q15_t lp_step(lp_filter_t *f, q15_t x)
{
//@[ ..filt_iir_prec
    q15_t y = (q15_t)(f->state >> 16);

    y = q15_add(y, q15_mul(f->alpha, q15_sub(x, y)));
    f->state = (q31_t)y * 65536;
    return y;
//@]
//@[ filt_iir_prec
    /* keep the fraction, otherwise small steps are lost */
    int32_t diff = (int32_t)x - (f->state >> 16);

    f->state = q31_sat((int64_t)f->state + 2 * (int64_t)f->alpha * diff);
    return (q15_t)(f->state >> 16);
//@]
}
//@]
//@[ audio_biquad

void biquad_init(biquad_t *f, q15_t b0, q15_t b1, q15_t b2, q15_t a1, q15_t a2)
{
    memset(f, 0, sizeof(*f));
    f->b0 = b0;
    f->b1 = b1;
    f->b2 = b2;
    f->a1 = a1;
    f->a2 = a2;
}

q15_t biquad_step(biquad_t *f, q15_t x)
{
    int64_t acc = (int64_t)f->b0 * x
                + (int64_t)f->b1 * f->x1
                + (int64_t)f->b2 * f->x2
                - (int64_t)f->a1 * f->y1
                - (int64_t)f->a2 * f->y2;
    q15_t y = q15_sat((int32_t)(acc >> 14));

    f->x2 = f->x1;
    f->x1 = x;
//@[ ..biquad_ref
    f->y2 = f->y1;
    f->y1 = y;
//@]
//@[ biquad_ref..biquad_fix
    f->y1 = y;
    f->y2 = f->y1;
//@]
//@[ biquad_fix
    f->y2 = f->y1;
    f->y1 = y;
//@]
    return y;
}
//@]
//@]
