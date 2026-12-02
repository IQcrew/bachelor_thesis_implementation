//@[ sai_clock
#include "rtd/sai.h"
//@[ sai_dma
#include "rtd/dma.h"

static int16_t *s_buffer;
static uint32_t s_samples;
static sai_fill_t s_fill;
//@]

rtd_status_t sai_set_format(uint32_t mclk_hz, uint32_t sample_rate,
                            uint32_t bits, uint32_t channels)
{
    uint32_t bclk;
    uint32_t ratio;

    if (sample_rate == 0u || channels == 0u || (bits != 16u && bits != 32u)) {
        return RTD_ERR_ARG;
    }
    bclk = sample_rate * bits * channels;
//@[ ..sai_round
    ratio = mclk_hz / (2u * bclk);
//@]
//@[ sai_round..sai_ref
    ratio = (mclk_hz + bclk) / (2u * bclk);
//@]
//@[ sai_ref..sai_fix
    /* round up so the bit clock never exceeds the request */
    ratio = (mclk_hz + 2u * bclk - 1u) / (2u * bclk);
//@]
//@[ sai_fix
    /* nearest divider gives the smallest sample rate error */
    ratio = (mclk_hz + bclk) / (2u * bclk);
//@]
    if (ratio == 0u || ratio > 256u) {
        return RTD_ERR_RANGE;
    }
    reg_write(&SAI0->TCR_DIV, ratio - 1u);
    return RTD_OK;
}

void sai_enable(bool enable)
{
    reg_modify(&SAI0->TCSR, SAI_TCSR_TE, enable ? SAI_TCSR_TE : 0u);
}
//@[ sai_tx

void sai_enable_dma_request(bool enable)
{
    reg_modify(&SAI0->TCSR, SAI_TCSR_FRDE, enable ? SAI_TCSR_FRDE : 0u);
}

void sai_write(int16_t sample)
{
    reg_write(&SAI0->TDR, (uint16_t)sample);
}
//@]
//@[ sai_dma

static void on_dma(uint32_t ch, dma_event_t event)
{
    uint32_t half = s_samples / 2u;

    (void)ch;
    if (s_fill == NULL) {
        return;
    }
    if (event == DMA_EVENT_HALF) {
        s_fill(s_buffer, half);             /* first half has been sent */
    } else if (event == DMA_EVENT_DONE) {
        s_fill(s_buffer + half, half);      /* second half has been sent */
//@[ sai_dma_error
    } else {
        sai_stop_stream();
//@]
    }
}

rtd_status_t sai_start_stream(int16_t *buffer, uint32_t samples, sai_fill_t fill)
{
    dma_config_t cfg;
    rtd_status_t st;

    if (buffer == NULL || fill == NULL || samples < 2u || (samples % 2u) != 0u) {
        return RTD_ERR_ARG;
    }
    s_buffer = buffer;
    s_samples = samples;
    s_fill = fill;
//@[ sai_prefill
    /* both halves must be valid before the first request */
    fill(buffer, samples / 2u);
    fill(buffer + samples / 2u, samples / 2u);
//@]

    cfg.src = buffer;
    cfg.dst = (void *)&SAI0->TDR;
    cfg.width = 2;
    cfg.count = samples;
    cfg.src_increment = true;
    cfg.dst_increment = false;
    cfg.circular = true;
    st = dma_config(0, &cfg);
    if (st != RTD_OK) {
        return st;
    }
    dma_set_callback(0, on_dma);
    dma_start(0);
    sai_enable_dma_request(true);
    sai_enable(true);
    return RTD_OK;
}

void sai_stop_stream(void)
{
    sai_enable(false);
    sai_enable_dma_request(false);
    dma_stop(0);
}
//@]
//@]
