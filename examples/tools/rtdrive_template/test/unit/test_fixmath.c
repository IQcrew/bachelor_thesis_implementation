//@[ q_add
#include "rtd/fixmath.h"
#include "rtd_test.h"

static void test_sat_limits(void)
{
    T_EQ(Q15_MAX, q15_sat(40000));
    T_EQ(Q15_MIN, q15_sat(-40000));
    T_EQ(123, q15_sat(123));
}

static void test_add_saturates(void)
{
    T_EQ(300, q15_add(100, 200));
    T_EQ(Q15_MAX, q15_add(30000, 10000));
    T_EQ(Q15_MIN, q15_add(-30000, -10000));
}

static void test_sub_saturates(void)
{
    T_EQ(-100, q15_sub(100, 200));
    T_EQ(Q15_MAX, q15_sub(30000, -10000));
}
//@[ q_mul

static void test_mul_basic(void)
{
    T_EQ(8192, q15_mul(16384, 16384));
    T_EQ(-8192, q15_mul(-16384, 16384));
    T_EQ(0, q15_mul(0, Q15_MAX));
}

static void test_mul_minus_one_squared(void)
{
    T_EQ(Q15_MAX, q15_mul(Q15_MIN, Q15_MIN));
}
//@]
//@[ q_mul_round

static void test_mul_rounds_to_nearest(void)
{
    T_EQ(1, q15_mul(1, 16384));
    T_EQ(2, q15_mul(3, 16384));
}
//@]
//@[ q_negabs

static void test_neg_and_abs(void)
{
    T_EQ(-5, q15_neg(5));
    T_EQ(5, q15_abs(-5));
    T_EQ(Q15_MAX, q15_neg(Q15_MIN));
    T_EQ(Q15_MAX, q15_abs(Q15_MIN));
}
//@]
//@[ q_div

static void test_div(void)
{
    T_EQ(16384, q15_div(8192, 16384));
    T_EQ(Q15_MAX, q15_div(16384, 8192));
    T_EQ(Q15_MAX, q15_div(1, 0));
    T_EQ(Q15_MIN, q15_div(-1, 0));
}
//@]
//@[ q_clamp

static void test_clamp(void)
{
    T_EQ(10, q15_clamp(5, 10, 20));
    T_EQ(20, q15_clamp(25, 10, 20));
    T_EQ(15, q15_clamp(15, 10, 20));
}
//@]
//@[ q_macro

static void test_constant_macro(void)
{
    T_EQ(16384, Q15(0.5));
    T_EQ(-32768, Q15(-1.0));
    T_EQ(32767, Q15(1.0));
}
//@]
//@[ q31

static void test_q31_add_saturates(void)
{
    T_EQ(Q31_MAX, q31_add(Q31_MAX, 1));
    T_EQ(Q31_MIN, q31_add(Q31_MIN, -1));
}

static void test_q31_mul(void)
{
    T_EQ(1 << 29, q31_mul(1 << 30, 1 << 30));
    T_EQ(Q31_MAX, q31_mul(Q31_MIN, Q31_MIN));
}
//@]
//@[ q_conv

static void test_q15_q31_round_trip(void)
{
    T_EQ(-1234, q31_to_q15(q15_to_q31(-1234)));
    T_EQ(1234, q31_to_q15(q15_to_q31(1234)));
}
//@]
//@[ q_conv_round

static void test_q31_to_q15_rounds(void)
{
    T_EQ(2, q31_to_q15(0x18000));
    T_EQ(Q15_MAX, q31_to_q15(Q31_MAX));
}
//@]
//@[ q_sqrt

static void test_sqrt(void)
{
    T_NEAR(16384, q15_sqrt(8192), 1);
    T_NEAR(23170, q15_sqrt(16384), 1);
    T_EQ(0, q15_sqrt(-100));
}
//@]

int main(int argc, char **argv)
{
    t_init(argc, argv);
    T_RUN(test_sat_limits);
    T_RUN(test_add_saturates);
    T_RUN(test_sub_saturates);
//@[ q_mul
    T_RUN(test_mul_basic);
    T_RUN(test_mul_minus_one_squared);
//@]
//@[ q_mul_round
    T_RUN(test_mul_rounds_to_nearest);
//@]
//@[ q_negabs
    T_RUN(test_neg_and_abs);
//@]
//@[ q_div
    T_RUN(test_div);
//@]
//@[ q_clamp
    T_RUN(test_clamp);
//@]
//@[ q_macro
    T_RUN(test_constant_macro);
//@]
//@[ q31
    T_RUN(test_q31_add_saturates);
    T_RUN(test_q31_mul);
//@]
//@[ q_conv
    T_RUN(test_q15_q31_round_trip);
//@]
//@[ q_conv_round
    T_RUN(test_q31_to_q15_rounds);
//@]
//@[ q_sqrt
    T_RUN(test_sqrt);
//@]
    return t_end();
}
//@]
