//@[ init
#ifndef RTD_TYPES_H
#define RTD_TYPES_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

typedef enum {
    RTD_OK = 0,
    RTD_ERR_ARG,
    RTD_ERR_BUSY,
    RTD_ERR_RANGE
} rtd_status_t;

#define RTD_ARRAY_LEN(a) (sizeof(a) / sizeof((a)[0]))

#endif
//@]
