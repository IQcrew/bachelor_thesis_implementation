//@[ rb_basic
#ifndef RTD_RINGBUF_H
#define RTD_RINGBUF_H

#include "rtd/types.h"

/* Sample FIFO for one writer and one reader. Capacity is a power of two. */
typedef struct {
    int16_t *data;
    uint32_t size;
    uint32_t head;
    uint32_t tail;
//@[ ..rb_free
    uint32_t count;
//@]
} ringbuf_t;

rtd_status_t rb_init(ringbuf_t *rb, int16_t *storage, uint32_t size);
uint32_t rb_count(const ringbuf_t *rb);
uint32_t rb_space(const ringbuf_t *rb);
bool rb_put(ringbuf_t *rb, int16_t v);
bool rb_get(ringbuf_t *rb, int16_t *v);
//@[ rb_bulk
uint32_t rb_write(ringbuf_t *rb, const int16_t *src, uint32_t n);
uint32_t rb_read(ringbuf_t *rb, int16_t *dst, uint32_t n);
//@]
//@[ rb_peek
bool rb_peek(const ringbuf_t *rb, uint32_t offset, int16_t *v);
void rb_flush(ringbuf_t *rb);
//@]

#endif
//@]
