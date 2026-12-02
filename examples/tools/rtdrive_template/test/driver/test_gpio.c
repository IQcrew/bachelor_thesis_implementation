//@[ gpio_dir
#include "mock_hw.h"
#include "rtd/gpio.h"
//@[ gpio_irq
#include "rtd/irq.h"
//@]
#include "rtd_test.h"
//@[ gpio_irq

static uint32_t s_last_pin;
static int s_edges;

static void on_edge(uint32_t pin)
{
    s_last_pin = pin;
    s_edges++;
}
//@]

static void test_output_write(void)
{
    mock_reset();
    T_EQ(RTD_OK, gpio_pin_init(3, GPIO_OUTPUT));
    gpio_write(3, true);
    T_EQ(BIT(3), GPIO0->PDOR);
    gpio_write(3, false);
    T_EQ(0, GPIO0->PDOR);
}

static void test_input_read(void)
{
    mock_reset();
    (void)gpio_pin_init(7, GPIO_INPUT);
    mock_gpio_drive_input(7, true);
    T_ASSERT(gpio_read(7));
    mock_gpio_drive_input(7, false);
    T_ASSERT(!gpio_read(7));
}

static void test_invalid_pin(void)
{
    mock_reset();
    T_EQ(RTD_ERR_ARG, gpio_pin_init(32, GPIO_OUTPUT));
}
//@[ gpio_toggle

static void test_toggle(void)
{
    mock_reset();
    (void)gpio_pin_init(1, GPIO_OUTPUT);
    gpio_toggle(1);
    T_ASSERT(gpio_read(1));
    gpio_toggle(1);
    T_ASSERT(!gpio_read(1));
}
//@]
//@[ gpio_irq

static void test_rising_edge_interrupt(void)
{
    mock_reset();
    s_edges = 0;
    (void)gpio_pin_init(12, GPIO_INPUT);
    T_EQ(RTD_OK, gpio_irq_attach(12, on_edge));
    mock_gpio_drive_input(12, true);
    (void)irq_dispatch();
    mock_gpio_drive_input(12, true);
    (void)irq_dispatch();
    T_EQ(1, s_edges);
    T_EQ(12, s_last_pin);
    T_EQ(0, GPIO0->ISFR);
}
//@]

int main(int argc, char **argv)
{
    t_init(argc, argv);
    T_RUN(test_output_write);
    T_RUN(test_input_read);
    T_RUN(test_invalid_pin);
//@[ gpio_toggle
    T_RUN(test_toggle);
//@]
//@[ gpio_irq
    T_RUN(test_rising_edge_interrupt);
//@]
    return t_end();
}
//@]
