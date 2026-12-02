//@[ mock_plant
#ifndef RTD_MOCK_PLANT_H
#define RTD_MOCK_PLANT_H

/* Simple model of a permanent magnet motor behind the PWM, ADC and encoder. */
void mock_plant_reset(double rotor_angle_rad);
/* Advance one PWM period: apply voltages, move the rotor, sample currents. */
void mock_plant_step(void);
double mock_plant_speed(void);     /* electrical rad/s */
double mock_plant_angle(void);     /* electrical rad */
void mock_plant_set_load(double torque);

#endif
//@]
