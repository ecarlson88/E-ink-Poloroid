/* Host tests for firmware/magnet/logic.c. Plain C, no ESP-IDF.
 * Build and run from the repo root:
 *   gcc -Wall -Wextra -Werror firmware/test/test_logic.c firmware/magnet/logic.c -o /tmp/t && /tmp/t
 */
#include <stdio.h>
#include <string.h>

#include "../magnet/logic.h"

static int failures = 0;

#define CHECK(expr)                                                     \
    do {                                                                \
        if (!(expr)) {                                                  \
            printf("FAIL %s:%d: %s\n", __FILE__, __LINE__, #expr);      \
            failures++;                                                 \
        }                                                               \
    } while (0)

/* Task 4: only a full 200 response may reach the panel. */
static void test_frame_ok(void)
{
    CHECK(frame_ok(200, 172800) == true);
    CHECK(frame_ok(200, 172799) == false);
    CHECK(frame_ok(200, 0) == false);
    CHECK(frame_ok(204, 0) == false);
    CHECK(frame_ok(401, 172800) == false);
    CHECK(frame_ok(500, 172800) == false);
}

/* Task 4: a day on success, FAIL_RETRY_SECONDS after a failure. */
static void test_next_sleep_seconds(void)
{
    CHECK(next_sleep_seconds(true, 0) == 86400);
    CHECK(next_sleep_seconds(false, 1) == FAIL_RETRY_SECONDS);
}

/* Ruling (Erik, bench): a paired magnet with no photo chosen yet gets 204. That is not a
 * failed wake: no setup mode, and it asks again after NO_PHOTO_RETRY_SECONDS, well before
 * a day, so photos added on the page show up soon. */
static void test_no_photo_yet(void)
{
    CHECK(no_photo_yet(204) == true);
    CHECK(no_photo_yet(200) == false);
    CHECK(no_photo_yet(401) == false);
    CHECK(no_photo_yet(-1) == false);
    CHECK(NO_PHOTO_RETRY_SECONDS > 0 && NO_PHOTO_RETRY_SECONDS < DAILY_SLEEP_SECONDS);
}

/* Task 5: setup mode from the third consecutive failure. */
static void test_should_enter_setup(void)
{
    CHECK(should_enter_setup(2) == false);
    CHECK(should_enter_setup(3) == true);
    CHECK(should_enter_setup(10) == true);
}

/* Task 6: low below 3500 mV. */
static void test_battery_low(void)
{
    CHECK(battery_low(3499) == true);
    CHECK(battery_low(3500) == false);
}

/* Task 6: the icon is 48x24 px, 16 px from the top and right edges of the portrait
 * picture (ribbon at the bottom). The frame is in the panel's line order (bench, Task 1
 * Step 4): 480 lines of 720 px, line n = portrait column x = n, each line from the ribbon
 * end, so byte n*360 + k holds portrait pixels (n, 719 - 2k) and (n, 718 - 2k). The icon
 * covers x 416..463 and y 16..39: lines 416..463, bytes k 340..351 of each line. */
#define LINE_BYTES (720 / 2)
#define ICON_LINE0 (480 - 16 - 48)
#define ICON_LINES 48
#define ICON_K0 340
#define ICON_KS 12

static bool in_icon(size_t i)
{
    size_t line = i / LINE_BYTES, k = i % LINE_BYTES;
    return line >= ICON_LINE0 && line < ICON_LINE0 + ICON_LINES &&
           k >= ICON_K0 && k < ICON_K0 + ICON_KS;
}

static uint8_t frame_a[FRAME_BYTES], frame_b[FRAME_BYTES];

static void test_overlay_low_battery(void)
{
    memset(frame_a, 0x11, sizeof frame_a);
    overlay_low_battery(frame_a);

    int outside_changed = 0, inside_changed = 0;
    for (size_t i = 0; i < FRAME_BYTES; i++) {
        if (frame_a[i] == 0x11) continue;
        if (in_icon(i)) inside_changed++; else outside_changed++;
    }
    CHECK(outside_changed == 0);
    CHECK(inside_changed > 0); /* the icon actually draws something */
    /* the red charge sliver (icon x 6..11, y 7..16) at portrait (422, 24) and (422, 25):
     * line 422, k = (719 - 25) / 2 = 347 */
    CHECK(frame_a[422 * LINE_BYTES + 347] == 0x33);

    memcpy(frame_b, frame_a, sizeof frame_b);
    overlay_low_battery(frame_b);
    CHECK(memcmp(frame_a, frame_b, FRAME_BYTES) == 0); /* idempotent */
}

/* Task 8: fill n samples with 50 mg noise, then place peaks. */
#define SHAKE_N 150
static int16_t samples[SHAKE_N];

static void noise(void)
{
    for (size_t i = 0; i < SHAKE_N; i++) samples[i] = (int16_t)(i % 2 ? 50 : 10);
}

static void test_shake_is_deliberate(void)
{
    noise();
    CHECK(shake_is_deliberate(samples, SHAKE_N, 1500, 4) == false);

    noise();
    samples[70] = 4000; /* a door slam: one big spike */
    CHECK(shake_is_deliberate(samples, SHAKE_N, 1500, 4) == false);

    noise();
    for (int k = 0; k < 4; k++) samples[20 + 20 * k] = 2000;
    CHECK(shake_is_deliberate(samples, SHAKE_N, 1500, 4) == true);

    noise();
    for (int k = 0; k < 4; k++) samples[20 + 3 * k] = 2000; /* too close: one peak */
    CHECK(shake_is_deliberate(samples, SHAKE_N, 1500, 4) == false);
}

/* Recorded on the built magnet (2026-12-24, 100 Hz, at rest it reads about 100): the shortest
 * of Erik's three natural shakes, from 0.4 s after the jolt that would wake it (it is
 * booting until then), and gentle handling (picked up, put down). */
static const int16_t erik_shake[] = {
    379, 335, 367, 548, 1164, 1894, 2363, 2354, 2174, 1410, 457, 234, 1014, 1676,
    1929, 1984, 1898, 1697, 1412, 1084, 605, 204, 554, 1179, 1533, 1553, 1343, 1082,
    632, 247, 293, 552, 660, 641, 551, 374, 207, 92, 15, 45, 74, 131,
    189, 251, 256, 350, 338, 296, 262, 211, 125, 113, 109, 140, 142, 124,
    89, 48, 80, 171,
};
static const int16_t erik_handling[] = {
    1000, 294, 0, 176, 199, 51, 61, 146, 119, 124, 6, 88, 221, 68,
    73, 94, 110, 112, 94, 99, 99, 104, 683, 131, 33, 195, 191, 39,
    64, 143, 113, 65, 172, 23, 166, 188, 70, 88, 105, 99, 101, 104,
    102, 99, 102, 105, 105, 98, 103, 99, 101, 101, 105, 101, 101, 103,
    100, 102, 104, 103, 102, 102, 103, 107, 105, 104, 105, 101, 105, 103,
    100, 103, 102, 102, 99, 104, 101, 104, 103, 101, 102, 101, 99, 106,
    103, 102, 102, 104, 102, 104, 101, 100, 104, 102, 105, 102, 101, 103,
    104, 105, 103, 100, 100, 102, 102, 103, 106, 103, 102, 105, 104, 104,
    102, 105, 100, 101, 102, 103, 100, 103, 101, 104, 102, 104, 100, 104,
    104, 103, 100, 102, 105, 100, 104, 102, 100, 595, 205, 48, 121, 136,
    97, 56, 113, 134, 85, 150, 105, 83, 128, 126,
};
static void test_recorded_shakes(void)
{
    CHECK(shake_is_deliberate(erik_shake, sizeof erik_shake / sizeof *erik_shake, SHAKE_THRESHOLD_MG, SHAKE_MIN_PEAKS));
    CHECK(!shake_is_deliberate(erik_handling, sizeof erik_handling / sizeof *erik_handling, SHAKE_THRESHOLD_MG, SHAKE_MIN_PEAKS));
}

static void test_shake_allowed(void)
{
    CHECK(shake_allowed(7, 600, 8, 300) == true);
    CHECK(shake_allowed(8, 600, 8, 300) == false);
    CHECK(shake_allowed(2, 100, 8, 300) == false);
}

/* Task 8: a shake must not move the daily wake. */
static void test_remaining_sleep_seconds(void)
{
    CHECK(remaining_sleep_seconds(100000000, 40000000) == 60);
    CHECK(remaining_sleep_seconds(100000000, 100000001) == 0);
    CHECK(remaining_sleep_seconds(100000000, 100000000) == 0);
}

/* Task 5 (Erik): setup mode is a double press of the XIAO reset button through the rear
 * pinhole. A reset press starts the chip like power-on; deep-sleep wakes never check. */
static void test_boot_action(void)
{
    /* First power-on (or first press): arm the double-press window, then run normally. */
    CHECK(boot_action(WAKE_POWER_ON, false) == BOOT_ARM_DOUBLE_PRESS);
    /* A second press while the window's flag is still set: setup mode. */
    CHECK(boot_action(WAKE_POWER_ON, true) == BOOT_SETUP);
    /* The daily timer (and a shake) never look at the flag. */
    CHECK(boot_action(WAKE_DEEP_SLEEP, false) == BOOT_NORMAL);
    CHECK(boot_action(WAKE_DEEP_SLEEP, true) == BOOT_NORMAL);
    /* Brownout, watchdog, panic: run normally, no setup. */
    CHECK(boot_action(WAKE_OTHER, true) == BOOT_NORMAL);
    CHECK(boot_action(WAKE_OTHER, false) == BOOT_NORMAL);
}

/* Task 5 (Erik): the edge button on D5. A short press shows the next photo; holding it
 * SETUP_HOLD_MS (5 s) and letting go opens setup mode. A bump from a door slam reads as a
 * short press. A button still down after BUTTON_STUCK_MS is stuck: no setup, no photo. */
static void test_button_action(void)
{
    CHECK(button_action(0, true) == BUTTON_NEXT_PHOTO);               /* bump or tap */
    CHECK(button_action(4999, true) == BUTTON_NEXT_PHOTO);
    CHECK(button_action(SETUP_HOLD_MS, true) == BUTTON_SETUP);        /* 5000 */
    CHECK(button_action(BUTTON_STUCK_MS - 1, true) == BUTTON_SETUP);
    CHECK(button_action(BUTTON_STUCK_MS, false) == BUTTON_STUCK);     /* never let go */
}

/* Which pins may wake the magnet. Unwired pins never (they would float); a button that
 * is down now is left out, so a stuck button cannot wake it in a loop. */
static void test_wake_pins(void)
{
    CHECK(wake_pins(false, false, false) == 0);                       /* compact or v1, no MPU */
    CHECK(wake_pins(false, true, false) == 0);                        /* unwired D5 reads low: ignore */
    CHECK(wake_pins(true, false, false) == WAKE_PIN_D5);
    CHECK(wake_pins(true, true, false) == 0);                         /* stuck button */
    CHECK(wake_pins(false, false, true) == WAKE_PIN_D9);
    CHECK(wake_pins(true, false, true) == (WAKE_PIN_D5 | WAKE_PIN_D9));
    CHECK(wake_pins(true, true, true) == WAKE_PIN_D9);
}

/* Task 8: one accelerometer reading to |magnitude - 1000 mg|, the input of
 * shake_is_deliberate. lsb_per_g 4096 is the MPU6050 at +-8 g. */
static void test_accel_dev_mg(void)
{
    CHECK(accel_dev_mg(0, 0, 4096, 4096) == 0);                        /* at rest, face up */
    CHECK(accel_dev_mg(0, -4096, 0, 4096) == 0);                       /* at rest, upright */
    CHECK(accel_dev_mg(0, 0, 0, 4096) == 1000);                        /* free fall */
    CHECK(accel_dev_mg(3 * 4096, 0, 0, 4096) == 2000);                 /* 3 g */
    int16_t tilted = accel_dev_mg(2896, 2896, 0, 4096);                /* 1 g at 45 degrees */
    CHECK(tilted >= 0 && tilted <= 2);
    CHECK(accel_dev_mg(-32768, -32768, -32768, 4096) == 12856);        /* full scale, all axes */
    CHECK(accel_dev_mg(32767, 32767, 32767, 1) == 32767);              /* clamped to int16 */
    CHECK(accel_dev_mg(0, 0, 4096, 0) == 0);                           /* bad scale: no shake */
}

/* The stored next photo: only a complete, undamaged one is ever drawn. */
static void test_photo_store(void)
{
    static uint8_t frame[FRAME_BYTES];
    store_header_t h, blank;
    memset(frame, 0x15, sizeof frame);
    CHECK(crc32_of((const uint8_t *)"123456789", 9) == 0xCBF43926u);
    CHECK(store_header_make(&h, "12-0123456789abcdef", frame));
    CHECK(store_header_ok(&h) && store_frame_ok(&h, frame));
    CHECK(strcmp(h.tag, "12-0123456789abcdef") == 0);
    frame[FRAME_BYTES - 1] ^= 1;
    CHECK(!store_frame_ok(&h, frame));
    h.tag[0] = '9';
    CHECK(!store_header_ok(&h));
    memset(&blank, 0xFF, sizeof blank);                    /* erased flash */
    CHECK(!store_header_ok(&blank));
    memset(&blank, 0, sizeof blank);
    CHECK(!store_header_ok(&blank));
    CHECK(!store_header_make(&h, "", frame));              /* a server without tags */
    CHECK(!store_header_make(&h, "1-0123456789012345678901234567890123456789", frame));
    CHECK(photo_id_of_tag("12-0123456789abcdef") == 12);
    CHECK(photo_id_of_tag("") == -1 && photo_id_of_tag("12") == -1 && photo_id_of_tag("x-1") == -1);
    CHECK(photo_id_of_tag("99999999999-1") == -1);
}

int main(void)
{
    test_photo_store();
    test_frame_ok();
    test_next_sleep_seconds();
    test_no_photo_yet();
    test_should_enter_setup();
    test_battery_low();
    test_overlay_low_battery();
    test_shake_is_deliberate();
    test_recorded_shakes();
    test_shake_allowed();
    test_remaining_sleep_seconds();
    test_boot_action();
    test_button_action();
    test_wake_pins();
    test_accel_dev_mg();
    if (failures) {
        printf("%d check(s) failed\n", failures);
        return 1;
    }
    printf("all logic tests passed\n");
    return 0;
}
