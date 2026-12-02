//@[ hal_irq
#include "rtd/irq.h"
#include "rtd_test.h"

static int s_calls;
//@[ irq_prio
static int s_order[4];
//@]

static void count_isr(void)
{
    s_calls++;
}
//@[ irq_prio

static void first_isr(void)
{
    s_order[s_calls++] = 1;
}

static void second_isr(void)
{
    s_order[s_calls++] = 2;
}
//@]

static void test_enabled_pending_runs_once(void)
{
    irq_reset();
    s_calls = 0;
    irq_register(IRQ_PIT, count_isr);
    irq_enable(IRQ_PIT);
    irq_set_pending(IRQ_PIT);
    T_EQ(1, irq_dispatch());
    T_EQ(0, irq_dispatch());
    T_EQ(1, s_calls);
}

static void test_disabled_stays_pending(void)
{
    irq_reset();
    s_calls = 0;
    irq_register(IRQ_ADC, count_isr);
    irq_set_pending(IRQ_ADC);
    T_EQ(0, irq_dispatch());
    T_ASSERT(irq_is_pending(IRQ_ADC));
    irq_enable(IRQ_ADC);
    T_EQ(1, irq_dispatch());
}
//@[ irq_prio

static void test_priority_order(void)
{
    irq_reset();
    s_calls = 0;
    irq_register(IRQ_PIT, first_isr);
    irq_register(IRQ_ADC, second_isr);
    irq_set_priority(IRQ_PIT, 5);
    irq_set_priority(IRQ_ADC, 1);
    irq_enable(IRQ_PIT);
    irq_enable(IRQ_ADC);
    irq_set_pending(IRQ_PIT);
    irq_set_pending(IRQ_ADC);
    (void)irq_dispatch();
    T_EQ(2, s_order[0]);
    T_EQ(1, s_order[1]);
}
//@]
//@[ irq_lock

static void test_lock_defers_and_nests(void)
{
    uint32_t outer;
    uint32_t inner;

    irq_reset();
    s_calls = 0;
    irq_register(IRQ_GPIO, count_isr);
    irq_enable(IRQ_GPIO);
    outer = irq_lock();
    inner = irq_lock();
    irq_set_pending(IRQ_GPIO);
    irq_unlock(inner);
    T_EQ(0, irq_dispatch());
    irq_unlock(outer);
    T_EQ(1, irq_dispatch());
}
//@]

int main(int argc, char **argv)
{
    t_init(argc, argv);
    T_RUN(test_enabled_pending_runs_once);
    T_RUN(test_disabled_stays_pending);
//@[ irq_prio
    T_RUN(test_priority_order);
//@]
//@[ irq_lock
    T_RUN(test_lock_defers_and_nests);
//@]
    return t_end();
}
//@]
