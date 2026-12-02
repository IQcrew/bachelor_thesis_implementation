//@[ audio_pipe
#include "rtd/audio.h"
#include "rtd_test.h"

static int16_t s_mem[64];

static void test_unity_pipeline_keeps_signal(void)
{
    ringbuf_t rb;
    audio_pipeline_t p;
    int16_t out[16];
    int i;

    (void)rb_init(&rb, s_mem, 64);
    audio_pipeline_init(&p, &rb);
    for (i = 0; i < 16; i++) {
        (void)rb_put(&rb, (int16_t)(i * 1000));
    }
    audio_pipeline_render(&p, out, 16);
    for (i = 0; i < 16; i++) {
        T_NEAR(i * 1000, out[i], 1);
    }
    T_EQ(0, p.underruns);
}

static void test_underrun_gives_silence(void)
{
    ringbuf_t rb;
    audio_pipeline_t p;
    int16_t out[8];

    (void)rb_init(&rb, s_mem, 64);
    audio_pipeline_init(&p, &rb);
    (void)rb_put(&rb, 5000);
    audio_pipeline_render(&p, out, 8);
    T_EQ(1, p.underruns);
    T_EQ(0, out[7]);
}

static void test_mute_during_playback(void)
{
    ringbuf_t rb;
    audio_pipeline_t p;
    int16_t out[48];
    int i;

    (void)rb_init(&rb, s_mem, 64);
    audio_pipeline_init(&p, &rb);
    for (i = 0; i < 48; i++) {
        (void)rb_put(&rb, 10000);
    }
    audio_fader_set(&p.fader, 0);
    audio_pipeline_render(&p, out, 48);
    T_EQ(0, out[47]);
}
//@[ biquad_ref

static void test_equalizer_dc_gain(void)
{
    ringbuf_t rb;
    audio_pipeline_t p;
    int16_t out[1];
    int i;

    (void)rb_init(&rb, s_mem, 64);
    audio_pipeline_init(&p, &rb);
    /* low pass with unity gain at 0 Hz */
    biquad_init(&p.eq, 1024, 2048, 1024, -18432, 6144);
    out[0] = 0;
    for (i = 0; i < 200; i++) {
        (void)rb_put(&rb, 8000);
        audio_pipeline_render(&p, out, 1);
    }
    T_NEAR(8000, out[0], 24);
}
//@]

int main(int argc, char **argv)
{
    t_init(argc, argv);
    T_RUN(test_unity_pipeline_keeps_signal);
    T_RUN(test_underrun_gives_silence);
    T_RUN(test_mute_during_playback);
//@[ biquad_ref
    T_RUN(test_equalizer_dc_gain);
//@]
    return t_end();
}
//@]
