//@[ pwm_init
#ifndef RTD_PWM_H
#define RTD_PWM_H

#include "rtd/periph.h"
//@[ pwm_duty
#include "rtd/fixmath.h"
//@]

rtd_status_t pwm_init(uint32_t clock_hz, uint32_t pwm_hz);
void pwm_start(void);
void pwm_stop(void);
void pwm_output_enable(bool enable);
//@[ pwm_duty
/* Duty in Q15, applied at the next period boundary. */
rtd_status_t pwm_set_duty(uint32_t phase, q15_t duty);
//@]
//@[ pwm_three
void pwm_set_duties(q15_t a, q15_t b, q15_t c);
//@]
//@[ pwm_deadtime
rtd_status_t pwm_set_deadtime_ns(uint32_t ns, uint32_t clock_hz);
//@]
//@[ pwm_center
void pwm_set_center_aligned(bool center);
//@]
//@[ pwm_fault
typedef void (*pwm_callback_t)(void);

void pwm_set_fault_callback(pwm_callback_t cb);
void pwm_fault_isr(void);
bool pwm_clear_fault(void);
//@]
//@[ pwm_reload
void pwm_set_reload_callback(pwm_callback_t cb);
void pwm_reload_isr(void);
//@]

#endif
//@]
