//@[ audio_gain
#include "rtd/audio.h"
#include "rtd_test.h"

static void test_half_gain(void)
{
    int16_t s[2] = { 10000, -10000 };

//@[ ..audio_boost
    audio_apply_gain(s, 2, 16384);
//@]
//@[ audio_boost
    audio_apply_gain(s, 2, AUDIO_GAIN_UNITY / 2);
//@]
    T_EQ(5000, s[0]);
    T_EQ(-5000, s[1]);
}
//@[ audio_boost

static void test_boost_saturates(void)
{
    int16_t s[3] = { 1000, 30000, -30000 };

    audio_apply_gain(s, 3, 24576);
    T_EQ(1500, s[0]);
    T_EQ(32767, s[1]);
    T_EQ(-32768, s[2]);
}
//@]
//@[ audio_mute

static void test_fade_to_silence_is_monotonic(void)
{
    audio_fader_t f;
    int16_t s[64];
    int i;

    for (i = 0; i < 64; i++) {
        s[i] = 8000;
    }
    audio_fader_init(&f, 16384, 512);
    audio_fader_set(&f, 0);
    audio_fader_process(&f, s, 64);
    for (i = 1; i < 64; i++) {
        T_ASSERT(s[i] <= s[i - 1]);
    }
    T_EQ(0, s[63]);
}
//@]
//@[ audio_mix

static void test_mix_saturates(void)
{
    int16_t a[2] = { 30000, -100 };
    int16_t b[2] = { 30000, 50 };

    audio_mix(a, b, 2);
    T_EQ(32767, a[0]);
    T_EQ(-50, a[1]);
}
//@]

int main(int argc, char **argv)
{
    t_init(argc, argv);
    T_RUN(test_half_gain);
//@[ audio_boost
    T_RUN(test_boost_saturates);
//@]
//@[ audio_mute
    T_RUN(test_fade_to_silence_is_monotonic);
//@]
//@[ audio_mix
    T_RUN(test_mix_saturates);
//@]
    return t_end();
}
//@]
