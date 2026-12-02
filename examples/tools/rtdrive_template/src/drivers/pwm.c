//@[ pwm_init
#include "rtd/pwm.h"
//@[ pwm_fault
#include "rtd/irq.h"

static pwm_callback_t s_fault_cb;
//@]
//@[ pwm_reload
static pwm_callback_t s_reload_cb;
//@]

rtd_status_t pwm_init(uint32_t clock_hz, uint32_t pwm_hz)
{
    uint32_t mod;

    if (pwm_hz == 0u || clock_hz / pwm_hz < 2u) {
        return RTD_ERR_ARG;
    }
    mod = clock_hz / pwm_hz;
    if (mod > 0xFFFFu) {
        return RTD_ERR_RANGE;
    }
    reg_write(&PWM0->CTRL, 0);
    reg_write(&PWM0->OUTEN, 0);
    reg_write(&PWM0->MOD, mod);
    return RTD_OK;
}

void pwm_start(void)
{
    reg_set_bits(&PWM0->CTRL, PWM_CTRL_RUN);
}

void pwm_stop(void)
{
    reg_clear_bits(&PWM0->CTRL, PWM_CTRL_RUN);
}

void pwm_output_enable(bool enable)
{
    reg_write(&PWM0->OUTEN, enable ? PWM_OUTEN_ALL : 0u);
}
//@[ pwm_duty

static uint32_t duty_to_ticks(q15_t duty)
{
    uint32_t mod = reg_read(&PWM0->MOD);

    if (duty <= 0) {
        return 0;
    }
//@[ ..pwm_full
    return (mod * (uint32_t)duty) >> 15;
//@]
//@[ pwm_full
    /* Q15_MAX has to mean fully on */
    if (duty == Q15_MAX) {
        return mod;
    }
    return (mod * (uint32_t)duty + 0x4000u) >> 15;
//@]
}

rtd_status_t pwm_set_duty(uint32_t phase, q15_t duty)
{
    if (phase >= 3u) {
        return RTD_ERR_ARG;
    }
    reg_write(&PWM0->VAL[phase], duty_to_ticks(duty));
    reg_set_bits(&PWM0->MCTRL, PWM_MCTRL_LDOK);
    return RTD_OK;
}
//@]
//@[ pwm_three

void pwm_set_duties(q15_t a, q15_t b, q15_t c)
{
//@[ ..pwm_batch
    (void)pwm_set_duty(0, a);
    (void)pwm_set_duty(1, b);
    (void)pwm_set_duty(2, c);
//@]
//@[ pwm_batch..pwm_fix
    reg_write(&PWM0->VAL[0], duty_to_ticks(a));
    reg_write(&PWM0->VAL[1], duty_to_ticks(b));
    reg_write(&PWM0->VAL[2], duty_to_ticks(c));
//@]
//@[ pwm_fix
    /* all three phases must change in the same period */
    reg_clear_bits(&PWM0->MCTRL, PWM_MCTRL_LDOK);
    reg_write(&PWM0->VAL[0], duty_to_ticks(a));
    reg_write(&PWM0->VAL[1], duty_to_ticks(b));
    reg_write(&PWM0->VAL[2], duty_to_ticks(c));
    reg_set_bits(&PWM0->MCTRL, PWM_MCTRL_LDOK);
//@]
}
//@]
//@[ pwm_deadtime

rtd_status_t pwm_set_deadtime_ns(uint32_t ns, uint32_t clock_hz)
{
    /* round up: a too short dead time shorts the bridge */
    uint64_t ticks = ((uint64_t)ns * clock_hz + 999999999u) / 1000000000u;

    if (ticks > 0x7FFu) {
        return RTD_ERR_RANGE;
    }
    reg_write(&PWM0->DTCNT, (uint32_t)ticks);
    return RTD_OK;
}
//@]
//@[ pwm_center

void pwm_set_center_aligned(bool center)
{
    reg_modify(&PWM0->CTRL, PWM_CTRL_CENTER, center ? PWM_CTRL_CENTER : 0u);
}
//@]
//@[ pwm_fault

void pwm_set_fault_callback(pwm_callback_t cb)
{
    s_fault_cb = cb;
    reg_set_bits(&PWM0->FCTRL, PWM_FCTRL_IE);
    irq_register(IRQ_PWM_FAULT, pwm_fault_isr);
//@[ irq_prio
    irq_set_priority(IRQ_PWM_FAULT, 0);
//@]
    irq_enable(IRQ_PWM_FAULT);
}

void pwm_fault_isr(void)
{
    /* outputs off first, then tell the application */
    pwm_output_enable(false);
    reg_clear_bits(&PWM0->FCTRL, PWM_FCTRL_IE);
    if (s_fault_cb != NULL) {
        s_fault_cb();
    }
}

bool pwm_clear_fault(void)
{
    reg_w1c(&PWM0->FSTS, PWM_FSTS_FAULT);
    reg_set_bits(&PWM0->FCTRL, PWM_FCTRL_IE);
    return (reg_read(&PWM0->FSTS) & PWM_FSTS_FAULT) == 0u;
}
//@]
//@[ pwm_reload

void pwm_set_reload_callback(pwm_callback_t cb)
{
    s_reload_cb = cb;
    reg_set_bits(&PWM0->INTEN, PWM_INTEN_RIE);
    irq_register(IRQ_PWM, pwm_reload_isr);
    irq_enable(IRQ_PWM);
}

void pwm_reload_isr(void)
{
    reg_w1c(&PWM0->STS, PWM_STS_RF);
    if (s_reload_cb != NULL) {
        s_reload_cb();
    }
}
//@]
//@]
