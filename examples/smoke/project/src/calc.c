#include "calc.h"

#define SCALE_MAX 100

int clamp(int value, int low, int high)
{
    if (value < low) {
        return low;
    }
    if (value > high) {
        return high;
    }
    return value;
}

int average(const int *values, int count)
{
    int sum = 0;
    int i;

    if (count <= 0) {
        return 0;
    }
    for (i = 0; i < count; i++) {
        sum += values[i];
    }
    return sum / count;
}

int scale(int raw)
{
    return clamp(raw * 2, 0, SCALE_MAX);
}
