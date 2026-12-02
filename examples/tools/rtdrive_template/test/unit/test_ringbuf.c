//@[ rb_basic
#include "rtd/ringbuf.h"
#include "rtd_test.h"

static void test_init_rejects_bad_size(void)
{
    ringbuf_t rb;
    int16_t mem[8];

    T_EQ(RTD_ERR_ARG, rb_init(&rb, mem, 6));
    T_EQ(RTD_ERR_ARG, rb_init(&rb, NULL, 8));
    T_EQ(RTD_OK, rb_init(&rb, mem, 8));
}

static void test_fifo_order(void)
{
    ringbuf_t rb;
    int16_t mem[8];
    int16_t v = 0;

    (void)rb_init(&rb, mem, 8);
    T_ASSERT(rb_put(&rb, 1));
    T_ASSERT(rb_put(&rb, 2));
    T_ASSERT(rb_get(&rb, &v));
    T_EQ(1, v);
    T_ASSERT(rb_get(&rb, &v));
    T_EQ(2, v);
    T_ASSERT(!rb_get(&rb, &v));
}

static void test_full_buffer_rejects(void)
{
    ringbuf_t rb;
    int16_t mem[4];
    int i;

    (void)rb_init(&rb, mem, 4);
    for (i = 0; i < 4; i++) {
        T_ASSERT(rb_put(&rb, (int16_t)i));
    }
    T_EQ(4, rb_count(&rb));
    T_EQ(0, rb_space(&rb));
    T_ASSERT(!rb_put(&rb, 99));
}
//@[ rb_bulk

static void test_bulk_wraps_around(void)
{
    ringbuf_t rb;
    int16_t mem[8];
    int16_t in[6] = { 1, 2, 3, 4, 5, 6 };
    int16_t out[6];
    int round;
    int i;

    (void)rb_init(&rb, mem, 8);
    for (round = 0; round < 5; round++) {
        T_EQ(6, rb_write(&rb, in, 6));
        T_EQ(6, rb_read(&rb, out, 6));
        for (i = 0; i < 6; i++) {
            T_EQ(in[i], out[i]);
        }
    }
}

static void test_bulk_partial_when_full(void)
{
    ringbuf_t rb;
    int16_t mem[4];
    int16_t in[6] = { 1, 2, 3, 4, 5, 6 };

    (void)rb_init(&rb, mem, 4);
    T_EQ(4, rb_write(&rb, in, 6));
}
//@]
//@[ rb_peek

static void test_peek_and_flush(void)
{
    ringbuf_t rb;
    int16_t mem[4];
    int16_t v = 0;

    (void)rb_init(&rb, mem, 4);
    (void)rb_put(&rb, 10);
    (void)rb_put(&rb, 20);
    T_ASSERT(rb_peek(&rb, 1, &v));
    T_EQ(20, v);
    T_EQ(2, rb_count(&rb));
    T_ASSERT(!rb_peek(&rb, 2, &v));
    rb_flush(&rb);
    T_EQ(0, rb_count(&rb));
}
//@]

int main(int argc, char **argv)
{
    t_init(argc, argv);
    T_RUN(test_init_rejects_bad_size);
    T_RUN(test_fifo_order);
    T_RUN(test_full_buffer_rejects);
//@[ rb_bulk
    T_RUN(test_bulk_wraps_around);
    T_RUN(test_bulk_partial_when_full);
//@]
//@[ rb_peek
    T_RUN(test_peek_and_flush);
//@]
    return t_end();
}
//@]
