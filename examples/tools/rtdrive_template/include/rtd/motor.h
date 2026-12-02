//@[ motor_state
#ifndef RTD_MOTOR_H
#define RTD_MOTOR_H

#include "rtd/control.h"
#include "rtd/svm.h"

typedef enum {
    MOTOR_IDLE = 0,
//@[ motor_align
    MOTOR_ALIGN,
//@]
    MOTOR_RUN,
    MOTOR_FAULT
} motor_state_t;

/* ADC channels and the code that means zero current. */
#define MOTOR_ADC_IA   0u
#define MOTOR_ADC_IB   1u
#define MOTOR_ADC_ZERO 2048

typedef struct {
    motor_state_t state;
    pi_ctrl_t pi_d;
    pi_ctrl_t pi_q;
    dq_frame_t i_ref;
    dq_frame_t i_meas;
//@[ motor_align
    uint32_t align_left;
//@]
//@[ motor_speed
    pi_ctrl_t pi_speed;
    ramp_t speed_ramp;
    q15_t speed_target;
    q15_t speed_meas;
    uint16_t last_pos;
//@]
//@[ motor_overcurrent
    q15_t current_limit;
//@]
} motor_t;

void motor_init(motor_t *m);
void motor_start(motor_t *m);
void motor_stop(motor_t *m);
//@[ motor_current
/* One current loop step; currents in Q15 of the full scale current. */
void motor_current_loop(motor_t *m, q15_t ia, q15_t ib, angle_t theta);
//@]
//@[ motor_isr
/* Connect the loops to the ADC, PWM and timer interrupts. */
void motor_attach(motor_t *m);
//@]
//@[ motor_speed
void motor_set_speed(motor_t *m, q15_t speed);
void motor_speed_loop(motor_t *m);
//@]
//@[ motor_fault
void motor_fault(motor_t *m);
bool motor_clear_fault(motor_t *m);
//@]

#endif
//@]
