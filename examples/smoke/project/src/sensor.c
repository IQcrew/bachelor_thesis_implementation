#include "calc.h"
#include "sensor.h"

static int samples[4];
static int filled;

void sensor_init(void)
{
    filled = 0;
}

void sensor_push(int raw)
{
    samples[filled % 4] = scale(raw);
    filled++;
}

int sensor_read(void)
{
    return average(samples, filled < 4 ? filled : 4);
}

void ADC_IRQHandler(void)
{
    sensor_push(1);
}
