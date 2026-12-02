//@[ trig_sin
#include <math.h>

#include "rtd/trig.h"
#include "rtd_test.h"

static void test_sin_cardinal_points(void)
{
    T_EQ(0, q15_sin(0));
    T_EQ(32767, q15_sin(ANGLE_DEG(90)));
    T_EQ(0, q15_sin(ANGLE_DEG(180)));
    T_EQ(-32767, q15_sin(ANGLE_DEG(270)));
}

static void test_sin_is_odd(void)
{
    uint32_t a;

    for (a = 0; a < 65536u; a += 256u) {
        T_EQ(-q15_sin((angle_t)a), q15_sin((angle_t)(65536u - a)));
    }
}
//@[ trig_cos

static void test_cos_cardinal_points(void)
{
    T_EQ(32767, q15_cos(0));
    T_EQ(0, q15_cos(ANGLE_DEG(90)));
    T_EQ(-32767, q15_cos(ANGLE_DEG(180)));
}
//@]
//@[ trig_interp

static void test_sin_accuracy_full_turn(void)
{
    uint32_t a;

    for (a = 0; a < 65536u; a += 7u) {
        long ref = lround(32767.0 * sin((double)a * 6.283185307179586 / 65536.0));
        T_NEAR(ref, q15_sin((angle_t)a), 8);
    }
}
//@]

int main(int argc, char **argv)
{
    t_init(argc, argv);
    T_RUN(test_sin_cardinal_points);
    T_RUN(test_sin_is_odd);
//@[ trig_cos
    T_RUN(test_cos_cardinal_points);
//@]
//@[ trig_interp
    T_RUN(test_sin_accuracy_full_turn);
//@]
    return t_end();
}
//@]
