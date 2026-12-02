//@[ adc_single
#include "rtd/adc.h"
//@[ adc_irq
#include "rtd/irq.h"

static adc_callback_t s_callback;
//@]
//@[ adc_ovr
static uint32_t s_overruns;
//@]

rtd_status_t adc_select(uint32_t channel_mask)
{
    if (channel_mask == 0u || channel_mask >= BIT(ADC_CHANNELS)) {
        return RTD_ERR_ARG;
    }
    reg_write(&ADC0->CHSEL, channel_mask);
//@[ adc_ovr
    s_overruns = 0;
//@]
    return RTD_OK;
}

void adc_start(void)
{
    reg_set_bits(&ADC0->SC, ADC_SC_START);
}

bool adc_ready(uint32_t ch)
{
    return (reg_read(&ADC0->STAT) & ADC_STAT_COCO(ch)) != 0u;
}

uint16_t adc_read(uint32_t ch)
{
    uint16_t v = (uint16_t)reg_read(&ADC0->R[ch]);

    reg_w1c(&ADC0->STAT, ADC_STAT_COCO(ch));
    return v;
}
//@[ adc_irq

void adc_set_callback(adc_callback_t cb)
{
    s_callback = cb;
    reg_write(&ADC0->IE, ADC_STAT_COCO_MASK);
    irq_register(IRQ_ADC, adc_isr);
    irq_enable(IRQ_ADC);
}

void adc_enable_hw_trigger(void)
{
    reg_set_bits(&ADC0->SC, ADC_SC_HWTRIG);
}

void adc_isr(void)
{
    uint32_t status = reg_read(&ADC0->STAT);
    uint32_t ch;

//@[ adc_ovr
//@[ ..adc_isr_ref
    if ((status & ADC_STAT_OVR) != 0u) {
        s_overruns++;
        reg_w1c(&ADC0->STAT, ADC_STAT_OVR);
    }
//@]
//@[ adc_isr_ref..adc_isr_fix
    /* acknowledge everything in one write */
    reg_w1c(&ADC0->STAT, ADC_STAT_COCO_MASK | ADC_STAT_OVR);
    if ((reg_read(&ADC0->STAT) & ADC_STAT_OVR) != 0u) {
        s_overruns++;
    }
//@]
//@[ adc_isr_fix
    /* count the overrun from the snapshot, before it is acknowledged */
    if ((status & ADC_STAT_OVR) != 0u) {
        s_overruns++;
    }
    reg_w1c(&ADC0->STAT, status & (ADC_STAT_COCO_MASK | ADC_STAT_OVR));
//@]
//@]
    for (ch = 0; ch < ADC_CHANNELS; ch++) {
        if ((status & ADC_STAT_COCO(ch)) != 0u) {
            uint16_t v = adc_read(ch);

            if (s_callback != NULL) {
                s_callback(ch, v);
            }
        }
    }
}
//@]
//@[ adc_avg

rtd_status_t adc_set_averaging(uint32_t samples)
{
    uint32_t log2 = 0;

    if (samples == 0u || samples > 32u || (samples & (samples - 1u)) != 0u) {
        return RTD_ERR_ARG;
    }
    while ((1u << log2) < samples) {
        log2++;
    }
    reg_write(&ADC0->CFG, log2);
    return RTD_OK;
}
//@]
//@[ adc_cal

rtd_status_t adc_calibrate(uint32_t ch, uint16_t reference)
{
    uint32_t tries = 100;
    uint16_t raw;

    if (ch >= ADC_CHANNELS) {
        return RTD_ERR_ARG;
    }
    reg_write(&ADC0->OFS[ch], 0);
    adc_start();
    while (!adc_ready(ch) && tries > 0u) {
        tries--;
    }
    if (tries == 0u) {
        return RTD_ERR_BUSY;
    }
    raw = adc_read(ch);
    if (raw < reference) {
        return RTD_ERR_RANGE;
    }
    reg_write(&ADC0->OFS[ch], (uint32_t)(raw - reference));
    return RTD_OK;
}
//@]
//@[ adc_ovr

uint32_t adc_overruns(void)
{
    return s_overruns;
}
//@]
//@]
