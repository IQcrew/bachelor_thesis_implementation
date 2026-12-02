//@[ svm_duty
#include "rtd/svm.h"

#define DUTY_HALF 16384

void svm_duties(const ab_frame_t *v, duty3_t *out)
{
    abc_frame_t p;
    int32_t max;
    int32_t min;
    int32_t offset;

    inv_clarke(v, &p);
//@[ ..svm_cleanup
    max = p.a;
    if (p.b > max) { max = p.b; }
    if (p.c > max) { max = p.c; }
    min = p.a;
    if (p.b < min) { min = p.b; }
    if (p.c < min) { min = p.c; }
//@]
//@[ svm_cleanup..svm_fix
    max = (p.a > p.b) ? p.a : p.b;
    min = (p.a > p.b) ? p.b : p.a;
    max = (p.c > max) ? p.c : max;
//@]
//@[ svm_fix
    max = (p.a > p.b) ? p.a : p.b;
    min = (p.a > p.b) ? p.b : p.a;
    max = (p.c > max) ? p.c : max;
    min = (p.c < min) ? p.c : min;
//@]

    /* centre the three phases (min-max injection) */
    offset = -(max + min) / 2;
    out->a = q15_sat(DUTY_HALF + p.a + offset);
    out->b = q15_sat(DUTY_HALF + p.b + offset);
    out->c = q15_sat(DUTY_HALF + p.c + offset);
//@[ svm_clip
    out->a = q15_clamp(out->a, 0, Q15_MAX);
    out->b = q15_clamp(out->b, 0, Q15_MAX);
    out->c = q15_clamp(out->c, 0, Q15_MAX);
//@]
}
//@[ svm_sector

uint8_t svm_sector(const ab_frame_t *v)
{
    abc_frame_t p;
    uint8_t code;
    static const uint8_t map[8] = { 0, 6, 2, 1, 4, 5, 3, 0 };

    inv_clarke(v, &p);
    code = (uint8_t)(((p.a > p.b) ? 1u : 0u)
                     | ((p.b > p.c) ? 2u : 0u)
                     | ((p.c > p.a) ? 4u : 0u));
    return map[code];
}
//@]
//@[ svm_limit

void svm_limit(ab_frame_t *v, q15_t max_len)
{
    int32_t sq = ((int32_t)v->alpha * v->alpha + (int32_t)v->beta * v->beta) >> 15;
    q15_t len = q15_sqrt(q15_sat(sq));
    q15_t k;

    if (len <= max_len) {
        return;
    }
    k = q15_div(max_len, len);
    v->alpha = q15_mul(v->alpha, k);
    v->beta = q15_mul(v->beta, k);
}
//@]
//@]
