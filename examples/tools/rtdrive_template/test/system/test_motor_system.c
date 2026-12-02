//@[ sys_current
/* Closed loop: control code, drivers, interrupts and a simulated motor. */
#include <math.h>

#include "mock_hw.h"
#include "mock_plant.h"
#include "rtd/irq.h"
#include "rtd/motor.h"
//@[ sys_speed
#include "rtd/pit.h"
//@]
#include "rtd/pwm.h"
#include "rtd_test.h"

static motor_t s_m;
//@[ sys_speed

static void speed_tick(void)
{
    motor_speed_loop(&s_m);
}
//@]

static void setup(double rotor_angle)
{
    mock_reset();
    (void)pwm_init(48000000u, 20000u);
    pwm_start();
    motor_init(&s_m);
    motor_attach(&s_m);
//@[ sys_speed
    (void)pit_set_period_us(0, 1000, 24000000u);
    (void)pit_set_callback(0, speed_tick);
    pit_start(0);
//@]
    mock_plant_reset(rotor_angle);
}

static void run(int periods)
{
    int i;

    for (i = 0; i < periods; i++) {
        mock_plant_step();
        mock_adc_trigger();
//@[ sys_speed
        mock_pit_advance(1200);   /* 50 us at 24 MHz */
//@]
        (void)irq_dispatch();
    }
}

static void test_alignment_pulls_rotor_to_zero(void)
{
    setup(1.0);
    motor_start(&s_m);
    run(190);
    T_ASSERT(cos(mock_plant_angle()) > cos(1.0));
}

static void test_current_follows_reference(void)
{
    setup(0.0);
    motor_start(&s_m);
    run(300);
//@[ sys_speed
    (void)pit_set_callback(0, NULL);   /* current loop only */
//@]
    s_m.i_ref.q = 2000;
    run(200);
    T_NEAR(2000, s_m.i_meas.q, 250);
    T_ASSERT(mock_plant_speed() > 0);
}

static void test_stop_removes_torque(void)
{
    setup(0.0);
    motor_start(&s_m);
    run(300);
    motor_stop(&s_m);
    run(10);
    T_EQ(0, PWM0->OUTEN);
    T_EQ(MOTOR_IDLE, s_m.state);
}
//@[ sys_speed

static void test_speed_reaches_target(void)
{
    setup(0.0);
    motor_start(&s_m);
    motor_set_speed(&s_m, 1500);
    run(20000);
    T_EQ(MOTOR_RUN, s_m.state);
    T_NEAR(1500, s_m.speed_meas, 150);
}

static void test_speed_holds_under_load(void)
{
    setup(0.0);
    motor_start(&s_m);
    motor_set_speed(&s_m, 1500);
    run(12000);
    mock_plant_set_load(0.02);
    run(12000);
    T_NEAR(1500, s_m.speed_meas, 200);
}
//@]
//@[ sys_fault

static void test_fault_during_run_coasts_and_restarts(void)
{
    setup(0.0);
    motor_start(&s_m);
    motor_set_speed(&s_m, 1500);
    run(6000);
    mock_pwm_trip_fault();
    run(10);
    T_EQ(MOTOR_FAULT, s_m.state);
    T_EQ(0, PWM0->OUTEN);
    T_ASSERT(motor_clear_fault(&s_m));
    motor_start(&s_m);
    run(300);
    T_EQ(MOTOR_RUN, s_m.state);
}

static void test_software_current_limit_trips(void)
{
    setup(0.0);
    motor_start(&s_m);
    run(300);
    s_m.current_limit = 1000;
    s_m.i_ref.q = 6000;
    (void)pit_set_callback(0, NULL);
    run(200);
    T_EQ(MOTOR_FAULT, s_m.state);
    T_EQ(0, PWM0->OUTEN);
}
//@]

int main(int argc, char **argv)
{
    t_init(argc, argv);
    T_RUN(test_alignment_pulls_rotor_to_zero);
    T_RUN(test_current_follows_reference);
    T_RUN(test_stop_removes_torque);
//@[ sys_speed
    T_RUN(test_speed_reaches_target);
    T_RUN(test_speed_holds_under_load);
//@]
//@[ sys_fault
    T_RUN(test_fault_during_run_coasts_and_restarts);
    T_RUN(test_software_current_limit_trips);
//@]
    return t_end();
}
//@]
