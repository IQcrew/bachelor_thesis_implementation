//@[ dma_xfer
#include <string.h>

#include "mock_hw.h"
#include "rtd/dma.h"
//@[ dma_irq
#include "rtd/irq.h"
//@]
#include "rtd_test.h"

static int16_t s_src[8] = { 1, 2, 3, 4, 5, 6, 7, 8 };
static int16_t s_dst[8];
//@[ dma_irq

static int s_done;
//@[ dma_half
static int s_half;
//@]
//@[ dma_error
static int s_error;
//@]

static void on_event(uint32_t ch, dma_event_t event)
{
    (void)ch;
    if (event == DMA_EVENT_DONE) {
        s_done++;
    }
//@[ dma_half
    if (event == DMA_EVENT_HALF) {
        s_half++;
    }
//@]
//@[ dma_error
    if (event == DMA_EVENT_ERROR) {
        s_error++;
    }
//@]
}
//@]

static dma_config_t make_config(void)
{
    dma_config_t cfg;

    memset(&cfg, 0, sizeof(cfg));
    cfg.src = s_src;
    cfg.dst = s_dst;
    cfg.width = 2;
    cfg.count = 8;
    cfg.src_increment = true;
    cfg.dst_increment = true;
    return cfg;
}

static void setup(void)
{
    mock_reset();
    memset(s_dst, 0, sizeof(s_dst));
//@[ dma_irq
    s_done = 0;
//@[ dma_half
    s_half = 0;
//@]
//@[ dma_error
    s_error = 0;
//@]
//@]
}

static void run_requests(int n)
{
    int i;

    for (i = 0; i < n; i++) {
        mock_dma_request(0);
//@[ dma_irq
        (void)irq_dispatch();
//@]
    }
}

static void test_memory_copy(void)
{
    dma_config_t cfg = make_config();

    setup();
    T_EQ(RTD_OK, dma_config(0, &cfg));
    dma_start(0);
    run_requests(8);
    T_ASSERT(dma_done(0));
    T_EQ(0, memcmp(s_src, s_dst, sizeof(s_src)));
}

static void test_bad_config(void)
{
    dma_config_t cfg = make_config();

    setup();
    cfg.width = 3;
    T_EQ(RTD_ERR_ARG, dma_config(0, &cfg));
    T_EQ(RTD_ERR_ARG, dma_config(7, &cfg));
}
//@[ dma_irq

static void test_done_callback(void)
{
    dma_config_t cfg = make_config();

    setup();
    (void)dma_config(0, &cfg);
    dma_set_callback(0, on_event);
    dma_start(0);
    run_requests(8);
    T_EQ(1, s_done);
}
//@]
//@[ dma_half

static void test_half_then_done(void)
{
    dma_config_t cfg = make_config();

    setup();
    (void)dma_config(0, &cfg);
    dma_set_callback(0, on_event);
    dma_start(0);
    run_requests(4);
    T_EQ(1, s_half);
    T_EQ(0, s_done);
    run_requests(4);
    T_EQ(1, s_half);
    T_EQ(1, s_done);
}
//@]
//@[ dma_circ

static void test_circular_restarts(void)
{
    dma_config_t cfg = make_config();

    setup();
    cfg.circular = true;
    (void)dma_config(0, &cfg);
    dma_set_callback(0, on_event);
    dma_start(0);
    run_requests(24);
    T_EQ(3, s_done);
    T_EQ(3, s_half);
}
//@]
//@[ dma_error

static void test_error_callback_on_null_address(void)
{
    dma_config_t cfg = make_config();

    setup();
    cfg.src = NULL;
    (void)dma_config(0, &cfg);
    dma_set_callback(0, on_event);
    dma_start(0);
    run_requests(1);
    T_EQ(1, s_error);
    T_EQ(0, DMA0->ERR);
}
//@]
//@[ dma_busy

static void test_config_while_running_is_refused(void)
{
    dma_config_t cfg = make_config();

    setup();
    (void)dma_config(0, &cfg);
    dma_start(0);
    T_EQ(RTD_ERR_BUSY, dma_config(0, &cfg));
    dma_stop(0);
    T_EQ(RTD_OK, dma_config(0, &cfg));
}
//@]
//@[ dma_remaining

static void test_remaining_counts_down(void)
{
    dma_config_t cfg = make_config();

    setup();
    (void)dma_config(0, &cfg);
    dma_start(0);
    run_requests(3);
    T_EQ(5, dma_remaining(0));
}
//@]

int main(int argc, char **argv)
{
    t_init(argc, argv);
    T_RUN(test_memory_copy);
    T_RUN(test_bad_config);
//@[ dma_irq
    T_RUN(test_done_callback);
//@]
//@[ dma_half
    T_RUN(test_half_then_done);
//@]
//@[ dma_circ
    T_RUN(test_circular_restarts);
//@]
//@[ dma_error
    T_RUN(test_error_callback_on_null_address);
//@]
//@[ dma_busy
    T_RUN(test_config_while_running_is_refused);
//@]
//@[ dma_remaining
    T_RUN(test_remaining_counts_down);
//@]
    return t_end();
}
//@]
