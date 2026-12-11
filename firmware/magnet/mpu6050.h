/* MPU6050 accelerometer for the shake wake (Task 8). I2C on D6 (SDA) / D7 (SCL), motion
 * interrupt on D9. Untested on hardware: register values follow InvenSense's register map
 * (MPU-6000/6050 rev 4.2) and are checked in Task 8 Steps 3, 5 and 7. */
#pragma once

#include <stdint.h>

/* WHO_AM_I (0x68 on genuine parts; clones differ). 0 if nothing answers on I2C. */
uint8_t mpu6050_who_am_i(void);

/* Low-power motion wake: accelerometer only, cycling at MPU_LP_WAKE_CTRL, gyros and
 * temperature off. Motion beyond MPU_MOTION_THR against the reading taken now latches INT
 * low (push-pull, active low) until mpu6050_clear_interrupt. False if the chip does not
 * answer, in which case D9 must not be armed (it would float). */
bool mpu6050_init_motion_wake(void);

/* Read INT_STATUS, which releases a latched interrupt (INT goes high). */
void mpu6050_clear_interrupt(void);

/* Leave cycle mode for continuous readings: +-8 g, 44 Hz low-pass, motion interrupt off. */
bool mpu6050_start_sampling(void);

/* One reading as |magnitude - 1000 mg| (accel_dev_mg in logic.c). False on an I2C error. */
bool mpu6050_read_dev_mg(int16_t *out);

/* Full sleep (a few uA): used when no shake is allowed for the rest of the day. */
void mpu6050_sleep(void);
