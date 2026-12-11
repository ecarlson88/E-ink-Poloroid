#include <Arduino.h>
#include <Wire.h>

#include "logic.h"
#include "mpu6050.h"
#include "settings.h"

/* Registers (MPU-6000/6050 register map rev 4.2). */
enum {
    REG_SMPLRT_DIV = 0x19,
    REG_CONFIG = 0x1A,
    REG_ACCEL_CONFIG = 0x1C,
    REG_MOT_THR = 0x1F,
    REG_MOT_DUR = 0x20,
    REG_INT_PIN_CFG = 0x37,
    REG_INT_ENABLE = 0x38,
    REG_INT_STATUS = 0x3A,
    REG_ACCEL_XOUT_H = 0x3B,
    REG_SIGNAL_PATH_RESET = 0x68,
    REG_MOT_DETECT_CTRL = 0x69,
    REG_PWR_MGMT_1 = 0x6B,
    REG_PWR_MGMT_2 = 0x6C,
    REG_WHO_AM_I = 0x75,
};

static const uint8_t ACCEL_8G = 0x10;          /* ACCEL_CONFIG AFS_SEL = 2: +-8 g */
static const int32_t LSB_PER_G = 4096;         /* at +-8 g */
static const uint8_t HPF_5HZ = 0x01, HPF_HOLD = 0x07;   /* ACCEL_CONFIG ACCEL_HPF (motion path only) */

static void begin_bus(void)
{
    static bool begun = false;
    if (begun) return;
    Wire.begin(PIN_MPU_SDA, PIN_MPU_SCL, 400000);
    begun = true;
}

static bool write_reg(uint8_t reg, uint8_t val)
{
    Wire.beginTransmission(MPU_I2C_ADDR);
    Wire.write(reg);
    Wire.write(val);
    return Wire.endTransmission() == 0;
}

static bool read_regs(uint8_t reg, uint8_t *buf, size_t n)
{
    Wire.beginTransmission(MPU_I2C_ADDR);
    Wire.write(reg);
    if (Wire.endTransmission(false) != 0) return false;
    if (Wire.requestFrom((uint16_t)MPU_I2C_ADDR, (size_t)n) != n) return false;
    for (size_t i = 0; i < n; i++) buf[i] = (uint8_t)Wire.read();
    return true;
}

uint8_t mpu6050_who_am_i(void)
{
    begin_bus();
    uint8_t v = 0;
    return read_regs(REG_WHO_AM_I, &v, 1) ? v : 0;
}

void mpu6050_clear_interrupt(void)
{
    begin_bus();
    uint8_t status;
    read_regs(REG_INT_STATUS, &status, 1);
}

bool mpu6050_init_motion_wake(void)
{
    uint8_t who = mpu6050_who_am_i();
    if (who == 0) {
        Serial.println("[mpu] no answer on I2C");
        return false;
    }
    Serial.printf("[mpu] WHO_AM_I 0x%02x\n", who);   /* log only: clones differ (plan Step 3) */

    bool ok = write_reg(REG_PWR_MGMT_1, 0x80);          /* device reset */
    delay(100);
    ok = ok && write_reg(REG_SIGNAL_PATH_RESET, 0x07);  /* gyro, accel, temp paths */
    delay(100);
    ok = ok && write_reg(REG_PWR_MGMT_1, 0x00);         /* awake, internal 8 MHz clock */
    ok = ok && write_reg(REG_ACCEL_CONFIG, ACCEL_8G | HPF_5HZ);
    ok = ok && write_reg(REG_MOT_THR, MPU_MOTION_THR);
    ok = ok && write_reg(REG_MOT_DUR, 1);
    ok = ok && write_reg(REG_MOT_DETECT_CTRL, 0x15);    /* accel on-delay +1 ms, decrement counters by 1 */
    /* INT: active low (D9 is armed any-low), push-pull (no pull-up needed in deep sleep),
     * latched until read, cleared by any register read. */
    ok = ok && write_reg(REG_INT_PIN_CFG, 0xB0);
    ok = ok && write_reg(REG_INT_ENABLE, 0x40);         /* MOT_EN */
    delay(10);                                          /* let the high-pass filter settle */
    ok = ok && write_reg(REG_ACCEL_CONFIG, ACCEL_8G | HPF_HOLD);   /* motion = change from now */
    mpu6050_clear_interrupt();
    /* Cycle mode: gyros in standby, wake rate LP_WAKE_CTRL; then CYCLE=1, TEMP_DIS=1. */
    ok = ok && write_reg(REG_PWR_MGMT_2, (uint8_t)((MPU_LP_WAKE_CTRL & 3) << 6) | 0x07);
    ok = ok && write_reg(REG_PWR_MGMT_1, 0x28);
    if (!ok) Serial.println("[mpu] motion wake setup failed");
    return ok;
}

bool mpu6050_start_sampling(void)
{
    begin_bus();
    bool ok = write_reg(REG_PWR_MGMT_1, 0x00);          /* out of cycle mode */
    ok = ok && write_reg(REG_PWR_MGMT_2, 0x07);         /* accel on, gyros in standby */
    ok = ok && write_reg(REG_INT_ENABLE, 0x00);
    ok = ok && write_reg(REG_CONFIG, 0x03);             /* DLPF 44 Hz: under the 100 Hz sampling */
    ok = ok && write_reg(REG_SMPLRT_DIV, 9);            /* 1 kHz / 10 = 100 Hz register updates */
    ok = ok && write_reg(REG_ACCEL_CONFIG, ACCEL_8G);
    mpu6050_clear_interrupt();
    delay(20);                                          /* first readings after the mode change */
    if (!ok) Serial.println("[mpu] could not start sampling");
    return ok;
}

bool mpu6050_read_dev_mg(int16_t *out)
{
    uint8_t b[6];
    if (!read_regs(REG_ACCEL_XOUT_H, b, sizeof b)) return false;
    int16_t x = (int16_t)((b[0] << 8) | b[1]);
    int16_t y = (int16_t)((b[2] << 8) | b[3]);
    int16_t z = (int16_t)((b[4] << 8) | b[5]);
    *out = accel_dev_mg(x, y, z, LSB_PER_G);
    return true;
}

void mpu6050_sleep(void)
{
    begin_bus();
    write_reg(REG_INT_ENABLE, 0x00);
    mpu6050_clear_interrupt();
    write_reg(REG_PWR_MGMT_1, 0x40);                    /* SLEEP */
}
