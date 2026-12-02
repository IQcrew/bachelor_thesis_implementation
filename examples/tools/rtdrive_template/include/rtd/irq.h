//@[ hal_irq
#ifndef RTD_IRQ_H
#define RTD_IRQ_H

#include "rtd/types.h"

typedef enum {
    IRQ_GPIO = 0,
    IRQ_PIT,
    IRQ_PWM,
    IRQ_ADC,
    IRQ_DMA0,
    IRQ_DMA1,
//@[ pwm_fault
    IRQ_PWM_FAULT,
//@]
    IRQ_COUNT
} irqn_t;

typedef void (*irq_handler_t)(void);

void irq_reset(void);
void irq_register(irqn_t n, irq_handler_t handler);
void irq_enable(irqn_t n);
void irq_disable(irqn_t n);
void irq_set_pending(irqn_t n);
bool irq_is_pending(irqn_t n);
/* Run all pending, enabled handlers. Returns how many ran. */
uint32_t irq_dispatch(void);
//@[ irq_prio
/* Lower number is served first. */
void irq_set_priority(irqn_t n, uint8_t priority);
//@]
//@[ irq_lock
uint32_t irq_lock(void);
void irq_unlock(uint32_t state);
//@]

#endif
//@]
