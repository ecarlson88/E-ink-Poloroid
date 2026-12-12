#include <Arduino.h>

#include "logic.h"
#include "mpu6050.h"
#include "settings.h"
#include "shake.h"

bool shake_detect(void)
{
    static int16_t dev[SHAKE_SAMPLES];
    if (!mpu6050_start_sampling()) return false;
    size_t n = 0;
    int16_t peak = 0;
    int over = 0;
    uint32_t start = millis();
    for (size_t i = 0; i < SHAKE_SAMPLES; i++) {
        while (millis() - start < i * 10u) delay(1);      /* 100 Hz */
        if (!mpu6050_read_dev_mg(&dev[n])) break;
        if (dev[n] > peak) peak = dev[n];
        if (dev[n] >= SHAKE_THRESHOLD_MG) over++;
        n++;
    }
    bool yes = shake_is_deliberate(dev, n, SHAKE_THRESHOLD_MG, SHAKE_MIN_PEAKS);
    Serial.printf("[shake] %u samples, peak %d mg, %d over %d mg: %s\n", (unsigned)n, peak, over,
                  SHAKE_THRESHOLD_MG, yes ? "deliberate" : "ignored");
    return yes;
}
