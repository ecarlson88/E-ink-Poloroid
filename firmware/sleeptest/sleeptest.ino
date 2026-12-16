/* Sleep-current test for the ESP32-S3 Super Mini (bench, Task 1 Step 6; RESULTS.md "Super Mini:
 * deep-sleep current"). Needs no serial input, so it runs on the battery alone with a meter in the
 * battery lead: it boots, waits SLEEP_AFTER_S seconds (time to take a jumper off the meter), then
 * goes into deep sleep with no wake source and stays there until reset or power-off.
 * Board settings as firmware/bench/README.md (ESP32S3 Dev Module, USB CDC On Boot enabled). */
#include <Arduino.h>
#include <esp_sleep.h>

static const int SLEEP_AFTER_S = 15;

void setup() {
    Serial.begin(115200);
    for (int s = SLEEP_AFTER_S; s > 0; s--) {
        Serial.printf("deep sleep in %d s\n", s);
        delay(1000);
    }
    Serial.println("deep sleep now (reset or power-cycle to run again)");
    Serial.flush();
    esp_deep_sleep_start();   /* no wake source armed */
}

void loop() {}
