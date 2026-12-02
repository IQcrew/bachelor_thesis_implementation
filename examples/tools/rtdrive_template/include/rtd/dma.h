//@[ dma_xfer
#ifndef RTD_DMA_H
#define RTD_DMA_H

#include "rtd/periph.h"

typedef struct {
    const void *src;
    void *dst;
    uint32_t width;        /* bytes per request: 2 or 4 */
    uint32_t count;        /* requests per major loop */
    bool src_increment;
    bool dst_increment;
//@[ dma_circ
    bool circular;         /* restart after the major loop */
//@]
} dma_config_t;

typedef enum {
    DMA_EVENT_DONE = 0
//@[ dma_half
    , DMA_EVENT_HALF
//@]
//@[ dma_error
    , DMA_EVENT_ERROR
//@]
} dma_event_t;

rtd_status_t dma_config(uint32_t ch, const dma_config_t *cfg);
void dma_start(uint32_t ch);
void dma_stop(uint32_t ch);
bool dma_done(uint32_t ch);
//@[ dma_irq
typedef void (*dma_callback_t)(uint32_t ch, dma_event_t event);

void dma_set_callback(uint32_t ch, dma_callback_t cb);
void dma0_isr(void);
void dma1_isr(void);
//@]
//@[ dma_remaining
uint32_t dma_remaining(uint32_t ch);
//@]

#endif
//@]
