//@[ filt_ma
#include "rtd/filter.h"
#include "rtd_test.h"

static void test_moving_average_of_constant(void)
{
    ma_filter_t f;
    int i;
    q15_t y = 0;

    ma_init(&f);
    for (i = 0; i < (int)MA_LEN; i++) {
        y = ma_step(&f, 1600);
    }
    T_EQ(1600, y);
}

static void test_moving_average_forgets_old_samples(void)
{
    ma_filter_t f;
    int i;
    q15_t y = 0;

    ma_init(&f);
    (void)ma_step(&f, 32000);
    for (i = 0; i < (int)MA_LEN; i++) {
        y = ma_step(&f, 0);
    }
    T_EQ(0, y);
}
//@[ filt_iir

static void test_lowpass_converges(void)
{
    lp_filter_t f;
    int i;
    q15_t y = 0;

    lp_init(&f, 3277);
    for (i = 0; i < 200; i++) {
        y = lp_step(&f, 10000);
    }
    T_NEAR(10000, y, 8);
}
//@]
//@[ filt_iir_prec

static void test_lowpass_small_input_not_lost(void)
{
    lp_filter_t f;
    int i;
    q15_t y = 0;

    lp_init(&f, 328);
    for (i = 0; i < 2000; i++) {
        y = lp_step(&f, 40);
    }
    T_NEAR(40, y, 1);
}
//@]
//@[ audio_biquad

static void test_biquad_passthrough(void)
{
    biquad_t f;

    biquad_init(&f, 16384, 0, 0, 0, 0);
    T_EQ(1234, biquad_step(&f, 1234));
    T_EQ(-4321, biquad_step(&f, -4321));
}

static void test_biquad_second_order_impulse(void)
{
    biquad_t f;

    /* y[n] = x[n] + 0.5 y[n-1] - 0.25 y[n-2] */
    biquad_init(&f, 16384, 0, 0, -8192, 4096);
    T_EQ(8000, biquad_step(&f, 8000));
    T_EQ(4000, biquad_step(&f, 0));
    T_EQ(0, biquad_step(&f, 0));
    T_EQ(-1000, biquad_step(&f, 0));
}
//@]

int main(int argc, char **argv)
{
    t_init(argc, argv);
    T_RUN(test_moving_average_of_constant);
    T_RUN(test_moving_average_forgets_old_samples);
//@[ filt_iir
    T_RUN(test_lowpass_converges);
//@]
//@[ filt_iir_prec
    T_RUN(test_lowpass_small_input_not_lost);
//@]
//@[ audio_biquad
    T_RUN(test_biquad_passthrough);
    T_RUN(test_biquad_second_order_impulse);
//@]
    return t_end();
}
//@]
