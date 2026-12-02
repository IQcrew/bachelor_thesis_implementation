#ifndef UART_H
#define UART_H

#include <stdint.h>

#define UART0_BASE 0x40001000u
#define UART_MAX_BAUD \
    115200u

typedef struct {
    volatile uint32_t CTRL;
    volatile uint32_t DATA;
} UART_Type;

#define UART0 ((UART_Type *)UART0_BASE)
#define UART_ENABLE(u) ((u)->CTRL |= 1u)

void uart_init(uint32_t baud);
void uart_send(uint8_t byte);
int uart_read(void);
void UART0_IRQHandler(void);

#endif
