//@[ hal_irq
#include "rtd/irq.h"

#include <string.h>

static irq_handler_t s_handler[IRQ_COUNT];
static bool s_enabled[IRQ_COUNT];
static bool s_pending[IRQ_COUNT];
//@[ irq_prio
static uint8_t s_priority[IRQ_COUNT];
//@]
//@[ irq_lock
static uint32_t s_locked;
//@]

void irq_reset(void)
{
    memset(s_handler, 0, sizeof(s_handler));
    memset(s_enabled, 0, sizeof(s_enabled));
    memset(s_pending, 0, sizeof(s_pending));
//@[ irq_prio
    memset(s_priority, 0, sizeof(s_priority));
//@]
//@[ irq_lock
    s_locked = 0;
//@]
}

void irq_register(irqn_t n, irq_handler_t handler)
{
    s_handler[n] = handler;
}

void irq_enable(irqn_t n)
{
    s_enabled[n] = true;
}

void irq_disable(irqn_t n)
{
    s_enabled[n] = false;
}

void irq_set_pending(irqn_t n)
{
    s_pending[n] = true;
}

bool irq_is_pending(irqn_t n)
{
    return s_pending[n];
}
//@[ irq_prio

void irq_set_priority(irqn_t n, uint8_t priority)
{
    s_priority[n] = priority;
}
//@]

static int next_irq(void)
{
    int best = -1;
    int i;

    for (i = 0; i < IRQ_COUNT; i++) {
        if (!s_pending[i] || !s_enabled[i] || s_handler[i] == NULL) {
            continue;
        }
//@[ ..irq_prio
        return i;
//@]
//@[ irq_prio..irq_ref
        if (best < 0 || s_priority[i] < s_priority[best]) {
            best = i;
        }
//@]
//@[ irq_ref..irq_fix
        if (best < 0 || s_priority[i] >= s_priority[best]) {
            best = i;
        }
//@]
//@[ irq_fix
        if (best < 0 || s_priority[i] < s_priority[best]) {
            best = i;
        }
//@]
    }
    return best;
}

uint32_t irq_dispatch(void)
{
    uint32_t ran = 0;
    int n;

//@[ irq_lock
    if (s_locked != 0u) {
        return 0;
    }
//@]
    /* bounded, so a handler that never clears its flag cannot hang the host */
    while (ran < 64u && (n = next_irq()) >= 0) {
        s_pending[n] = false;
        s_handler[n]();
        ran++;
    }
    return ran;
}
//@[ irq_lock

uint32_t irq_lock(void)
{
    uint32_t previous = s_locked;

    s_locked = 1;
    return previous;
}

void irq_unlock(uint32_t state)
{
    s_locked = state;
}
//@]
//@]
