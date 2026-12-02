//@[ pit_basic
#include "mock_hw.h"
//@[ pit_irq
#include "rtd/irq.h"
//@]
#include "rtd/pit.h"
#include "rtd_test.h"
//@[ pit_irq

static int s_ticks;

static void on_tick(void)
{
    s_ticks++;
}
//@]

static void test_period_register(void)
{
    mock_reset();
    T_EQ(RTD_OK, pit_set_period_ticks(0, 100));
    T_ASSERT(PIT0->CH[0].LDVAL > 0u);
    T_EQ(RTD_ERR_ARG, pit_set_period_ticks(0, 0));
    T_EQ(RTD_ERR_ARG, pit_set_period_ticks(5, 10));
}

static void test_flag_after_one_period(void)
{
    mock_reset();
    (void)pit_set_period_ticks(1, 100);
    pit_start(1);
    mock_pit_advance(99);
    T_EQ(0, PIT0->CH[1].TFLG);
    mock_pit_advance(1);
    T_EQ(PIT_TFLG_TIF, PIT0->CH[1].TFLG);
}

static void test_stopped_channel_does_not_count(void)
{
    mock_reset();
    (void)pit_set_period_ticks(0, 10);
    pit_start(0);
    pit_stop(0);
    mock_pit_advance(100);
    T_EQ(0, PIT0->CH[0].TFLG);
}
//@[ pit_irq

static void test_periodic_interrupt(void)
{
    int i;

    mock_reset();
    s_ticks = 0;
    (void)pit_set_period_ticks(0, 50);
    (void)pit_set_callback(0, on_tick);
    pit_start(0);
    for (i = 0; i < 100; i++) {
        mock_pit_advance(10);
        (void)irq_dispatch();
    }
    T_EQ(20, s_ticks);
}
//@]
//@[ pit_us

static void test_period_in_microseconds(void)
{
    mock_reset();
    T_EQ(RTD_OK, pit_set_period_us(0, 100, 24000000u));
    T_EQ(2399, PIT0->CH[0].LDVAL);
}
//@]
//@[ pit_ref

static void test_period_us_slow_clock(void)
{
    mock_reset();
    T_EQ(RTD_OK, pit_set_period_us(0, 1000000u, 32768u));
    T_NEAR(32768, PIT0->CH[0].LDVAL, 1);
    T_EQ(RTD_ERR_RANGE, pit_set_period_us(0, 4000000000u, 24000000u));
}
//@]

int main(int argc, char **argv)
{
    t_init(argc, argv);
    T_RUN(test_period_register);
    T_RUN(test_flag_after_one_period);
    T_RUN(test_stopped_channel_does_not_count);
//@[ pit_irq
    T_RUN(test_periodic_interrupt);
//@]
//@[ pit_us
    T_RUN(test_period_in_microseconds);
//@]
//@[ pit_ref
    T_RUN(test_period_us_slow_clock);
//@]
    return t_end();
}
//@]
