//@[ pit_basic
#include "rtd/pit.h"
//@[ pit_irq
#include "rtd/irq.h"

static pit_callback_t s_callback[PIT_CHANNELS];
//@]

rtd_status_t pit_set_period_ticks(uint32_t ch, uint32_t ticks)
{
    if (ch >= PIT_CHANNELS || ticks == 0u) {
        return RTD_ERR_ARG;
    }
//@[ ..pit_ref
    reg_write(&PIT0->CH[ch].LDVAL, ticks - 1u);
    reg_write(&PIT0->CH[ch].CVAL, ticks - 1u);
//@]
//@[ pit_ref..pit_fix
    reg_write(&PIT0->CH[ch].LDVAL, ticks);
    reg_write(&PIT0->CH[ch].CVAL, ticks);
//@]
//@[ pit_fix
    /* the channel counts LDVAL..0, that is LDVAL + 1 ticks */
    reg_write(&PIT0->CH[ch].LDVAL, ticks - 1u);
    reg_write(&PIT0->CH[ch].CVAL, ticks - 1u);
//@]
    return RTD_OK;
}

void pit_start(uint32_t ch)
{
    reg_set_bits(&PIT0->CH[ch].TCTRL, PIT_TCTRL_TEN);
}

void pit_stop(uint32_t ch)
{
    reg_clear_bits(&PIT0->CH[ch].TCTRL, PIT_TCTRL_TEN);
}
//@[ pit_irq

rtd_status_t pit_set_callback(uint32_t ch, pit_callback_t cb)
{
    if (ch >= PIT_CHANNELS) {
        return RTD_ERR_ARG;
    }
    s_callback[ch] = cb;
    if (cb != NULL) {
        reg_set_bits(&PIT0->CH[ch].TCTRL, PIT_TCTRL_TIE);
        irq_register(IRQ_PIT, pit_isr);
        irq_enable(IRQ_PIT);
    } else {
        reg_clear_bits(&PIT0->CH[ch].TCTRL, PIT_TCTRL_TIE);
    }
    return RTD_OK;
}

void pit_isr(void)
{
    uint32_t ch;

    for (ch = 0; ch < PIT_CHANNELS; ch++) {
        if ((reg_read(&PIT0->CH[ch].TFLG) & PIT_TFLG_TIF) == 0u) {
            continue;
        }
        reg_w1c(&PIT0->CH[ch].TFLG, PIT_TFLG_TIF);
        if (s_callback[ch] != NULL) {
            s_callback[ch]();
        }
    }
}
//@]
//@[ pit_us

rtd_status_t pit_set_period_us(uint32_t ch, uint32_t us, uint32_t clock_hz)
{
//@[ ..pit_ref
    uint32_t ticks = (clock_hz / 1000000u) * us;
//@]
//@[ pit_ref
    /* 64 bit, so clocks below 1 MHz and long periods work */
    uint64_t wide = (uint64_t)clock_hz * us / 1000000u;
    uint32_t ticks;

    if (wide > UINT32_MAX) {
        return RTD_ERR_RANGE;
    }
    ticks = (uint32_t)wide;
//@]
    return pit_set_period_ticks(ch, ticks);
}
//@]
//@]
