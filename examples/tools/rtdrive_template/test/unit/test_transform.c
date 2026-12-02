//@[ tf_clarke
#include "rtd/transform.h"
#include "rtd_test.h"

static void test_clarke_aligned_vector(void)
{
    ab_frame_t ab;

    clarke(16000, -8000, &ab);
    T_EQ(16000, ab.alpha);
    T_NEAR(0, ab.beta, 2);
}
//@[ tf_park

static void test_park_zero_angle_is_identity(void)
{
    ab_frame_t ab = { 10000, -5000 };
    dq_frame_t dq;

    park(&ab, 0, &dq);
    T_NEAR(10000, dq.d, 2);
    T_NEAR(-5000, dq.q, 2);
}

static void test_park_quarter_turn(void)
{
    ab_frame_t ab = { 0, 12000 };
    dq_frame_t dq;

    park(&ab, ANGLE_DEG(90), &dq);
    T_NEAR(12000, dq.d, 2);
    T_NEAR(0, dq.q, 2);
}
//@]
//@[ tf_ipark

static void test_inv_park_round_trip(void)
{
    dq_frame_t in = { 9000, 7000 };
    dq_frame_t back;
    ab_frame_t ab;
    uint32_t a;

    for (a = 0; a < 65536u; a += 997u) {
        inv_park(&in, (angle_t)a, &ab);
        park(&ab, (angle_t)a, &back);
        T_NEAR(in.d, back.d, 12);
        T_NEAR(in.q, back.q, 12);
    }
}
//@]
//@[ tf_iclarke

static void test_inv_clarke_balanced(void)
{
    ab_frame_t ab = { 8000, 6000 };
    abc_frame_t abc;

    inv_clarke(&ab, &abc);
    T_NEAR(0, abc.a + abc.b + abc.c, 3);
}

static void test_clarke_round_trip(void)
{
    ab_frame_t ab = { 5000, -9000 };
    ab_frame_t back;
    abc_frame_t abc;

    inv_clarke(&ab, &abc);
    clarke(abc.a, abc.b, &back);
    T_NEAR(ab.alpha, back.alpha, 3);
    T_NEAR(ab.beta, back.beta, 5);
}
//@]

int main(int argc, char **argv)
{
    t_init(argc, argv);
    T_RUN(test_clarke_aligned_vector);
//@[ tf_park
    T_RUN(test_park_zero_angle_is_identity);
    T_RUN(test_park_quarter_turn);
//@]
//@[ tf_ipark
    T_RUN(test_inv_park_round_trip);
//@]
//@[ tf_iclarke
    T_RUN(test_inv_clarke_balanced);
    T_RUN(test_clarke_round_trip);
//@]
    return t_end();
}
//@]
