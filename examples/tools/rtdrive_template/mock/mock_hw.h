//@[ hal_reg
#ifndef RTD_MOCK_HW_H
#define RTD_MOCK_HW_H

#include "rtd/periph.h"

/* Clear all registers and the interrupt controller. */
void mock_reset(void);
//@[ gpio_dir
void mock_gpio_drive_input(uint32_t pin, bool level);
//@]
//@[ pit_basic
void mock_pit_advance(uint32_t ticks);
//@]
//@[ pwm_init
/* One PWM period elapses: buffered compare values may be loaded. */
void mock_pwm_period(void);
//@]
//@[ pwm_fault
void mock_pwm_trip_fault(void);
//@]
//@[ adc_single
void mock_adc_set_input(uint32_t ch, uint16_t value);
/* Complete a conversion if one was started. */
void mock_adc_convert(void);
//@]
//@[ adc_irq
/* Hardware trigger pulse, as the PWM would send it. */
void mock_adc_trigger(void);
//@]
//@[ dma_xfer
/* One peripheral request on a DMA channel. */
void mock_dma_request(uint32_t ch);
//@]
//@[ sai_tx
/* The serial interface shifts out one sample. */
void mock_sai_tick(void);
uint32_t mock_sai_captured(void);
int16_t mock_sai_sample(uint32_t index);
//@]

#endif
//@]
