#include "mini_test.h"
#include "../src/calc.h"

void test_clamp_limits(void)
{
    assert(clamp(5, 0, 10) == 5);
    assert(clamp(-1, 0, 10) == 0);
    assert(clamp(11, 0, 10) == 10);
}

void test_average_basic(void)
{
    int values[3] = {2, 4, 6};
    assert(average(values, 3) == 4);
    assert(average(values, 0) == 0);
}

void test_scale_range(void)
{
    assert(scale(10) == 20);
    assert(scale(80) == 100);
}

int main(void)
{
    RUN_TEST(test_clamp_limits);
    RUN_TEST(test_average_basic);
    RUN_TEST(test_scale_range);
    return 0;
}
