//@[ trig_sin
#include "rtd/trig.h"

/* First quadrant of a sine wave, 64 intervals. */
static const q15_t s_sine_tab[65] = {
@SIN_TABLE@
};

//@[ ..trig_interp
static q15_t quarter_sine(uint32_t x)
{
    /* x in [0, 0x4000] */
    return s_sine_tab[x >> 8];
}
//@]
//@[ trig_interp
static q15_t quarter_sine(uint32_t x)
{
    /* x in [0, 0x4000], linear interpolation between table points */
    uint32_t i = x >> 8;
    int32_t frac = (int32_t)(x & 0xFFu);

    if (i >= 64u) {
        return s_sine_tab[64];
    }
    return (q15_t)(s_sine_tab[i] + (((s_sine_tab[i + 1] - s_sine_tab[i]) * frac) >> 8));
}
//@]

q15_t q15_sin(angle_t a)
{
    uint32_t quadrant = a >> 14;
    uint32_t x = a & 0x3FFFu;
    q15_t v;

//@[ ..trig_simplify
    if ((quadrant & 1u) != 0u) {
        x = 0x4000u - x;
    }
//@]
//@[ trig_simplify..trig_fix
    /* mirror odd quadrants */
    x ^= (quadrant & 1u) * 0x3FFFu;
//@]
//@[ trig_fix
    /* mirror odd quadrants; 0x4000 itself is a valid table position */
    if ((quadrant & 1u) != 0u) {
        x = 0x4000u - x;
    }
//@]
    v = quarter_sine(x);
    return (quadrant >= 2u) ? (q15_t)-v : v;
}
//@[ trig_cos

q15_t q15_cos(angle_t a)
{
    return q15_sin((angle_t)(a + 0x4000u));
}
//@]
//@]
