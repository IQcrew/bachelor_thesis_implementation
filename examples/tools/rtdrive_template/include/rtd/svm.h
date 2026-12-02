//@[ svm_duty
#ifndef RTD_SVM_H
#define RTD_SVM_H

#include "rtd/transform.h"

/* Duty cycles in Q15: 0 is always off, Q15_MAX always on. */
typedef struct { q15_t a; q15_t b; q15_t c; } duty3_t;

void svm_duties(const ab_frame_t *v, duty3_t *out);
//@[ svm_sector
/* Sector 1..6 of the voltage vector; 0 for the zero vector. */
uint8_t svm_sector(const ab_frame_t *v);
//@]
//@[ svm_limit
/* Scale a voltage vector down to the given length, keeping its direction. */
void svm_limit(ab_frame_t *v, q15_t max_len);
//@]

#endif
//@]
