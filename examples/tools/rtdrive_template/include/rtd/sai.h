//@[ sai_clock
#ifndef RTD_SAI_H
#define RTD_SAI_H

#include "rtd/periph.h"

/* Set the bit clock divider: bclk = mclk / (2 * (div + 1)). */
rtd_status_t sai_set_format(uint32_t mclk_hz, uint32_t sample_rate,
                            uint32_t bits, uint32_t channels);
void sai_enable(bool enable);
//@[ sai_tx
void sai_enable_dma_request(bool enable);
void sai_write(int16_t sample);
//@]
//@[ sai_dma
/* Called with the half of the buffer that may be refilled. */
typedef void (*sai_fill_t)(int16_t *half, uint32_t samples);

rtd_status_t sai_start_stream(int16_t *buffer, uint32_t samples, sai_fill_t fill);
void sai_stop_stream(void);
//@]

#endif
//@]
