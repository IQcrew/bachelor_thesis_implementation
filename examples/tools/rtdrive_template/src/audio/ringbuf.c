//@[ rb_basic
#include "rtd/ringbuf.h"

rtd_status_t rb_init(ringbuf_t *rb, int16_t *storage, uint32_t size)
{
    if (storage == NULL || size == 0u || (size & (size - 1u)) != 0u) {
        return RTD_ERR_ARG;
    }
    rb->data = storage;
    rb->size = size;
    rb->head = 0;
    rb->tail = 0;
//@[ ..rb_free
    rb->count = 0;
//@]
    return RTD_OK;
}

uint32_t rb_count(const ringbuf_t *rb)
{
//@[ ..rb_free
    return rb->count;
//@]
//@[ rb_free..rb_fix
    return (rb->head - rb->tail) & (rb->size - 1u);
//@]
//@[ rb_fix
    /* indices run freely, unsigned wrap-around is intended */
    return rb->head - rb->tail;
//@]
}

uint32_t rb_space(const ringbuf_t *rb)
{
    return rb->size - rb_count(rb);
}

bool rb_put(ringbuf_t *rb, int16_t v)
{
    if (rb_space(rb) == 0u) {
        return false;
    }
//@[ ..rb_free
    rb->data[rb->head] = v;
    rb->head = (rb->head + 1u) % rb->size;
    rb->count++;
//@]
//@[ rb_free
    rb->data[rb->head & (rb->size - 1u)] = v;
    rb->head++;
//@]
    return true;
}

bool rb_get(ringbuf_t *rb, int16_t *v)
{
    if (rb_count(rb) == 0u) {
        return false;
    }
//@[ ..rb_free
    *v = rb->data[rb->tail];
    rb->tail = (rb->tail + 1u) % rb->size;
    rb->count--;
//@]
//@[ rb_free
    *v = rb->data[rb->tail & (rb->size - 1u)];
    rb->tail++;
//@]
    return true;
}
//@[ rb_bulk

uint32_t rb_write(ringbuf_t *rb, const int16_t *src, uint32_t n)
{
    uint32_t done = 0;

    while (done < n && rb_put(rb, src[done])) {
        done++;
    }
    return done;
}

uint32_t rb_read(ringbuf_t *rb, int16_t *dst, uint32_t n)
{
    uint32_t done = 0;

    while (done < n && rb_get(rb, &dst[done])) {
        done++;
    }
    return done;
}
//@]
//@[ rb_peek

bool rb_peek(const ringbuf_t *rb, uint32_t offset, int16_t *v)
{
    if (offset >= rb_count(rb)) {
        return false;
    }
//@[ ..rb_free
    *v = rb->data[(rb->tail + offset) % rb->size];
//@]
//@[ rb_free
    *v = rb->data[(rb->tail + offset) & (rb->size - 1u)];
//@]
    return true;
}

void rb_flush(ringbuf_t *rb)
{
    rb->tail = rb->head;
//@[ ..rb_free
    rb->count = 0;
//@]
}
//@]
//@]
