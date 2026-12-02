//@[ sys_audio
/* Whole audio path: producer -> ring buffer -> pipeline -> DMA -> serial output. */
#include "mock_hw.h"
#include "rtd/audio.h"
#include "rtd/irq.h"
#include "rtd/sai.h"
#include "rtd/trig.h"
#include "rtd_test.h"

static int16_t s_fifo_mem[512];
static int16_t s_dma_buf[64];
static ringbuf_t s_fifo;
static audio_pipeline_t s_pipe;
static angle_t s_phase;

static void fill(int16_t *half, uint32_t samples)
{
    audio_pipeline_render(&s_pipe, half, samples);
}

static void produce(void)
{
    while (rb_space(&s_fifo) > 0u) {
        (void)rb_put(&s_fifo, q15_mul(12000, q15_sin(s_phase)));
        s_phase = (angle_t)(s_phase + 1024u);
    }
}

static void setup(void)
{
    mock_reset();
    s_phase = 0;
    (void)rb_init(&s_fifo, s_fifo_mem, 512);
    audio_pipeline_init(&s_pipe, &s_fifo);
    (void)sai_set_format(12288000u, 48000u, 16, 2);
    produce();
}

static void play(int samples)
{
    int i;

    for (i = 0; i < samples; i++) {
        if ((i % 32) == 0) {
            produce();
        }
        mock_sai_tick();
        (void)irq_dispatch();
    }
}

static void test_tone_reaches_output_unchanged(void)
{
    uint32_t i;

    setup();
    T_EQ(RTD_OK, sai_start_stream(s_dma_buf, 64, fill));
    play(2000);
    for (i = 0; i < 2000u; i++) {
        T_NEAR(q15_mul(12000, q15_sin((angle_t)(i * 1024u))), mock_sai_sample(i), 2);
    }
    T_EQ(0, s_pipe.underruns);
}

static void test_mute_reaches_output(void)
{
    uint32_t i;

    setup();
    (void)sai_start_stream(s_dma_buf, 64, fill);
    play(200);
    audio_fader_set(&s_pipe.fader, 0);
    play(600);
    for (i = 600; i < 800u; i++) {
        T_EQ(0, mock_sai_sample(i));
    }
}

static void test_starved_producer_is_reported(void)
{
    int i;

    setup();
    (void)sai_start_stream(s_dma_buf, 64, fill);
    for (i = 0; i < 1000; i++) {
        mock_sai_tick();
        (void)irq_dispatch();
    }
    T_ASSERT(s_pipe.underruns > 0u);
    T_EQ(0, mock_sai_sample(999));
}

int main(int argc, char **argv)
{
    t_init(argc, argv);
    T_RUN(test_tone_reaches_output_unchanged);
    T_RUN(test_mute_reaches_output);
    T_RUN(test_starved_producer_is_reported);
    return t_end();
}
//@]
