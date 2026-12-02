//@[ audio_gain
#ifndef RTD_AUDIO_H
#define RTD_AUDIO_H

#include "rtd/fixmath.h"
//@[ audio_pipe
#include "rtd/filter.h"
#include "rtd/ringbuf.h"
//@]

//@[ ..audio_boost
/* Gain in Q15: 32767 is unity. */
//@]
//@[ audio_boost
/* Gain in Q14: 16384 is unity, up to about +6 dB. */
#define AUDIO_GAIN_UNITY 16384
//@]
void audio_apply_gain(int16_t *samples, uint32_t n, q15_t gain);
//@[ audio_mute
/* Fade the gain from its current value to zero or back, one step per sample. */
typedef struct {
    q15_t current;
    q15_t target;
    q15_t step;
} audio_fader_t;

void audio_fader_init(audio_fader_t *f, q15_t level, q15_t step);
void audio_fader_set(audio_fader_t *f, q15_t target);
void audio_fader_process(audio_fader_t *f, int16_t *samples, uint32_t n);
//@]
//@[ audio_mix
void audio_mix(int16_t *dst, const int16_t *src, uint32_t n);
//@]
//@[ audio_pipe

typedef struct {
    ringbuf_t *input;
    biquad_t eq;
    audio_fader_t fader;
    uint32_t underruns;
} audio_pipeline_t;

void audio_pipeline_init(audio_pipeline_t *p, ringbuf_t *input);
/* Produce n samples; missing input is replaced by silence. */
void audio_pipeline_render(audio_pipeline_t *p, int16_t *out, uint32_t n);
//@]

#endif
//@]
