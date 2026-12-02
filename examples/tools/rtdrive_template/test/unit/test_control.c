//@[ pi_basic
#include "rtd/control.h"
#include "rtd_test.h"

static void test_proportional_only(void)
{
    pi_ctrl_t pi;

    pi_init(&pi, 16384, 0);
    T_EQ(500, pi_step(&pi, 1000));
    T_EQ(-500, pi_step(&pi, -1000));
}

static void test_integral_accumulates(void)
{
    pi_ctrl_t pi;
    q15_t first;
    q15_t second;

    pi_init(&pi, 0, 3277);
    first = pi_step(&pi, 10000);
    second = pi_step(&pi, 10000);
    T_NEAR(1000, first, 2);
    T_NEAR(2000, second, 2);
    pi_reset(&pi);
    T_EQ(0, pi_step(&pi, 0));
}
//@[ pi_limits

static void test_output_limits(void)
{
    pi_ctrl_t pi;

    pi_init(&pi, Q15_MAX, 0);
    pi_set_limits(&pi, -2000, 3000);
    T_EQ(3000, pi_step(&pi, 20000));
    T_EQ(-2000, pi_step(&pi, -20000));
}
//@]
//@[ pi_windup

static void test_recovers_quickly_after_saturation(void)
{
    pi_ctrl_t pi;
    int i;

    pi_init(&pi, 0, 3277);
    pi_set_limits(&pi, -4000, 4000);
    for (i = 0; i < 200; i++) {
        (void)pi_step(&pi, 20000);
    }
    /* one step with a negative error has to leave the limit */
    T_ASSERT(pi_step(&pi, -10000) < 4000);
}
//@]
//@[ pi_shift

static void test_gain_above_one(void)
{
    pi_ctrl_t pi;

    pi_init(&pi, 16384, 0);
    pi.kp_shift = 3;
    T_EQ(4000, pi_step(&pi, 1000));
}
//@]
//@[ ramp

static void test_ramp_reaches_target(void)
{
    ramp_t r;
    int i;

    ramp_init(&r, 0, 300);
    T_EQ(300, ramp_step(&r, 1000));
    for (i = 0; i < 5; i++) {
        (void)ramp_step(&r, 1000);
    }
    T_EQ(1000, r.value);
}

static void test_ramp_down(void)
{
    ramp_t r;

    ramp_init(&r, 100, 80);
    T_EQ(20, ramp_step(&r, -100));
    T_EQ(-60, ramp_step(&r, -100));
    T_EQ(-100, ramp_step(&r, -100));
}
//@]

int main(int argc, char **argv)
{
    t_init(argc, argv);
    T_RUN(test_proportional_only);
    T_RUN(test_integral_accumulates);
//@[ pi_limits
    T_RUN(test_output_limits);
//@]
//@[ pi_windup
    T_RUN(test_recovers_quickly_after_saturation);
//@]
//@[ pi_shift
    T_RUN(test_gain_above_one);
//@]
//@[ ramp
    T_RUN(test_ramp_reaches_target);
    T_RUN(test_ramp_down);
//@]
    return t_end();
}
//@]
