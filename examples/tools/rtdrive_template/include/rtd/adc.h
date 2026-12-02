//@[ adc_single
#ifndef RTD_ADC_H
#define RTD_ADC_H

#include "rtd/periph.h"

rtd_status_t adc_select(uint32_t channel_mask);
void adc_start(void);
bool adc_ready(uint32_t ch);
uint16_t adc_read(uint32_t ch);
//@[ adc_irq
typedef void (*adc_callback_t)(uint32_t ch, uint16_t value);

void adc_set_callback(adc_callback_t cb);
void adc_enable_hw_trigger(void);
void adc_isr(void);
//@]
//@[ adc_avg
rtd_status_t adc_set_averaging(uint32_t samples);
//@]
//@[ adc_cal
/* Measure the offset on a channel whose input is held at the reference. */
rtd_status_t adc_calibrate(uint32_t ch, uint16_t reference);
//@]
//@[ adc_ovr
uint32_t adc_overruns(void);
//@]

#endif
//@]
