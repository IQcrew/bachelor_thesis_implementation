//@[ gpio_dir
#include "rtd/gpio.h"
//@[ gpio_irq
#include "rtd/irq.h"

static gpio_callback_t s_callback[32];
//@]

rtd_status_t gpio_pin_init(uint32_t pin, gpio_dir_t dir)
{
    if (pin >= 32u) {
        return RTD_ERR_ARG;
    }
    if (dir == GPIO_OUTPUT) {
        reg_set_bits(&GPIO0->PDDR, BIT(pin));
    } else {
        reg_clear_bits(&GPIO0->PDDR, BIT(pin));
    }
    return RTD_OK;
}

void gpio_write(uint32_t pin, bool level)
{
    if (level) {
        reg_set_bits(&GPIO0->PDOR, BIT(pin));
    } else {
        reg_clear_bits(&GPIO0->PDOR, BIT(pin));
    }
}

bool gpio_read(uint32_t pin)
{
    uint32_t source = ((reg_read(&GPIO0->PDDR) & BIT(pin)) != 0u)
                          ? reg_read(&GPIO0->PDOR)
                          : reg_read(&GPIO0->PDIR);

    return (source & BIT(pin)) != 0u;
}
//@[ gpio_toggle

void gpio_toggle(uint32_t pin)
{
    reg_write(&GPIO0->PDOR, reg_read(&GPIO0->PDOR) ^ BIT(pin));
}
//@]
//@[ gpio_irq

rtd_status_t gpio_irq_attach(uint32_t pin, gpio_callback_t cb)
{
    if (pin >= 32u || cb == NULL) {
        return RTD_ERR_ARG;
    }
    s_callback[pin] = cb;
    reg_set_bits(&GPIO0->IER, BIT(pin));
    irq_register(IRQ_GPIO, gpio_isr);
    irq_enable(IRQ_GPIO);
    return RTD_OK;
}

void gpio_isr(void)
{
    uint32_t flags = reg_read(&GPIO0->ISFR);
    uint32_t pin;

    reg_w1c(&GPIO0->ISFR, flags);
    for (pin = 0; pin < 32u; pin++) {
        if ((flags & BIT(pin)) != 0u && s_callback[pin] != NULL) {
            s_callback[pin](pin);
        }
    }
}
//@]
//@]
