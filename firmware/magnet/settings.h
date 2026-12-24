/* Tunable, non-secret settings for the magnet firmware. Committed to git.
 * Secrets (Wi-Fi password, device token, server URL) go in secrets.h, which
 * is git-ignored; copy secrets.example.h to start.
 *
 * Every value is wrapped in #ifndef so the PC tests can override it with -D. */
#pragma once

/* Seconds to sleep after a failed wake (Task 4). Set to 30 for bench tests. */
#ifndef FAIL_RETRY_SECONDS
#define FAIL_RETRY_SECONDS 3600u
#endif

/* 1: a byte's high nibble is the first of its two pixels along the panel's line (the one
 * nearer the ribbon). Must match HIGH_NIBBLE_IS_LEFT in server/imaging.py. Confirmed in
 * Task 1 Step 4, which also showed the lines run along the panel's long side. */
#ifndef HIGH_NIBBLE_IS_LEFT
#define HIGH_NIBBLE_IS_LEFT 1
#endif

/* Battery below this is low (Task 6). Matches LOW_BATTERY_MV in server/app.py. */
#ifndef LOW_BATTERY_MV
#define LOW_BATTERY_MV 3500
#endif

/* Consecutive failed wakes before setup mode (Task 5). */
#ifndef SETUP_AFTER_FAILURES
#define SETUP_AFTER_FAILURES 3
#endif

/* Task 5 (Erik): a second press of the reset button within this time opens setup mode. */
#ifndef DOUBLE_PRESS_WINDOW_MS
#define DOUBLE_PRESS_WINDOW_MS 5000u
#endif

/* Task 5 (Erik): hold the edge button (D5, acrylic case) this long for setup mode;
 * a shorter press shows the next photo. */
#ifndef SETUP_HOLD_MS
#define SETUP_HOLD_MS 5000u
#endif

/* Task 5: the edge button still down after this long is stuck (jammed against the door
 * seal): no setup, no photo, and D5 is left out of the wake pins until it lets go. */
#ifndef BUTTON_STUCK_MS
#define BUTTON_STUCK_MS 15000u
#endif

/* Which wake pins are wired on this build. Unwired pins would float in deep sleep and
 * wake the magnet, so they are never armed. HAS_EDGE_BUTTON is 0 for both case types now
 * (Erik dropped the acrylic case's edge button; setup is the reset double press); the code
 * stays for a later case. HAS_MPU is 1 for builds with the MPU6050 fitted (Task 8, D9). */
#ifndef HAS_EDGE_BUTTON
#define HAS_EDGE_BUTTON 0
#endif
#ifndef HAS_MPU
#define HAS_MPU 1   /* Erik: shake on; his board is an MPU-6500-family part (WHO_AM_I 0x74) */
#endif

/* ---- Hardware code (epd.cpp, net.cpp, battery.cpp, setup_portal.cpp, magnet.ino) ----
 * Unused by the PC tests. Values marked "unconfirmed" are checked in Task 1. */

/* Pin map, as GPIO numbers. Two maps (Ruling, ledger 2026-12-16):
 *   XIAO ESP32-S3 (board XIAO_ESP32S3, "OPI PSRAM"): the plan's map, the D names in the comments,
 *     checked against its pins_arduino.h in Arduino-ESP32 4.0.0.
 *   ESP32-S3 Super Mini (board "ESP32S3 Dev Module", PSRAM "QSPI PSRAM", flash 4MB, partition
 *     "Minimal SPIFFS" since the sketch outgrows the default 1.2 MB app slot, USB CDC On Boot
 *     enabled; its edge silkscreen prints the GPIO number): laid out so no wires cross at the board
 *     (Erik). In the case, seen from the front with USB-C down, the column facing the adapter reads
 *     TX, RX, 1 ... 7 upward and the one against the side wall 5V, GND, 3V3, 13 ... 8. The adapter's
 *     wires leave its pads inboard, side by side over its label strip, and run up, right along the
 *     adapter's top and down the board's inner column, so BUSY (nearest the pads) lands at the top.
 *     The MPU's wires reach the wall column's top end over the board's parts side. TX and RX stay
 *     free (a serial port for debugging; nothing on the pin the ROM boot log toggles).
 * The panel's SPI bus is started with no MISO pin. */
#if defined(ARDUINO_XIAO_ESP32S3)
#define PIN_EPD_MOSI 9    /* XIAO D10 */
#define PIN_EPD_SCK  7    /* XIAO D8 (also its default SPI MISO) */
#define PIN_EPD_CS   2    /* XIAO D1 */
#define PIN_EPD_DC   3    /* XIAO D2 (a strapping pin, JTAG select; output only after boot) */
#define PIN_EPD_RST  4    /* XIAO D3 */
#define PIN_EPD_BUSY 5    /* XIAO D4 */
#define PIN_BATTERY  1    /* XIAO D0; ADC1 (ADC2 is unusable with Wi-Fi on) */
#define PIN_BUTTON   6    /* XIAO D5 (unwired: HAS_EDGE_BUTTON 0) */
#define PIN_MPU_INT  8    /* XIAO D9; an RTC pin, so it can wake from deep sleep */
#define PIN_MPU_SDA  43   /* XIAO D6: UART0 TX, the ROM boot log toggles it (Task 8 Step 3) */
#define PIN_MPU_SCL  44   /* XIAO D7: UART0 RX */
#else   /* ESP32-S3 Super Mini */
#define PIN_EPD_BUSY 7    /* inner column, top */
#define PIN_EPD_RST  6
#define PIN_EPD_DC   5
#define PIN_EPD_CS   4
#define PIN_EPD_SCK  3    /* a strapping pin (JTAG select, only with an eFuse set); an output only after boot */
#define PIN_EPD_MOSI 2    /* the adapter's SDI */
#define PIN_BATTERY  1    /* inner column, below the adapter's six; ADC1 (ADC2 is unusable with Wi-Fi on) */
#define PIN_MPU_SCL  8    /* wall column, top; order follows the MPU's row (SCL, SDA, ..., INT):  */
#define PIN_MPU_SDA  9    /*   if the MPU lies the other way round, swap the numbers of SCL and INT */
#define PIN_MPU_INT  10   /* an RTC pin, so it can wake from deep sleep */
#define PIN_BUTTON   13   /* unwired (HAS_EDGE_BUTTON 0) */
#define PIN_RED_LED  48   /* the board's red LED (it blinked with this pin, 2026-12-24); also the RGB LED's data */
#define RED_LED_OFF  LOW
#endif

/* Panel SPI clock. Good Display's sample uses 2 MHz; Task 1 Step 5 tries 10 MHz. */
#ifndef EPD_SPI_HZ
#define EPD_SPI_HZ 2000000
#endif

/* BUSY is low while the panel works (datasheet pin table, and the sample's default);
 * the datasheet's Note 6-4 says the opposite. Unconfirmed until Task 1. */
#ifndef EPD_BUSY_ACTIVE_LOW
#define EPD_BUSY_ACTIVE_LOW 1
#endif

/* Wi-Fi join (Task 4): timeout per try and number of tries. */
#ifndef WIFI_TIMEOUT_MS
#define WIFI_TIMEOUT_MS 20000u
#endif
/* Radio power (wifi_power_t). At the default full power the built Super Mini never joined
 * (0 of 8 fresh boots); at 8.5 dBm it always did (8 of 8, 2026-12-24, battery about 3.4 V). The retry uses more
 * power, for a home where the router hears the magnet poorly. */
#ifndef WIFI_TX_POWER
#define WIFI_TX_POWER WIFI_POWER_8_5dBm
#endif
#ifndef WIFI_TX_POWER_RETRY
#define WIFI_TX_POWER_RETRY WIFI_POWER_15dBm
#endif
#ifndef WIFI_TRIES
#define WIFI_TRIES 2
#endif

/* Setup mode (Task 5): how long the portal stays open, and the sleep after it gives up. */
#ifndef PORTAL_TIMEOUT_S
#define PORTAL_TIMEOUT_S 600u
#endif
#ifndef SETUP_SLEEP_SECONDS
#define SETUP_SLEEP_SECONDS 86400u
#endif

/* Paired but no photo chosen yet (the server's 204): ask again after this long. */
#ifndef NO_PHOTO_RETRY_SECONDS
#define NO_PHOTO_RETRY_SECONDS 3600u
#endif

/* Extra photos (edge button now, shake in Task 8): at most this many a day, this far apart. */
#ifndef EXTRA_PHOTO_CAP
#define EXTRA_PHOTO_CAP 8
#endif
#ifndef EXTRA_PHOTO_GAP_S
#define EXTRA_PHOTO_GAP_S 300u
#endif

/* Battery sense (Task 6): 2 x 1 MOhm divider, so the pin sees half the battery. */
#ifndef BATTERY_DIVIDER
#define BATTERY_DIVIDER 2
#endif

/* Battery reading correction, in thousandths. The built Super Mini magnet read 4050 mV with
 * 4170 mV on a multimeter at the BAT contacts (2026-12-24). Compared near full charge only. */
#ifndef BATTERY_CAL_PERMILLE
#if defined(ARDUINO_XIAO_ESP32S3)
#define BATTERY_CAL_PERMILLE 1000   /* not compared with a meter */
#else
#define BATTERY_CAL_PERMILLE 1030
#endif
#endif

/* ---- Shake wake (Task 8). All to be tuned in Task 8 Steps 5 and 7. ---- */

/* MPU6050 I2C address: 0x68 with AD0 low (GY-521 default), 0x69 with AD0 high. */
#ifndef MPU_I2C_ADDR
#define MPU_I2C_ADDR 0x68
#endif

/* Motion that wakes the ESP32: MOT_THR register counts (2 mg each by the register map,
 * unconfirmed), against the resting reading. 200 = about 0.4 g: above opening the door
 * gently, below a shake. Too low wakes the ESP32 (about 1.5 s awake) on every door opening. */
#ifndef MPU_MOTION_THR
#define MPU_MOTION_THR 200
#endif

/* How often the MPU6050 checks for motion while the magnet sleeps (LP_WAKE_CTRL):
 * 0 = 1.25 Hz, 1 = 5 Hz, 2 = 20 Hz, 3 = 40 Hz. The datasheet gives about 10, 20, 70 and
 * 140 uA (chip only, not the breakout's regulator and LED). A shake lasts about a second,
 * so 5 Hz sees it. */
/* MPU-6500 family (WHO_AM_I 0x70..0x75; Erik's board is 0x74): accelerometer rate in cycle
 * mode, LP_ACCEL_ODR code 7 = 31.25 Hz (lower codes save power, react more slowly). */
#ifndef MPU6500_LP_ACCEL_ODR
#define MPU6500_LP_ACCEL_ODR 7
#endif

#ifndef MPU_LP_WAKE_CTRL
#define MPU_LP_WAKE_CTRL 1
#endif

/* After a motion wake: SHAKE_SAMPLES readings at 100 Hz, deliberate when at least
 * SHAKE_MIN_PEAKS rise past SHAKE_THRESHOLD_MG. Set from Erik's shakes on the built magnet
 * (2026-12-24): peaks of 2200 to 3000 mg, but the first 0.4 s or so is lost to waking up, so a
 * 1 s shake leaves 3 peaks; gentle handling had none over 800 there. Plan defaults: 1500, 4. */
#ifndef SHAKE_SAMPLES
#define SHAKE_SAMPLES 150
#endif
#ifndef SHAKE_THRESHOLD_MG
#define SHAKE_THRESHOLD_MG 800
#endif
#ifndef SHAKE_MIN_PEAKS
#define SHAKE_MIN_PEAKS 2
#endif
