//@[ motor_state
#include "mock_hw.h"
//@[ motor_isr
#include "rtd/irq.h"
//@]
#include "rtd/motor.h"
#include "rtd/pwm.h"
#include "rtd_test.h"

static motor_t s_m;

static void setup(void)
{
    mock_reset();
    (void)pwm_init(48000000u, 20000u);
    pwm_start();
    motor_init(&s_m);
//@[ motor_isr
    motor_attach(&s_m);
//@]
}
//@[ motor_current

static void skip_alignment(void)
{
//@[ motor_align
    int i;

    for (i = 0; i < 1000 && s_m.state == MOTOR_ALIGN; i++) {
        motor_current_loop(&s_m, 0, 0, 0);
    }
//@]
}
//@]

static void test_start_and_stop(void)
{
    setup();
    motor_start(&s_m);
    T_EQ(PWM_OUTEN_ALL, PWM0->OUTEN);
    T_ASSERT(s_m.state != MOTOR_IDLE);
    motor_stop(&s_m);
    T_EQ(MOTOR_IDLE, s_m.state);
    T_EQ(0, PWM0->OUTEN);
}
//@[ motor_current

static void test_zero_reference_gives_centred_duties(void)
{
    setup();
    motor_start(&s_m);
    skip_alignment();
    motor_current_loop(&s_m, 0, 0, 1000);
    mock_pwm_period();
    T_NEAR(1200, PWM0->VALA[0], 2);
    T_NEAR(1200, PWM0->VALA[1], 2);
    T_NEAR(1200, PWM0->VALA[2], 2);
}

static void test_q_current_request_moves_voltage(void)
{
    setup();
    motor_start(&s_m);
    skip_alignment();
    s_m.i_ref.q = 5000;
    motor_current_loop(&s_m, 0, 0, 0);
    mock_pwm_period();
    /* positive q voltage at angle 0: phase b above phase c */
    T_ASSERT(PWM0->VALA[1] > PWM0->VALA[2]);
}

static void test_idle_motor_ignores_current_loop(void)
{
    setup();
    motor_current_loop(&s_m, 1000, 1000, 0);
    T_EQ(0, PWM0->VAL[0]);
}
//@]
//@[ motor_align

static void test_alignment_ends_in_run(void)
{
    int i;

    setup();
    motor_start(&s_m);
    T_EQ(MOTOR_ALIGN, s_m.state);
    for (i = 0; i < 250; i++) {
        motor_current_loop(&s_m, 0, 0, 12345);
    }
    T_EQ(MOTOR_RUN, s_m.state);
}
//@]
//@[ motor_isr

static void test_adc_interrupt_drives_loop(void)
{
    setup();
    motor_start(&s_m);
    skip_alignment();
    mock_adc_set_input(MOTOR_ADC_IA, MOTOR_ADC_ZERO + 100);
    mock_adc_set_input(MOTOR_ADC_IB, MOTOR_ADC_ZERO - 50);
    ENC0->POS = 0;
    mock_adc_trigger();
    (void)irq_dispatch();
    T_NEAR(1600, s_m.i_meas.d, 3);
    T_NEAR(0, s_m.i_meas.q, 3);
}
//@]
//@[ motor_speed

static void test_speed_loop_asks_for_torque(void)
{
    int i;

    setup();
    motor_start(&s_m);
    skip_alignment();
    motor_set_speed(&s_m, 4000);
    for (i = 0; i < 20; i++) {
        motor_speed_loop(&s_m);
    }
    T_ASSERT(s_m.i_ref.q > 0);
}

static void test_speed_measurement_handles_wrap(void)
{
    setup();
    ENC0->POS = 65500u;
    motor_start(&s_m);
    skip_alignment();
    ENC0->POS = 100u;
    motor_speed_loop(&s_m);
    T_EQ(544, s_m.speed_meas);
}
//@]
//@[ motor_fault

static void test_pwm_fault_stops_motor(void)
{
    setup();
    motor_start(&s_m);
    mock_pwm_trip_fault();
    (void)irq_dispatch();
    T_EQ(MOTOR_FAULT, s_m.state);
    T_EQ(0, PWM0->OUTEN);
    motor_stop(&s_m);
    T_EQ(MOTOR_FAULT, s_m.state);
    T_ASSERT(motor_clear_fault(&s_m));
    T_EQ(MOTOR_IDLE, s_m.state);
}
//@]
//@[ motor_overcurrent

static void test_overcurrent_trips(void)
{
    setup();
    motor_start(&s_m);
    skip_alignment();
    motor_current_loop(&s_m, 30000, -15000, 0);
    T_EQ(MOTOR_FAULT, s_m.state);
    T_EQ(0, PWM0->OUTEN);
}
//@]

int main(int argc, char **argv)
{
    t_init(argc, argv);
    T_RUN(test_start_and_stop);
//@[ motor_current
    T_RUN(test_zero_reference_gives_centred_duties);
    T_RUN(test_q_current_request_moves_voltage);
    T_RUN(test_idle_motor_ignores_current_loop);
//@]
//@[ motor_align
    T_RUN(test_alignment_ends_in_run);
//@]
//@[ motor_isr
    T_RUN(test_adc_interrupt_drives_loop);
//@]
//@[ motor_speed
    T_RUN(test_speed_loop_asks_for_torque);
    T_RUN(test_speed_measurement_handles_wrap);
//@]
//@[ motor_fault
    T_RUN(test_pwm_fault_stops_motor);
//@]
//@[ motor_overcurrent
    T_RUN(test_overcurrent_trips);
//@]
    return t_end();
}
//@]
