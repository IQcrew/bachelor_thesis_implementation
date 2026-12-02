//@[ mock_plant
#include "mock_plant.h"

#include <math.h>

#include "mock_hw.h"
#include "rtd/motor.h"

#define TWO_PI   6.283185307179586
#define DT       50e-6     /* 20 kHz */
#define VBUS     24.0
#define R_PHASE  0.5
#define L_PHASE  1e-3
#define FLUX     0.01
#define I_SCALE  10.0      /* current that reads as full scale */
#define INERTIA  2e-4
#define FRICTION 2e-4

static double s_id;
static double s_iq;
static double s_speed;
static double s_angle;
static double s_load;

static void sample_outputs(void)
{
    double c = cos(s_angle);
    double s = sin(s_angle);
    double alpha = s_id * c - s_iq * s;
    double beta = s_id * s + s_iq * c;
    double ia = alpha;
    double ib = -0.5 * alpha + 0.8660254037844386 * beta;
    double wrapped = fmod(s_angle, TWO_PI);

    if (wrapped < 0) {
        wrapped += TWO_PI;
    }
    ENC0->POS = (uint32_t)(wrapped / TWO_PI * 65536.0) & 0xFFFFu;
    mock_adc_set_input(MOTOR_ADC_IA,
                       (uint16_t)(MOTOR_ADC_ZERO + lround(ia / I_SCALE * 2047.0)));
    mock_adc_set_input(MOTOR_ADC_IB,
                       (uint16_t)(MOTOR_ADC_ZERO + lround(ib / I_SCALE * 2047.0)));
}

void mock_plant_reset(double rotor_angle_rad)
{
    s_id = 0;
    s_iq = 0;
    s_speed = 0;
    s_angle = rotor_angle_rad;
    s_load = 0;
    sample_outputs();
}

void mock_plant_set_load(double torque)
{
    s_load = torque;
}

double mock_plant_speed(void)
{
    return s_speed;
}

double mock_plant_angle(void)
{
    return s_angle;
}

void mock_plant_step(void)
{
    double d[3] = { 0, 0, 0 };
    double v_alpha;
    double v_beta;
    double vd;
    double vq;
    double torque;
    int i;

    mock_pwm_period();
    if (PWM0->OUTEN != 0u && PWM0->MOD != 0u) {
        for (i = 0; i < 3; i++) {
            d[i] = (double)PWM0->VALA[i] / (double)PWM0->MOD;
        }
        v_alpha = VBUS * (2.0 * d[0] - d[1] - d[2]) / 3.0;
        v_beta = VBUS * (d[1] - d[2]) / 1.7320508075688772;
        vd = v_alpha * cos(s_angle) + v_beta * sin(s_angle);
        vq = -v_alpha * sin(s_angle) + v_beta * cos(s_angle);
        s_id += DT * (vd - R_PHASE * s_id + s_speed * L_PHASE * s_iq) / L_PHASE;
        s_iq += DT * (vq - R_PHASE * s_iq - s_speed * (L_PHASE * s_id + FLUX)) / L_PHASE;
    } else {
        s_id = 0;
        s_iq = 0;
    }
    torque = 1.5 * 4.0 * FLUX * s_iq;
    s_speed += DT * (torque - FRICTION * s_speed - s_load) / INERTIA;
    s_angle += DT * s_speed;
    sample_outputs();
}
//@]
