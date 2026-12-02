//@[ motor_state
#include "rtd/motor.h"

#include <string.h>

#include "rtd/pwm.h"
//@[ motor_isr
#include "rtd/adc.h"

static motor_t *s_motor;
static q15_t s_ia;
//@]
//@[ motor_align
#define ALIGN_STEPS   200u
#define ALIGN_CURRENT 3000
//@]

void motor_init(motor_t *m)
{
    memset(m, 0, sizeof(*m));
    pi_init(&m->pi_d, 8000, 400);
    pi_init(&m->pi_q, 8000, 400);
    pi_set_limits(&m->pi_d, -14000, 14000);
    pi_set_limits(&m->pi_q, -14000, 14000);
//@[ motor_speed
    pi_init(&m->pi_speed, 16000, 300);
    m->pi_speed.kp_shift = 2;
    pi_set_limits(&m->pi_speed, -8000, 8000);
    ramp_init(&m->speed_ramp, 0, 40);
//@]
//@[ motor_overcurrent
    m->current_limit = 24000;
//@]
    m->state = MOTOR_IDLE;
}

void motor_start(motor_t *m)
{
    if (m->state != MOTOR_IDLE) {
        return;
    }
    pi_reset(&m->pi_d);
    pi_reset(&m->pi_q);
//@[ motor_speed
    pi_reset(&m->pi_speed);
    ramp_init(&m->speed_ramp, 0, 40);
    m->last_pos = (uint16_t)reg_read(&ENC0->POS);
//@]
//@[ ..motor_align
    m->state = MOTOR_RUN;
//@]
//@[ motor_align
    m->align_left = ALIGN_STEPS;
    m->state = MOTOR_ALIGN;
//@]
    pwm_set_duties(16384, 16384, 16384);
    pwm_output_enable(true);
}

void motor_stop(motor_t *m)
{
//@[ motor_fault
    if (m->state == MOTOR_FAULT) {
        return;
    }
//@]
    pwm_output_enable(false);
    m->state = MOTOR_IDLE;
}
//@[ motor_current

void motor_current_loop(motor_t *m, q15_t ia, q15_t ib, angle_t theta)
{
    ab_frame_t i_ab;
    ab_frame_t v_ab;
    dq_frame_t v_dq;
    dq_frame_t ref = m->i_ref;
    duty3_t duty;

//@[ ..motor_align
    if (m->state != MOTOR_RUN) {
        return;
    }
//@]
//@[ motor_align
    if (m->state == MOTOR_ALIGN) {
        /* pull the rotor to angle zero with a d-axis current */
        theta = 0;
        ref.d = ALIGN_CURRENT;
        ref.q = 0;
        if (m->align_left > 0u) {
            m->align_left--;
        } else {
            m->state = MOTOR_RUN;
            pi_reset(&m->pi_d);
            pi_reset(&m->pi_q);
        }
    } else if (m->state != MOTOR_RUN) {
        return;
    }
//@]
//@[ motor_overcurrent
    if (q15_abs(ia) > m->current_limit || q15_abs(ib) > m->current_limit) {
        motor_fault(m);
        return;
    }
//@]

    clarke(ia, ib, &i_ab);
    park(&i_ab, theta, &m->i_meas);
    v_dq.d = pi_step(&m->pi_d, q15_sub(ref.d, m->i_meas.d));
    v_dq.q = pi_step(&m->pi_q, q15_sub(ref.q, m->i_meas.q));
    inv_park(&v_dq, theta, &v_ab);
//@[ motor_vlimit
    svm_limit(&v_ab, 16000);
//@]
    svm_duties(&v_ab, &duty);
    pwm_set_duties(duty.a, duty.b, duty.c);
}
//@]
//@[ motor_isr

static q15_t code_to_current(uint16_t code)
{
    /* 12 bit converter, mid scale is zero current */
    return q15_sat(((int32_t)code - MOTOR_ADC_ZERO) * 16);
}

static void on_adc(uint32_t ch, uint16_t value)
{
    if (ch == MOTOR_ADC_IA) {
        s_ia = code_to_current(value);
    } else if (ch == MOTOR_ADC_IB) {
        /* channel B finishes last: both currents are fresh */
        motor_current_loop(s_motor, s_ia, code_to_current(value),
                           (angle_t)reg_read(&ENC0->POS));
    }
}
//@[ motor_fault

static void on_pwm_fault(void)
{
    motor_fault(s_motor);
}
//@]

void motor_attach(motor_t *m)
{
    s_motor = m;
    (void)adc_select(BIT(MOTOR_ADC_IA) | BIT(MOTOR_ADC_IB));
    adc_set_callback(on_adc);
    adc_enable_hw_trigger();
//@[ motor_fault
    pwm_set_fault_callback(on_pwm_fault);
//@]
}
//@]
//@[ motor_speed

void motor_set_speed(motor_t *m, q15_t speed)
{
    m->speed_target = speed;
}

void motor_speed_loop(motor_t *m)
{
    uint16_t pos = (uint16_t)reg_read(&ENC0->POS);
    /* signed difference handles the wrap of the position counter */
    int16_t delta = (int16_t)(uint16_t)(pos - m->last_pos);
    q15_t reference;

    m->last_pos = pos;
    if (m->state != MOTOR_RUN) {
        return;
    }
    m->speed_meas = q15_sat((int32_t)delta * 4);
    reference = ramp_step(&m->speed_ramp, m->speed_target);
    m->i_ref.d = 0;
    m->i_ref.q = pi_step(&m->pi_speed, q15_sub(reference, m->speed_meas));
}
//@]
//@[ motor_fault

void motor_fault(motor_t *m)
{
//@[ ..motor_fault_ref
    pwm_output_enable(false);
    m->state = MOTOR_FAULT;
//@]
//@[ motor_fault_ref..motor_fault_fix
    /* the PWM fault handler already switches the outputs off */
    m->state = MOTOR_FAULT;
//@]
//@[ motor_fault_fix
    /* software faults reach here too, so always switch the outputs off */
    pwm_output_enable(false);
    m->state = MOTOR_FAULT;
//@]
}

bool motor_clear_fault(motor_t *m)
{
    if (m->state != MOTOR_FAULT || !pwm_clear_fault()) {
        return false;
    }
    m->state = MOTOR_IDLE;
    return true;
}
//@]
//@]
