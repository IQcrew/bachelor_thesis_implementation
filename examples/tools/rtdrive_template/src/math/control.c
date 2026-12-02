//@[ pi_basic
#include "rtd/control.h"

void pi_init(pi_ctrl_t *pi, q15_t kp, q15_t ki)
{
    pi->kp = kp;
    pi->ki = ki;
//@[ pi_shift
    pi->kp_shift = 0;
//@]
//@[ pi_limits
    pi->out_min = Q15_MIN;
    pi->out_max = Q15_MAX;
//@]
    pi_reset(pi);
}

void pi_reset(pi_ctrl_t *pi)
{
    pi->integ = 0;
}
//@[ pi_limits

void pi_set_limits(pi_ctrl_t *pi, q15_t lo, q15_t hi)
{
    pi->out_min = lo;
    pi->out_max = hi;
}
//@]

q15_t pi_step(pi_ctrl_t *pi, q15_t error)
{
//@[ ..pi_shift
    int32_t p = ((int32_t)pi->kp * error) >> 15;
//@]
//@[ pi_shift
    int32_t p = (((int32_t)pi->kp * error) >> 15) * (1 << pi->kp_shift);
//@]
    int32_t out;

    pi->integ = q31_sat((int64_t)pi->integ + 2 * (int64_t)pi->ki * error);
//@[ pi_windup..pi_refactor
    /* anti-windup: the integrator never leaves the output range */
    if (pi->integ > (q31_t)pi->out_max * 65536) {
        pi->integ = (q31_t)pi->out_max * 65536;
    }
    if (pi->integ < (q31_t)pi->out_min * 65536) {
        pi->integ = (q31_t)pi->out_min * 65536;
    }
//@]
//@[ pi_windup_fix
    /* the output clamp alone does not stop the integrator from winding up */
    if (pi->integ > (q31_t)pi->out_max * 65536) {
        pi->integ = (q31_t)pi->out_max * 65536;
    } else if (pi->integ < (q31_t)pi->out_min * 65536) {
        pi->integ = (q31_t)pi->out_min * 65536;
    }
//@]
    out = p + (pi->integ >> 16);
//@[ ..pi_limits
    return q15_sat(out);
//@]
//@[ pi_limits..pi_refactor
    if (out > pi->out_max) {
        return pi->out_max;
    }
    if (out < pi->out_min) {
        return pi->out_min;
    }
    return (q15_t)out;
//@]
//@[ pi_refactor
    return q15_clamp(q15_sat(out), pi->out_min, pi->out_max);
//@]
}
//@[ ramp

void ramp_init(ramp_t *r, q15_t start, q15_t step)
{
    r->value = start;
    r->step = step;
}

q15_t ramp_step(ramp_t *r, q15_t target)
{
    int32_t diff = (int32_t)target - r->value;

    if (diff > r->step) {
        r->value = (q15_t)(r->value + r->step);
    } else if (diff < -r->step) {
        r->value = (q15_t)(r->value - r->step);
    } else {
        r->value = target;
    }
    return r->value;
}
//@]
//@]
