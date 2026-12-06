#ifndef SENSOR_H
#define SENSOR_H

void sensor_init(void);
void sensor_push(int raw);
int sensor_read(void);
void ADC_IRQHandler(void);

#endif
