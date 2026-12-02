//@[ gpio_dir
#ifndef RTD_GPIO_H
#define RTD_GPIO_H

#include "rtd/periph.h"

typedef enum { GPIO_INPUT = 0, GPIO_OUTPUT = 1 } gpio_dir_t;
//@[ gpio_irq
typedef void (*gpio_callback_t)(uint32_t pin);
//@]

rtd_status_t gpio_pin_init(uint32_t pin, gpio_dir_t dir);
void gpio_write(uint32_t pin, bool level);
bool gpio_read(uint32_t pin);
//@[ gpio_toggle
void gpio_toggle(uint32_t pin);
//@]
//@[ gpio_irq
rtd_status_t gpio_irq_attach(uint32_t pin, gpio_callback_t cb);
void gpio_isr(void);
//@]

#endif
//@]
