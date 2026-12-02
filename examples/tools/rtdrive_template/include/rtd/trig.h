//@[ trig_sin
#ifndef RTD_TRIG_H
#define RTD_TRIG_H

#include "rtd/fixmath.h"

/* Angle: 65536 units are one full revolution. */
typedef uint16_t angle_t;

#define ANGLE_DEG(d) ((angle_t)(((int32_t)(d) * 65536) / 360))

q15_t q15_sin(angle_t a);
//@[ trig_cos
q15_t q15_cos(angle_t a);
//@]

#endif
//@]
