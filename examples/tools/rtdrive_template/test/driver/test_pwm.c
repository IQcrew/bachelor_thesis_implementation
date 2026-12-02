//@[ pwm_init
#include "mock_hw.h"
//@[ pwm_fault
#include "rtd/irq.h"
//@]
#include "rtd/pwm.h"
#include "rtd_test.h"
//@[ pwm_fault

static int s_events;

static void on_event(void)
{
    s_events++;
}
//@]

static void setup(void)
{
    mock_reset();
    (void)pwm_init(48000000u, 20000u);
}

static void test_init_sets_period(void)
{
    setup();
    T_EQ(2400, PWM0->MOD);
    T_EQ(0, PWM0->OUTEN);
}

static void test_init_rejects_bad_frequency(void)
{
    mock_reset();
    T_EQ(RTD_ERR_ARG, pwm_init(48000000u, 0));
    T_EQ(RTD_ERR_RANGE, pwm_init(48000000u, 100u));
}

static void test_start_stop_and_outputs(void)
{
    setup();
    pwm_start();
    pwm_output_enable(true);
    T_EQ(PWM_CTRL_RUN, PWM0->CTRL);
    T_EQ(PWM_OUTEN_ALL, PWM0->OUTEN);
    pwm_stop();
    T_EQ(0, PWM0->CTRL);
}
//@[ pwm_duty

static void test_duty_loaded_at_period(void)
{
    setup();
    pwm_start();
    T_EQ(RTD_OK, pwm_set_duty(1, 16384));
    T_EQ(0, PWM0->VALA[1]);
    mock_pwm_period();
    T_EQ(1200, PWM0->VALA[1]);
    T_EQ(RTD_ERR_ARG, pwm_set_duty(3, 0));
}
//@]
//@[ pwm_three

static void test_three_duties_update_together(void)
{
    setup();
    pwm_start();
    pwm_set_duties(8192, 16384, 24576);
    mock_pwm_period();
    T_EQ(600, PWM0->VALA[0]);
    T_EQ(1200, PWM0->VALA[1]);
    T_EQ(1800, PWM0->VALA[2]);
}
//@]
//@[ pwm_full

static void test_full_scale_duty(void)
{
    setup();
    pwm_start();
    (void)pwm_set_duty(0, Q15_MAX);
    mock_pwm_period();
    T_EQ(2400, PWM0->VALA[0]);
}
//@]
//@[ pwm_deadtime

static void test_deadtime_rounds_up(void)
{
    setup();
    T_EQ(RTD_OK, pwm_set_deadtime_ns(500, 48000000u));
    T_EQ(24, PWM0->DTCNT);
    T_EQ(RTD_OK, pwm_set_deadtime_ns(501, 48000000u));
    T_EQ(25, PWM0->DTCNT);
    T_EQ(RTD_ERR_RANGE, pwm_set_deadtime_ns(100000u, 48000000u));
}
//@]
//@[ pwm_center

static void test_center_aligned_bit(void)
{
    setup();
    pwm_start();
    pwm_set_center_aligned(true);
    T_EQ(PWM_CTRL_RUN | PWM_CTRL_CENTER, PWM0->CTRL);
    pwm_set_center_aligned(false);
    T_EQ(PWM_CTRL_RUN, PWM0->CTRL);
}
//@]
//@[ pwm_fault

static void test_fault_disables_outputs(void)
{
    setup();
    s_events = 0;
    pwm_set_fault_callback(on_event);
    pwm_output_enable(true);
    mock_pwm_trip_fault();
    (void)irq_dispatch();
    T_EQ(0, PWM0->OUTEN);
    T_EQ(1, s_events);
    T_ASSERT(pwm_clear_fault());
}
//@]
//@[ pwm_reload

static void test_reload_interrupt_every_period(void)
{
    int i;

    setup();
    s_events = 0;
    pwm_set_reload_callback(on_event);
    pwm_start();
    for (i = 0; i < 5; i++) {
        mock_pwm_period();
        (void)irq_dispatch();
    }
    T_EQ(5, s_events);
    T_EQ(0, PWM0->STS);
}
//@]

int main(int argc, char **argv)
{
    t_init(argc, argv);
    T_RUN(test_init_sets_period);
    T_RUN(test_init_rejects_bad_frequency);
    T_RUN(test_start_stop_and_outputs);
//@[ pwm_duty
    T_RUN(test_duty_loaded_at_period);
//@]
//@[ pwm_three
    T_RUN(test_three_duties_update_together);
//@]
//@[ pwm_full
    T_RUN(test_full_scale_duty);
//@]
//@[ pwm_deadtime
    T_RUN(test_deadtime_rounds_up);
//@]
//@[ pwm_center
    T_RUN(test_center_aligned_bit);
//@]
//@[ pwm_fault
    T_RUN(test_fault_disables_outputs);
//@]
//@[ pwm_reload
    T_RUN(test_reload_interrupt_every_period);
//@]
    return t_end();
}
//@]
