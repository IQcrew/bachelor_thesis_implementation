//@[ pi_basic
#ifndef RTD_CONTROL_H
#define RTD_CONTROL_H

#include "rtd/fixmath.h"

typedef struct {
    q15_t kp;
    q15_t ki;
//@[ pi_shift
    uint8_t kp_shift;   /* effective gain is kp * 2^kp_shift */
//@]
    q31_t integ;
//@[ pi_limits
    q15_t out_min;
    q15_t out_max;
//@]
} pi_ctrl_t;

void pi_init(pi_ctrl_t *pi, q15_t kp, q15_t ki);
void pi_reset(pi_ctrl_t *pi);
q15_t pi_step(pi_ctrl_t *pi, q15_t error);
//@[ pi_limits
void pi_set_limits(pi_ctrl_t *pi, q15_t lo, q15_t hi);
//@]
//@[ ramp

typedef struct {
    q15_t value;
    q15_t step;
} ramp_t;

void ramp_init(ramp_t *r, q15_t start, q15_t step);
/* Move one step towards the target and return the new value. */
q15_t ramp_step(ramp_t *r, q15_t target);
//@]

#endif
//@]
