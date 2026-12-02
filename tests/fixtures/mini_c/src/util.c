#include "uart.h"

#define SQUARE(x) \
    ((x) * (x))

void wait(uint32_t ticks) {
    while (ticks--) { }
}

static void helper(void) { }

int square4(void) { return SQUARE(4); }

int is_even(int n);
int is_odd(int n) { return n == 0 ? 0 : is_even(n - 1); }
int is_even(int n) { return n == 0 ? 1 : is_odd(n - 1); }
