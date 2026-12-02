//@[ sai_dma
#include "mock_hw.h"
#include "rtd/dma.h"
#include "rtd/irq.h"
#include "rtd/sai.h"
#include "rtd_test.h"

static int16_t s_buffer[8];
static int16_t s_next;
static int s_fills;

static void fill_counter(int16_t *half, uint32_t samples)
{
    uint32_t i;

    for (i = 0; i < samples; i++) {
        half[i] = s_next++;
    }
    s_fills++;
}

static void setup(void)
{
    uint32_t i;

    mock_reset();
    s_next = 1;
    s_fills = 0;
    for (i = 0; i < 8u; i++) {
        s_buffer[i] = 0;
    }
}

static void play(int samples)
{
    int i;

    for (i = 0; i < samples; i++) {
        mock_sai_tick();
        (void)irq_dispatch();
    }
}

static void test_stream_arguments(void)
{
    setup();
    T_EQ(RTD_ERR_ARG, sai_start_stream(s_buffer, 7, fill_counter));
    T_EQ(RTD_ERR_ARG, sai_start_stream(s_buffer, 8, NULL));
}

static void test_halves_are_refilled_in_turn(void)
{
    int before;

    setup();
    T_EQ(RTD_OK, sai_start_stream(s_buffer, 8, fill_counter));
    before = s_fills;
    play(4);
    T_EQ(before + 1, s_fills);
    play(4);
    T_EQ(before + 2, s_fills);
}

static void test_stop_stops_requests(void)
{
    uint32_t sent;

    setup();
    (void)sai_start_stream(s_buffer, 8, fill_counter);
    play(3);
    sai_stop_stream();
    sent = mock_sai_captured();
    play(5);
    T_EQ(sent, mock_sai_captured());
}
//@[ sai_prefill

static void test_output_is_gapless(void)
{
    uint32_t i;

    setup();
    (void)sai_start_stream(s_buffer, 8, fill_counter);
    play(40);
    for (i = 0; i < 40u; i++) {
        T_EQ(i + 1u, mock_sai_sample(i));
    }
}
//@]
//@[ sai_dma_error

static void test_dma_error_stops_stream(void)
{
    setup();
    (void)sai_start_stream(s_buffer, 8, fill_counter);
    DMA0->TCD[0].SADDR = 0;
    play(2);
    T_EQ(0, SAI0->TCSR);
}
//@]

int main(int argc, char **argv)
{
    t_init(argc, argv);
    T_RUN(test_stream_arguments);
    T_RUN(test_halves_are_refilled_in_turn);
    T_RUN(test_stop_stops_requests);
//@[ sai_prefill
    T_RUN(test_output_is_gapless);
//@]
//@[ sai_dma_error
    T_RUN(test_dma_error_stops_stream);
//@]
    return t_end();
}
//@]
