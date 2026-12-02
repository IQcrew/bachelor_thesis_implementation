//@[ tf_clarke
#ifndef RTD_TRANSFORM_H
#define RTD_TRANSFORM_H

#include "rtd/fixmath.h"
//@[ tf_park
#include "rtd/trig.h"
//@]

typedef struct { q15_t alpha; q15_t beta; } ab_frame_t;
//@[ tf_park
typedef struct { q15_t d; q15_t q; } dq_frame_t;
//@]
//@[ tf_iclarke
typedef struct { q15_t a; q15_t b; q15_t c; } abc_frame_t;
//@]

/* Phase currents a and b (c = -a - b) to the stationary frame. */
void clarke(q15_t a, q15_t b, ab_frame_t *out);
//@[ tf_park
void park(const ab_frame_t *in, angle_t theta, dq_frame_t *out);
//@]
//@[ tf_ipark
void inv_park(const dq_frame_t *in, angle_t theta, ab_frame_t *out);
//@]
//@[ tf_iclarke
void inv_clarke(const ab_frame_t *in, abc_frame_t *out);
//@]

#endif
//@]
