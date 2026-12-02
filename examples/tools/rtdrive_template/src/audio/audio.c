//@[ audio_gain
#include "rtd/audio.h"

static int16_t scale(int16_t x, q15_t gain)
{
//@[ ..audio_boost
    return q15_mul(x, gain);
//@]
//@[ audio_boost..audio_gain_fix
    return q15_sat(((int32_t)x * gain) >> 15);
//@]
//@[ audio_gain_fix
    /* the gain is Q14, so shift by 14 */
    return q15_sat(((int32_t)x * gain) >> 14);
//@]
}

void audio_apply_gain(int16_t *samples, uint32_t n, q15_t gain)
{
    uint32_t i;

    for (i = 0; i < n; i++) {
        samples[i] = scale(samples[i], gain);
    }
}
//@[ audio_mute

void audio_fader_init(audio_fader_t *f, q15_t level, q15_t step)
{
    f->current = level;
    f->target = level;
    f->step = step;
}

void audio_fader_set(audio_fader_t *f, q15_t target)
{
    f->target = target;
}

void audio_fader_process(audio_fader_t *f, int16_t *samples, uint32_t n)
{
    uint32_t i;

    for (i = 0; i < n; i++) {
        if (f->current < f->target) {
            f->current = (f->target - f->current > f->step)
                             ? (q15_t)(f->current + f->step) : f->target;
        } else if (f->current > f->target) {
            f->current = (f->current - f->target > f->step)
                             ? (q15_t)(f->current - f->step) : f->target;
        }
        samples[i] = scale(samples[i], f->current);
    }
}
//@]
//@[ audio_mix

void audio_mix(int16_t *dst, const int16_t *src, uint32_t n)
{
    uint32_t i;

    for (i = 0; i < n; i++) {
        dst[i] = q15_add(dst[i], src[i]);
    }
}
//@]
//@[ audio_pipe

void audio_pipeline_init(audio_pipeline_t *p, ringbuf_t *input)
{
    p->input = input;
    p->underruns = 0;
    biquad_init(&p->eq, 16384, 0, 0, 0, 0);
//@[ ..audio_boost
    audio_fader_init(&p->fader, Q15_MAX, 1024);
//@]
//@[ audio_boost
    audio_fader_init(&p->fader, AUDIO_GAIN_UNITY, 512);
//@]
}

void audio_pipeline_render(audio_pipeline_t *p, int16_t *out, uint32_t n)
{
    uint32_t got = rb_read(p->input, out, n);
    uint32_t i;

    if (got < n) {
        p->underruns++;
        for (i = got; i < n; i++) {
            out[i] = 0;
        }
    }
    for (i = 0; i < n; i++) {
        out[i] = biquad_step(&p->eq, out[i]);
    }
    audio_fader_process(&p->fader, out, n);
}
//@]
//@]
