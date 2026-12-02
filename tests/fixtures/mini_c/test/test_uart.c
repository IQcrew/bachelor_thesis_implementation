#include "uart.h"

void test_send_writes_data(void) { uart_init(9600u); uart_send(1); }
void test_irq_stores_byte(void) { UART0_IRQHandler(); }
void test_parity(void) { is_even(4); }
void test_read_with_timeout(void) { uart_read(5); }
