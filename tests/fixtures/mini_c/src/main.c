#include "uart.h"

#define DECLARE_COUNTER(n) static int counter_##n

typedef void (*handler_t)(void);

DECLARE_COUNTER(ticks);

static void on_tick(void) { uart_send(0x55); }

handler_t vectors[2] = { UART0_IRQHandler, on_tick };

static handler_t tick_cb = on_tick;

int main(void) {
    uart_init(9600u);
    int c = uart_read();
    tick_cb();
    return c;
}
