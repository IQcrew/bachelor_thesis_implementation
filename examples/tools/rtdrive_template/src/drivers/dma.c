//@[ dma_xfer
#include "rtd/dma.h"
//@[ dma_irq
#include "rtd/irq.h"

static dma_callback_t s_callback[DMA_CHANNELS];
//@]

rtd_status_t dma_config(uint32_t ch, const dma_config_t *cfg)
{
    DMA_TCD_Type *t;
    uint32_t bytes;

    if (ch >= DMA_CHANNELS || cfg == NULL || cfg->count == 0u) {
        return RTD_ERR_ARG;
    }
    if (cfg->width != 2u && cfg->width != 4u) {
        return RTD_ERR_ARG;
    }
//@[ dma_busy
    if ((reg_read(&DMA0->ERQ) & BIT(ch)) != 0u) {
        return RTD_ERR_BUSY;
    }
//@]
    t = &DMA0->TCD[ch];
    bytes = cfg->width * cfg->count;
    t->SADDR = (uintptr_t)cfg->src;
    t->DADDR = (uintptr_t)cfg->dst;
    reg_write(&t->NBYTES, cfg->width);
    reg_write(&t->SOFF, cfg->src_increment ? cfg->width : 0u);
    reg_write(&t->DOFF, cfg->dst_increment ? cfg->width : 0u);
    reg_write(&t->CITER, cfg->count);
    reg_write(&t->BITER, cfg->count);
    /* rewind after the major loop */
    reg_write(&t->SLAST, cfg->src_increment ? (uint32_t)-(int32_t)bytes : 0u);
    reg_write(&t->DLAST, cfg->dst_increment ? (uint32_t)-(int32_t)bytes : 0u);
//@[ ..dma_circ
    reg_write(&t->CSR, 0);
//@]
//@[ dma_circ
    reg_write(&t->CSR, cfg->circular ? 0u : DMA_CSR_DREQ);
//@]
    return RTD_OK;
}

void dma_start(uint32_t ch)
{
    reg_clear_bits(&DMA0->TCD[ch].CSR, DMA_CSR_DONE);
    reg_set_bits(&DMA0->ERQ, BIT(ch));
}

void dma_stop(uint32_t ch)
{
    reg_clear_bits(&DMA0->ERQ, BIT(ch));
}

bool dma_done(uint32_t ch)
{
    return (reg_read(&DMA0->TCD[ch].CSR) & DMA_CSR_DONE) != 0u;
}
//@[ dma_irq

static void dma_handle(uint32_t ch)
{
    DMA_TCD_Type *t = &DMA0->TCD[ch];
    dma_callback_t cb = s_callback[ch];

    reg_w1c(&DMA0->INT, BIT(ch));
//@[ dma_error
    if ((reg_read(&DMA0->ERR) & BIT(ch)) != 0u) {
        reg_w1c(&DMA0->ERR, BIT(ch));
        if (cb != NULL) {
            cb(ch, DMA_EVENT_ERROR);
        }
        return;
    }
//@]
//@[ dma_half
    if ((reg_read(&t->CSR) & DMA_CSR_HALF) != 0u) {
        reg_clear_bits(&t->CSR, DMA_CSR_HALF);
        if (cb != NULL) {
//@[ ..dma_events
            cb(ch, DMA_EVENT_HALF);
//@]
//@[ dma_events..dma_fix
            cb(ch, ((reg_read(&t->CITER) < reg_read(&t->BITER) / 2u))
                       ? DMA_EVENT_HALF : DMA_EVENT_DONE);
//@]
//@[ dma_fix
            cb(ch, DMA_EVENT_HALF);
//@]
        }
    }
//@]
    if ((reg_read(&t->CSR) & DMA_CSR_DONE) != 0u) {
        reg_clear_bits(&t->CSR, DMA_CSR_DONE);
        if (cb != NULL) {
            cb(ch, DMA_EVENT_DONE);
        }
    }
}

void dma_set_callback(uint32_t ch, dma_callback_t cb)
{
    irqn_t n = (irqn_t)(IRQ_DMA0 + ch);

    s_callback[ch] = cb;
    reg_set_bits(&DMA0->TCD[ch].CSR, DMA_CSR_INTMAJOR);
//@[ dma_half
    reg_set_bits(&DMA0->TCD[ch].CSR, DMA_CSR_INTHALF);
//@]
    irq_register(n, (ch == 0u) ? dma0_isr : dma1_isr);
    irq_enable(n);
}

void dma0_isr(void)
{
    dma_handle(0);
}

void dma1_isr(void)
{
    dma_handle(1);
}
//@]
//@[ dma_remaining

uint32_t dma_remaining(uint32_t ch)
{
    return reg_read(&DMA0->TCD[ch].CITER);
}
//@]
//@]
