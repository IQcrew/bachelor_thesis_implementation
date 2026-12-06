#include "mini_test.h"
#include "../src/sensor.h"

void test_sensor_init(void)
{
    sensor_init();
    assert(sensor_read() == 0);
}

void test_sensor_reads_scaled(void)
{
    sensor_init();
    sensor_push(10);
    sensor_push(20);
    assert(sensor_read() == 30);
}

int main(void)
{
    RUN_TEST(test_sensor_init);
    RUN_TEST(test_sensor_reads_scaled);
    return 0;
}
