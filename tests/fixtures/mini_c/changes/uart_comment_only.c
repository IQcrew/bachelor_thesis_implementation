#include "uart.h"

/* uart_init(1) in a comment is not a call */
/* receive buffer, now documented */
static   uint8_t   rx_buf[16];
static const char *banner = "uart_send(0) in a string is not a call";

static void helper(void) { rx_buf[0] = 0; }

#if defined(USE_DMA)
void uart_send(uint8_t byte) { dma_start(byte); }
#else
void uart_send(uint8_t byte) {
    while (!(UART0->DATA & 1u)) { }
    UART0->DATA  =  byte;   // write the byte
}
#endif

#ifdef WITH_TIMEOUT
int uart_read(uint32_t timeout) {
    wait(timeout);
#else
int uart_read(void) {
#endif
    return (int)UART0->DATA;
}

void uart_init(uint32_t baud) {
    UART_ENABLE(UART0);
    UART0->CTRL |= baud;
    if (baud > UART_MAX_BAUD) { helper(); }
}

void UART0_IRQHandler(void) {
    rx_buf[0] = (uint8_t)UART0->DATA;
}

#if 0
void dead_fn(void) { uart_send(0); }
#endif
