//@[ svm_duty
#include "rtd/svm.h"
#include "rtd_test.h"

static void test_zero_vector_is_half_duty(void)
{
    ab_frame_t v = { 0, 0 };
    duty3_t d;

    svm_duties(&v, &d);
    T_EQ(16384, d.a);
    T_EQ(16384, d.b);
    T_EQ(16384, d.c);
}

static void test_duties_are_centred(void)
{
    uint32_t a;
    duty3_t d;
    ab_frame_t v;

    for (a = 0; a < 65536u; a += 1111u) {
        int32_t max;
        int32_t min;

        v.alpha = q15_mul(14000, q15_cos((angle_t)a));
        v.beta = q15_mul(14000, q15_sin((angle_t)a));
        svm_duties(&v, &d);
        max = d.a > d.b ? d.a : d.b;
        max = d.c > max ? d.c : max;
        min = d.a < d.b ? d.a : d.b;
        min = d.c < min ? d.c : min;
        T_NEAR(32768, max + min, 3);
    }
}
//@[ svm_sector

static void test_sector_of_each_60_degrees(void)
{
    int i;

    for (i = 0; i < 6; i++) {
        ab_frame_t v;
        angle_t a = ANGLE_DEG(30 + 60 * i);

        v.alpha = q15_mul(12000, q15_cos(a));
        v.beta = q15_mul(12000, q15_sin(a));
        T_EQ(i + 1, svm_sector(&v));
    }
}

static void test_sector_zero_vector(void)
{
    ab_frame_t v = { 0, 0 };

    T_EQ(0, svm_sector(&v));
}
//@]
//@[ svm_clip

static void test_duties_stay_in_range_when_overmodulated(void)
{
    ab_frame_t v = { 30000, 30000 };
    duty3_t d;

    svm_duties(&v, &d);
    T_ASSERT(d.a >= 0 && d.b >= 0 && d.c >= 0);
}
//@]
//@[ svm_limit

static void test_limit_shortens_long_vector(void)
{
    ab_frame_t v = { 20000, 20000 };

    svm_limit(&v, 14000);
    T_NEAR(9900, v.alpha, 60);
    T_NEAR(9900, v.beta, 60);
}

static void test_limit_keeps_short_vector(void)
{
    ab_frame_t v = { 1000, -2000 };

    svm_limit(&v, 14000);
    T_EQ(1000, v.alpha);
    T_EQ(-2000, v.beta);
}
//@]

int main(int argc, char **argv)
{
    t_init(argc, argv);
    T_RUN(test_zero_vector_is_half_duty);
    T_RUN(test_duties_are_centred);
//@[ svm_sector
    T_RUN(test_sector_of_each_60_degrees);
    T_RUN(test_sector_zero_vector);
//@]
//@[ svm_clip
    T_RUN(test_duties_stay_in_range_when_overmodulated);
//@]
//@[ svm_limit
    T_RUN(test_limit_shortens_long_vector);
    T_RUN(test_limit_keeps_short_vector);
//@]
    return t_end();
}
//@]
