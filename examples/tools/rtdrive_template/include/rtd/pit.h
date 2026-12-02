//@[ pit_basic
#ifndef RTD_PIT_H
#define RTD_PIT_H

#include "rtd/periph.h"

rtd_status_t pit_set_period_ticks(uint32_t ch, uint32_t ticks);
void pit_start(uint32_t ch);
void pit_stop(uint32_t ch);
//@[ pit_irq
typedef void (*pit_callback_t)(void);

rtd_status_t pit_set_callback(uint32_t ch, pit_callback_t cb);
void pit_isr(void);
//@]
//@[ pit_us
rtd_status_t pit_set_period_us(uint32_t ch, uint32_t us, uint32_t clock_hz);
//@]

#endif
//@]
