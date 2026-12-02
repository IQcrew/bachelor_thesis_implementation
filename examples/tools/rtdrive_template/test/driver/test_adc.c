//@[ adc_single
#include "mock_hw.h"
#include "rtd/adc.h"
//@[ adc_irq
#include "rtd/irq.h"
//@]
#include "rtd_test.h"
//@[ adc_irq

static uint16_t s_value[ADC_CHANNELS];
static int s_calls;

static void on_result(uint32_t ch, uint16_t value)
{
    s_value[ch] = value;
    s_calls++;
}
//@]

static void test_select_rejects_bad_mask(void)
{
    mock_reset();
    T_EQ(RTD_ERR_ARG, adc_select(0));
    T_EQ(RTD_ERR_ARG, adc_select(0x10));
    T_EQ(RTD_OK, adc_select(0x3));
}

static void test_software_conversion(void)
{
    mock_reset();
    (void)adc_select(BIT(2));
    mock_adc_set_input(2, 1234);
    adc_start();
    T_ASSERT(!adc_ready(2));
    mock_adc_convert();
    T_ASSERT(adc_ready(2));
    T_EQ(1234, adc_read(2));
    T_ASSERT(!adc_ready(2));
}
//@[ adc_irq

static void test_trigger_interrupt_two_channels(void)
{
    mock_reset();
    s_calls = 0;
    (void)adc_select(0x3);
    adc_set_callback(on_result);
    adc_enable_hw_trigger();
    mock_adc_set_input(0, 100);
    mock_adc_set_input(1, 200);
    mock_adc_trigger();
    (void)irq_dispatch();
    T_EQ(2, s_calls);
    T_EQ(100, s_value[0]);
    T_EQ(200, s_value[1]);
    T_EQ(0, ADC0->STAT);
}
//@]
//@[ adc_avg

static void test_averaging_setting(void)
{
    mock_reset();
    T_EQ(RTD_OK, adc_set_averaging(8));
    T_EQ(3, ADC0->CFG);
    T_EQ(RTD_ERR_ARG, adc_set_averaging(3));
    T_EQ(RTD_ERR_ARG, adc_set_averaging(64));
}
//@]
//@[ adc_cal

static void test_calibration_without_conversion_times_out(void)
{
    mock_reset();
    (void)adc_select(BIT(0));
    T_EQ(RTD_ERR_BUSY, adc_calibrate(0, 2048));
    T_EQ(RTD_ERR_ARG, adc_calibrate(9, 2048));
}

static void test_offset_is_applied(void)
{
    mock_reset();
    (void)adc_select(BIT(0));
    ADC0->OFS[0] = 30;
    mock_adc_set_input(0, 2078);
    adc_start();
    mock_adc_convert();
    T_EQ(2048, adc_read(0));
}
//@]
//@[ adc_ovr

static void test_overrun_is_counted(void)
{
    mock_reset();
    (void)adc_select(BIT(0));
    adc_set_callback(on_result);
    adc_enable_hw_trigger();
    mock_adc_trigger();
    mock_adc_trigger();
    (void)irq_dispatch();
    T_EQ(1, adc_overruns());
    mock_adc_trigger();
    (void)irq_dispatch();
    T_EQ(1, adc_overruns());
}
//@]

int main(int argc, char **argv)
{
    t_init(argc, argv);
    T_RUN(test_select_rejects_bad_mask);
    T_RUN(test_software_conversion);
//@[ adc_irq
    T_RUN(test_trigger_interrupt_two_channels);
//@]
//@[ adc_avg
    T_RUN(test_averaging_setting);
//@]
//@[ adc_cal
    T_RUN(test_calibration_without_conversion_times_out);
    T_RUN(test_offset_is_applied);
//@]
//@[ adc_ovr
    T_RUN(test_overrun_is_counted);
//@]
    return t_end();
}
//@]
