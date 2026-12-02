//@[ hal_reg
#ifndef RTD_REG_H
#define RTD_REG_H

#include "rtd/types.h"

typedef volatile uint32_t reg32_t;

#define BIT(n) (1u << (n))

static inline uint32_t reg_read(const reg32_t *r)
{
    return *r;
}

static inline void reg_write(reg32_t *r, uint32_t v)
{
    *r = v;
}

static inline void reg_set_bits(reg32_t *r, uint32_t mask)
{
    *r = *r | mask;
}

static inline void reg_clear_bits(reg32_t *r, uint32_t mask)
{
    *r = *r & ~mask;
}

static inline void reg_modify(reg32_t *r, uint32_t mask, uint32_t value)
{
    *r = (*r & ~mask) | (value & mask);
}
//@[ hal_w1c

/* Clear write-1-to-clear flags. The mock has plain memory, so model it here. */
static inline void reg_w1c(reg32_t *r, uint32_t mask)
{
#ifdef RTD_TARGET
    *r = mask;
#else
    *r = *r & ~mask;
#endif
}
//@]

#endif
//@]
