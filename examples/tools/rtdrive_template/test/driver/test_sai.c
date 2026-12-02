//@[ sai_clock
#include "mock_hw.h"
#include "rtd/sai.h"
#include "rtd_test.h"

static void test_divider_48k(void)
{
    mock_reset();
    T_EQ(RTD_OK, sai_set_format(12288000u, 48000u, 16, 2));
    T_EQ(3, SAI0->TCR_DIV);
}

static void test_format_arguments(void)
{
    mock_reset();
    T_EQ(RTD_ERR_ARG, sai_set_format(12288000u, 48000u, 24, 2));
    T_EQ(RTD_ERR_ARG, sai_set_format(12288000u, 0u, 16, 2));
    T_EQ(RTD_ERR_RANGE, sai_set_format(1000u, 48000u, 16, 2));
}

static void test_enable_bit(void)
{
    mock_reset();
    sai_enable(true);
    T_EQ(SAI_TCSR_TE, SAI0->TCSR);
    sai_enable(false);
    T_EQ(0, SAI0->TCSR);
}
//@[ sai_round

static void test_divider_picks_nearest_44k1(void)
{
    mock_reset();
    T_EQ(RTD_OK, sai_set_format(12288000u, 44100u, 16, 2));
    T_EQ(3, SAI0->TCR_DIV);
}
//@]
//@[ sai_tx

static void test_written_sample_is_sent(void)
{
    mock_reset();
    sai_enable(true);
    sai_write(-1234);
    mock_sai_tick();
    T_EQ(1, mock_sai_captured());
    T_EQ(-1234, mock_sai_sample(0));
}

static void test_nothing_sent_when_disabled(void)
{
    mock_reset();
    sai_write(55);
    mock_sai_tick();
    T_EQ(0, mock_sai_captured());
}
//@]

int main(int argc, char **argv)
{
    t_init(argc, argv);
    T_RUN(test_divider_48k);
    T_RUN(test_format_arguments);
    T_RUN(test_enable_bit);
//@[ sai_round
    T_RUN(test_divider_picks_nearest_44k1);
//@]
//@[ sai_tx
    T_RUN(test_written_sample_is_sent);
    T_RUN(test_nothing_sent_when_disabled);
//@]
    return t_end();
}
//@]
