//@[ hal_reg
#include "mock_hw.h"

#include <string.h>
//@[ hal_irq

#include "rtd/irq.h"
//@]
//@[ gpio_dir

GPIO_Type rtd_gpio0;
//@]
//@[ pit_basic
PIT_Type rtd_pit0;
//@]
//@[ pwm_init
PWM_Type rtd_pwm0;
//@]
//@[ adc_single
ADC_Type rtd_adc0;
static uint16_t s_adc_input[ADC_CHANNELS];
//@]
//@[ dma_xfer
DMA_Type rtd_dma0;
//@]
//@[ sai_clock
SAI_Type rtd_sai0;
//@]
//@[ sai_tx
#define SAI_CAPTURE 4096u
static int16_t s_sai_out[SAI_CAPTURE];
static uint32_t s_sai_count;
//@]
//@[ motor_state
ENC_Type rtd_enc0;
//@]

void mock_reset(void)
{
//@[ hal_irq
    irq_reset();
//@]
//@[ gpio_dir
    memset(&rtd_gpio0, 0, sizeof(rtd_gpio0));
//@]
//@[ pit_basic
    memset(&rtd_pit0, 0, sizeof(rtd_pit0));
//@]
//@[ pwm_init
    memset(&rtd_pwm0, 0, sizeof(rtd_pwm0));
//@]
//@[ adc_single
    memset(&rtd_adc0, 0, sizeof(rtd_adc0));
    memset(s_adc_input, 0, sizeof(s_adc_input));
//@]
//@[ dma_xfer
    memset(&rtd_dma0, 0, sizeof(rtd_dma0));
//@]
//@[ sai_clock
    memset(&rtd_sai0, 0, sizeof(rtd_sai0));
//@]
//@[ sai_tx
    memset(s_sai_out, 0, sizeof(s_sai_out));
    s_sai_count = 0;
//@]
//@[ motor_state
    memset(&rtd_enc0, 0, sizeof(rtd_enc0));
//@]
}
//@[ gpio_dir

void mock_gpio_drive_input(uint32_t pin, bool level)
{
//@[ gpio_irq
    bool was = (rtd_gpio0.PDIR & BIT(pin)) != 0u;

//@]
    if (level) {
        rtd_gpio0.PDIR |= BIT(pin);
    } else {
        rtd_gpio0.PDIR &= ~BIT(pin);
    }
//@[ gpio_irq
    if (level && !was && (rtd_gpio0.IER & BIT(pin)) != 0u) {
        rtd_gpio0.ISFR |= BIT(pin);
        irq_set_pending(IRQ_GPIO);
    }
//@]
}
//@]
//@[ pit_basic

void mock_pit_advance(uint32_t ticks)
{
    uint32_t ch;

    for (ch = 0; ch < PIT_CHANNELS; ch++) {
        PIT_Channel_Type *c = &rtd_pit0.CH[ch];
        uint32_t left = ticks;

        if ((c->TCTRL & PIT_TCTRL_TEN) == 0u) {
            continue;
        }
        while (left > c->CVAL) {
            left -= c->CVAL + 1u;
            c->CVAL = c->LDVAL;
            c->TFLG |= PIT_TFLG_TIF;
            if ((c->TCTRL & PIT_TCTRL_TIE) != 0u) {
                irq_set_pending(IRQ_PIT);
            }
        }
        c->CVAL -= left;
    }
}
//@]
//@[ pwm_init

void mock_pwm_period(void)
{
    uint32_t i;

    if ((rtd_pwm0.CTRL & PWM_CTRL_RUN) == 0u) {
        return;
    }
    if ((rtd_pwm0.MCTRL & PWM_MCTRL_LDOK) != 0u) {
        for (i = 0; i < 3u; i++) {
            rtd_pwm0.VALA[i] = rtd_pwm0.VAL[i];
        }
        rtd_pwm0.MCTRL &= ~PWM_MCTRL_LDOK;
    }
//@[ pwm_reload
    rtd_pwm0.STS |= PWM_STS_RF;
    if ((rtd_pwm0.INTEN & PWM_INTEN_RIE) != 0u) {
        irq_set_pending(IRQ_PWM);
    }
//@]
}
//@]
//@[ pwm_fault

void mock_pwm_trip_fault(void)
{
    rtd_pwm0.FSTS |= PWM_FSTS_FAULT;
    if ((rtd_pwm0.FCTRL & PWM_FCTRL_IE) != 0u) {
        irq_set_pending(IRQ_PWM_FAULT);
    }
}
//@]
//@[ adc_single

void mock_adc_set_input(uint32_t ch, uint16_t value)
{
    s_adc_input[ch] = value;
}

void mock_adc_convert(void)
{
    uint32_t ch;

    if ((rtd_adc0.SC & ADC_SC_START) == 0u) {
        return;
    }
    for (ch = 0; ch < ADC_CHANNELS; ch++) {
        int32_t v = s_adc_input[ch];

        if ((rtd_adc0.CHSEL & BIT(ch)) == 0u) {
            continue;
        }
//@[ adc_cal
        v -= (int32_t)rtd_adc0.OFS[ch];
        if (v < 0) {
            v = 0;
        }
//@]
//@[ adc_ovr
        if ((rtd_adc0.STAT & ADC_STAT_COCO(ch)) != 0u) {
            rtd_adc0.STAT |= ADC_STAT_OVR;
        }
//@]
        rtd_adc0.R[ch] = (uint32_t)v;
        rtd_adc0.STAT |= ADC_STAT_COCO(ch);
    }
    rtd_adc0.SC &= ~ADC_SC_START;
//@[ adc_irq
    if ((rtd_adc0.IE & rtd_adc0.STAT) != 0u) {
        irq_set_pending(IRQ_ADC);
    }
//@]
}
//@]
//@[ adc_irq

void mock_adc_trigger(void)
{
    if ((rtd_adc0.SC & ADC_SC_HWTRIG) != 0u) {
        rtd_adc0.SC |= ADC_SC_START;
        mock_adc_convert();
    }
}
//@]
//@[ dma_xfer

void mock_dma_request(uint32_t ch)
{
    DMA_TCD_Type *t = &rtd_dma0.TCD[ch];

    if ((rtd_dma0.ERQ & BIT(ch)) == 0u || t->CITER == 0u) {
        return;
    }
//@[ dma_error
    if (t->SADDR == 0u || t->DADDR == 0u) {
        rtd_dma0.ERR |= BIT(ch);
        rtd_dma0.ERQ &= ~BIT(ch);
        irq_set_pending((irqn_t)(IRQ_DMA0 + ch));
        return;
    }
//@]
    memcpy((void *)t->DADDR, (const void *)t->SADDR, t->NBYTES);
    t->SADDR += (uintptr_t)(int32_t)t->SOFF;
    t->DADDR += (uintptr_t)(int32_t)t->DOFF;
    t->CITER--;
//@[ dma_half
    if ((t->CSR & DMA_CSR_INTHALF) != 0u && t->CITER == t->BITER / 2u) {
        t->CSR |= DMA_CSR_HALF;
        rtd_dma0.INT |= BIT(ch);
        irq_set_pending((irqn_t)(IRQ_DMA0 + ch));
    }
//@]
    if (t->CITER == 0u) {
        t->SADDR += (uintptr_t)(int32_t)t->SLAST;
        t->DADDR += (uintptr_t)(int32_t)t->DLAST;
        t->CSR |= DMA_CSR_DONE;
//@[ ..dma_circ
        rtd_dma0.ERQ &= ~BIT(ch);
//@]
//@[ dma_circ
        if ((t->CSR & DMA_CSR_DREQ) != 0u) {
            rtd_dma0.ERQ &= ~BIT(ch);
        } else {
            t->CITER = t->BITER;
        }
//@]
        if ((t->CSR & DMA_CSR_INTMAJOR) != 0u) {
            rtd_dma0.INT |= BIT(ch);
            irq_set_pending((irqn_t)(IRQ_DMA0 + ch));
        }
    }
}
//@]
//@[ sai_tx

void mock_sai_tick(void)
{
    if ((rtd_sai0.TCSR & SAI_TCSR_TE) == 0u) {
        return;
    }
    if ((rtd_sai0.TCSR & SAI_TCSR_FRDE) != 0u) {
        mock_dma_request(0);
    }
    if (s_sai_count < SAI_CAPTURE) {
        s_sai_out[s_sai_count++] = (int16_t)rtd_sai0.TDR;
    }
}

uint32_t mock_sai_captured(void)
{
    return s_sai_count;
}

int16_t mock_sai_sample(uint32_t index)
{
    return (index < SAI_CAPTURE) ? s_sai_out[index] : 0;
}
//@]
//@]
