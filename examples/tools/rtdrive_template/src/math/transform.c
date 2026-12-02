//@[ tf_clarke
#include "rtd/transform.h"

#define ONE_BY_SQRT3 ((int32_t)18919)
//@[ tf_iclarke
#define SQRT3_BY_2   ((int32_t)28378)
//@]

void clarke(q15_t a, q15_t b, ab_frame_t *out)
{
    out->alpha = a;
    out->beta = q15_sat((((int32_t)a + 2 * (int32_t)b) * ONE_BY_SQRT3) >> 15);
}
//@[ tf_park

void park(const ab_frame_t *in, angle_t theta, dq_frame_t *out)
{
    int32_t s = q15_sin(theta);
    int32_t c = q15_cos(theta);

//@[ ..tf_round
    out->d = q15_sat((in->alpha * c + in->beta * s) >> 15);
    out->q = q15_sat((in->beta * c - in->alpha * s) >> 15);
//@]
//@[ tf_round
    out->d = q15_sat((in->alpha * c + in->beta * s + 0x4000) >> 15);
    out->q = q15_sat((in->beta * c - in->alpha * s + 0x4000) >> 15);
//@]
}
//@]
//@[ tf_ipark

void inv_park(const dq_frame_t *in, angle_t theta, ab_frame_t *out)
{
    int32_t s = q15_sin(theta);
    int32_t c = q15_cos(theta);

//@[ ..tf_round
    out->alpha = q15_sat((in->d * c - in->q * s) >> 15);
    out->beta = q15_sat((in->d * s + in->q * c) >> 15);
//@]
//@[ tf_round
    out->alpha = q15_sat((in->d * c - in->q * s + 0x4000) >> 15);
    out->beta = q15_sat((in->d * s + in->q * c + 0x4000) >> 15);
//@]
}
//@]
//@[ tf_iclarke

void inv_clarke(const ab_frame_t *in, abc_frame_t *out)
{
    int32_t half = -(int32_t)in->alpha / 2;
    int32_t rot = ((int32_t)in->beta * SQRT3_BY_2) >> 15;

    out->a = in->alpha;
    out->b = q15_sat(half + rot);
    out->c = q15_sat(half - rot);
}
//@]
//@]
