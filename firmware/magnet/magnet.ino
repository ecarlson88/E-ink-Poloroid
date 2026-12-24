/* The fridge magnet (Tasks 4 to 6, and the edge button of Task 5).
 *
 * Board: XIAO_ESP32S3 in Arduino-ESP32 4.0.0 or later, PSRAM "OPI PSRAM"; or for the ESP32-S3
 * Super Mini, "ESP32S3 Dev Module", PSRAM "QSPI PSRAM", flash 4MB, partition "Minimal SPIFFS"
 * (the sketch outgrows the default 1.2 MB app slot), USB CDC On Boot enabled. Copy
 * secrets.example.h to secrets.h first. Every decision is made by logic.c (tested on the PC:
 * firmware/test/test_logic.c); this file only reads the hardware and acts on the answers.
 *
 * Each wake: find out why we woke, do one thing, deep-sleep until the next daily deadline.
 *   timer                    -> the daily photo (failures retry; the third opens setup)
 *   reset button, once       -> the photo stored in flash, at once; the next is stored after
 *     (or first power-up)       (nothing stored: the daily photo, after 5 s for a second press)
 *   reset button, twice      -> setup mode
 *   edge button (D5)         -> a tap: one extra photo (capped); held 5 s: setup mode
 *   shake (MPU6050 on D9)    -> one extra photo if the shake was deliberate (same cap),
 *                               also from flash when one is stored
 * HAS_EDGE_BUTTON and HAS_MPU in settings.h say which of the last two are fitted. */
#include <Arduino.h>
#include <Preferences.h>
#include <WiFi.h>
#include <driver/gpio.h>
#include <driver/rtc_io.h>
#include <esp_heap_caps.h>
#include <esp_rtc_time.h>
#include <esp_sleep.h>
#include <esp_timer.h>

#include "battery.h"
#include "epd.h"
#include "logic.h"
#include "net.h"
#include "photo_store.h"
#include "mpu6050.h"
#include "settings.h"
#include "setup_portal.h"
#include "setup_screen.h"
#include "shake.h"

/* RTC memory survives deep sleep (not a reset button press, which starts them at 0). */
RTC_DATA_ATTR static uint64_t next_daily_deadline_us = 0;
RTC_DATA_ATTR static int shakes_today = 0;          /* extra photos today (button and shake) */
RTC_DATA_ATTR static uint64_t last_shake_us = 0;

static const uint64_t US = 1000000ULL;
static Preferences prefs;                            /* NVS namespace "magnet" */

/* FETCH_NO_PHOTO: paired, but no photo is chosen for this magnet yet (the server's 204). */
enum fetch_result { FETCH_OK, FETCH_FAILED, FETCH_NO_KEY, FETCH_NO_PHOTO };

static uint64_t now_us(void) { return esp_rtc_get_time_us(); }

/* Buffer 0: the frame to draw. Buffer 1: the photo stored in flash, or the one to store. */
static uint8_t *frame_buffer(int i = 0)
{
    static uint8_t *bufs[2];
    if (bufs[i]) return bufs[i];
    bufs[i] = (uint8_t *)heap_caps_malloc(FRAME_BYTES, MALLOC_CAP_SPIRAM | MALLOC_CAP_8BIT);
    if (bufs[i]) {
        Serial.printf("[magnet] frame buffer %d in PSRAM\n", i);
    } else if (i == 0) {                     /* without PSRAM there is room for one: no stored photo */
        bufs[i] = (uint8_t *)heap_caps_malloc(FRAME_BYTES, MALLOC_CAP_8BIT);
        Serial.printf("[magnet] frame buffer in internal RAM: %s\n", bufs[i] ? "ok" : "FAILED");
    }
    return bufs[i];
}

static bool join_wifi(void)
{
    String ssid, pass;
    net_wifi_creds(ssid, pass);
    for (int i = 0; i < WIFI_TRIES; i++)
        if (wifi_join(ssid.c_str(), pass.c_str(), WIFI_TIMEOUT_MS, i > 0)) return true;
    Serial.printf("[magnet] could not join %s\n", ssid.c_str());
    return false;
}

static void wifi_off(void)
{
    WiFi.disconnect(true);
    WiFi.mode(WIFI_OFF);
}

/* A stored photo drawn but not yet told to the server: kept in NVS until it answers. */
static void set_unreported(int32_t id)
{
    prefs.putUInt("shown_seq", esp_random());
    prefs.putInt("shown_id", id);
}

/* net_fetch_frame with any unreported photo; forgets that one once the server has answered. */
static bool ask_server(uint8_t *buf, size_t *len, int bat_mv, int *status, photo_request *req)
{
    req->shown = prefs.getInt("shown_id", -1);
    req->seq = prefs.getUInt("shown_seq", 0);
    bool ok = net_fetch_frame(buf, FRAME_BYTES, len, bat_mv, status, req);
    if (req->shown >= 0 && (*status == 200 || *status == 204)) prefs.putInt("shown_id", -1);
    return ok;
}

static bool draw_photo(uint8_t *frame, int bat_mv)
{
    if (battery_low(bat_mv)) overlay_low_battery(frame);
    return epd_show_frame(frame, FRAME_BYTES);
}

/* Join Wi-Fi, fetch the photo to show and the one after it, store that one, draw. The panel
 * is touched only for a full frame. */
static fetch_result fetch_and_draw(int bat_mv)
{
    if (net_token().length() == 0) {
        Serial.println("[magnet] not paired: no key in NVS or secrets.h");
        return FETCH_NO_KEY;
    }
    if (!join_wifi()) return FETCH_FAILED;
    uint8_t *buf = frame_buffer(0), *held = frame_buffer(1);
    if (!buf) return FETCH_FAILED;
    photo_request now;
    if (held) now.have = store_load(held);
    size_t len = 0;
    int status = 0;
    bool ok = ask_server(buf, &len, bat_mv, &status, &now);
    if (!ok) wifi_off();
    if (no_photo_yet(status)) {
        store_clear();
        Serial.printf("[magnet] paired, but no photo chosen for this magnet yet; asking again in %u s\n",
                      (unsigned)NO_PHOTO_RETRY_SECONDS);
        return FETCH_NO_PHOTO;
    }
    if (!ok) {
        Serial.printf("[magnet] fetch failed (HTTP %d, %u bytes); keeping old image\n", status, (unsigned)len);
        return FETCH_FAILED;
    }
    Serial.printf("[magnet] got photo %s%s, battery %d mV\n", now.tag.c_str(), now.same ? " (stored)" : "", bat_mv);
    if (now.same) {                          /* the stored photo's turn: it is used up */
        memcpy(buf, held, FRAME_BYTES);
        store_clear();
    }
    if (held) {
        photo_request later;
        later.keep = true;
        if (!now.same) later.have = now.have;
        ok = ask_server(held, &len, -1, &status, &later);
        wifi_off();
        if (ok && !later.same) store_save(held, later.tag.c_str());
        else if (!ok) Serial.printf("[magnet] no next photo to store (HTTP %d)\n", status);
    } else {
        wifi_off();
    }
    return draw_photo(buf, bat_mv) ? FETCH_OK : FETCH_FAILED;
}

/* Draw the photo in buffer 1 (loaded by store_load) at once, then tell the server and store
 * the one after it.
 * Ruling: Wi-Fi starts after the panel is done, not during, so their currents never add up
 * on the battery — cost if wrong: some seconds more awake per press or shake. */
static bool draw_stored(const String &tag, int bat_mv)
{
    uint8_t *buf = frame_buffer(1);
    Serial.printf("[magnet] drawing stored photo %s at %lu ms, battery %d mV\n", tag.c_str(), millis(), bat_mv);
    set_unreported(photo_id_of_tag(tag.c_str()));
    store_clear();
    bool drawn = draw_photo(buf, bat_mv);
    if (join_wifi()) {
        photo_request later;
        later.keep = true;
        size_t len = 0;
        int status = 0;
        bool ok = ask_server(buf, &len, bat_mv, &status, &later);
        wifi_off();
        if (ok) store_save(buf, later.tag.c_str());
        else Serial.printf("[magnet] no next photo to store (HTTP %d)\n", status);
    }
    return drawn;
}

static void set_failures(int n)
{
    prefs.putInt("wake_fail", n);
}

/* Draw the setup screen and run the portal, then fetch. FETCH_OK: a photo is drawn.
 * FETCH_NO_PHOTO: paired, nothing chosen yet (the setup screen stays). Anything else:
 * setup did not finish. */
static fetch_result run_setup(void)
{
    Serial.println("[magnet] setup mode");
    epd_show_frame(setup_screen_frame, sizeof(setup_screen_frame));
    String key = net_token();
    bool done = setup_portal_run(PORTAL_TIMEOUT_S);
    if (net_token() != key) {                /* paired anew: the stored photo was the old magnet's */
        store_clear();
        prefs.putInt("shown_id", -1);
    }
    if (!done) return FETCH_FAILED;
    fetch_result r = fetch_and_draw(battery_read_mv());
    if (r == FETCH_OK || r == FETCH_NO_PHOTO) set_failures(0);
    return r;
}

/* Deadline for the next wake after a setup run that ended in r. */
static uint64_t after_setup_deadline(fetch_result r)
{
    uint32_t s = r == FETCH_OK ? DAILY_SLEEP_SECONDS
               : r == FETCH_NO_PHOTO ? NO_PHOTO_RETRY_SECONDS : SETUP_SLEEP_SECONDS;
    return now_us() + (uint64_t)s * US;
}

/* The daily wake (timer, first power-up, or a single reset press). stored: the tag of the
 * photo to draw from flash (a press, with someone waiting), "" to ask the server first.
 * Ruling: a press that drew the stored photo leaves the failure count alone, even if Wi-Fi
 * then fails — cost if wrong: setup opens a day later after the Wi-Fi changes. */
static void run_daily(const String &stored = "")
{
    shakes_today = 0;
    int bat = battery_read_mv();             /* before Wi-Fi: the radio makes it sag */
    if (stored.length() && draw_stored(stored, bat)) {
        next_daily_deadline_us = now_us() + (uint64_t)next_sleep_seconds(true, 0) * US;
        return;
    }
    fetch_result r = fetch_and_draw(bat);
    uint64_t now = now_us();
    if (r == FETCH_OK) {
        set_failures(0);
        next_daily_deadline_us = now + (uint64_t)next_sleep_seconds(true, 0) * US;
        return;
    }
    if (r == FETCH_NO_PHOTO) {               /* not a failure: keep the screen, ask again soon */
        set_failures(0);
        next_daily_deadline_us = now + (uint64_t)NO_PHOTO_RETRY_SECONDS * US;
        return;
    }
    int fails = prefs.getInt("wake_fail", 0) + 1;
    set_failures(fails);
    Serial.printf("[magnet] failed wake %d in a row\n", fails);
    if (r == FETCH_NO_KEY || should_enter_setup(fails)) {
        next_daily_deadline_us = after_setup_deadline(run_setup());
        return;
    }
    next_daily_deadline_us = now + (uint64_t)next_sleep_seconds(false, fails) * US;
}

/* Setup started by hand (reset double press or a 5 s hold). The daily wake stays where it
 * was; if setup gives up, try a normal wake again after FAIL_RETRY_SECONDS, so a magnet put
 * into setup by mistake goes back to photos by itself. */
static void run_manual_setup(void)
{
    fetch_result r = run_setup();
    bool ok = r == FETCH_OK;
    uint64_t now = now_us();
    if (ok && next_daily_deadline_us <= now) next_daily_deadline_us = now + (uint64_t)DAILY_SLEEP_SECONDS * US;
    if (r == FETCH_NO_PHOTO) {               /* paired: check for photos soon */
        uint64_t soon = after_setup_deadline(r);
        if (next_daily_deadline_us <= now || soon < next_daily_deadline_us) next_daily_deadline_us = soon;
    } else if (!ok) {
        uint64_t retry = now + (uint64_t)FAIL_RETRY_SECONDS * US;
        if (next_daily_deadline_us <= now || retry < next_daily_deadline_us) next_daily_deadline_us = retry;
    }
}

/* An extra photo (edge button or shake) if the day's cap and the gap allow one.
 * Ruling: an extra photo that fails is not a failed daily wake (wake_fail unchanged). */
static bool extra_photo_allowed(void)
{
    uint64_t since = last_shake_us ? (now_us() - last_shake_us) / US : UINT32_MAX;
    uint32_t since_s = since > UINT32_MAX ? UINT32_MAX : (uint32_t)since;
    if (shake_allowed(shakes_today, since_s, EXTRA_PHOTO_CAP, EXTRA_PHOTO_GAP_S)) return true;
    Serial.printf("[magnet] extra photo not allowed (%d today)\n", shakes_today);
    return false;
}

static void extra_photo(void)
{
    uint64_t now = now_us();
    int bat = battery_read_mv();
    uint8_t *held = frame_buffer(1);
    String stored = held ? store_load(held) : String();
    if (stored.length()) draw_stored(stored, bat);
    else fetch_and_draw(bat);
    shakes_today++;
    last_shake_us = now;
}

#if HAS_MPU
/* A D9 wake: check the cap first (no sampling, Wi-Fi or panel when it is used up), then
 * sample 1.5 s and fetch only for a deliberate shake. go_to_sleep re-arms the MPU. */
static void handle_shake(void)
{
    if (!extra_photo_allowed()) return;
    if (shake_detect()) extra_photo();
}
#endif

static void handle_button(void)
{
    rtc_gpio_deinit((gpio_num_t)PIN_BUTTON);
    pinMode(PIN_BUTTON, INPUT_PULLUP);
    uint32_t start = millis();
    while (digitalRead(PIN_BUTTON) == LOW && millis() - start < BUTTON_STUCK_MS) delay(10);
    uint32_t held = millis() - start;
    bool released = digitalRead(PIN_BUTTON) == HIGH;
    button_action_t action = button_action(held, released);
    Serial.printf("[magnet] button held %lu ms, %s\n", (unsigned long)held, released ? "released" : "stuck");

    if (action == BUTTON_SETUP) {
        run_manual_setup();
    } else if (action == BUTTON_NEXT_PHOTO) {
        if (extra_photo_allowed()) extra_photo();
    }
    /* BUTTON_STUCK: nothing; go_to_sleep leaves D5 unarmed while it stays down. */
}

#if HAS_MPU
/* Ready the MPU6050 to wake us on motion. True if D9 may be armed.
 * Ruling: once the day's extra photos are used up, the MPU sleeps and D9 is not armed until
 * the next daily wake (resets shakes_today): no motion wakes that could not show a photo,
 * and a few uA saved — cost if wrong: none, a shake could do nothing then anyway.
 * Ruling: if INT still reads low after setup (motion going on, or a fault), retry for about
 * a second, then leave D9 unarmed rather than risk a wake loop — cost if wrong: shake does
 * nothing until the next daily wake or button press. */
static bool arm_mpu(void)
{
    if (shakes_today >= EXTRA_PHOTO_CAP) {
        mpu6050_sleep();
        Serial.println("[magnet] extra photos used up today: shake off until the daily wake");
        return false;
    }
    if (!mpu6050_init_motion_wake()) return false;
    pinMode(PIN_MPU_INT, INPUT);
    for (int i = 0; i < 10; i++) {
        delay(100);
        if (digitalRead(PIN_MPU_INT) == HIGH) return true;
        mpu6050_clear_interrupt();
    }
    Serial.println("[magnet] MPU interrupt stuck low: shake not armed");
    return false;
}
#endif

static void go_to_sleep(void)
{
    epd_prepare_sleep();
    uint64_t now = now_us();
    if (next_daily_deadline_us <= now) next_daily_deadline_us = now + (uint64_t)FAIL_RETRY_SECONDS * US;
    uint32_t secs = remaining_sleep_seconds(next_daily_deadline_us, now);
    if (secs == 0) secs = 1;
    esp_sleep_enable_timer_wakeup((uint64_t)secs * US);

    bool button_low = false;
#if HAS_EDGE_BUTTON
    pinMode(PIN_BUTTON, INPUT_PULLUP);
    delay(2);
    button_low = digitalRead(PIN_BUTTON) == LOW;
#endif
    bool mpu_armed = false;
#if HAS_MPU
    mpu_armed = arm_mpu();
#endif
    uint8_t pins = wake_pins(HAS_EDGE_BUTTON, button_low, mpu_armed);
    uint64_t mask = 0;
    if (pins & WAKE_PIN_D5) {
        mask |= 1ULL << PIN_BUTTON;
        rtc_gpio_pullup_en((gpio_num_t)PIN_BUTTON);
        rtc_gpio_pulldown_dis((gpio_num_t)PIN_BUTTON);
        esp_sleep_pd_config(ESP_PD_DOMAIN_RTC_PERIPH, ESP_PD_OPTION_ON);   /* keep the pull-up powered */
    } else if (HAS_EDGE_BUTTON) {
        pinMode(PIN_BUTTON, INPUT);          /* stuck button: no pull-up current through it */
        rtc_gpio_pullup_dis((gpio_num_t)PIN_BUTTON);
    }
    if (pins & WAKE_PIN_D9) {
        mask |= 1ULL << PIN_MPU_INT;
        rtc_gpio_pullup_dis((gpio_num_t)PIN_MPU_INT);      /* the MPU drives INT push-pull */
        rtc_gpio_pulldown_dis((gpio_num_t)PIN_MPU_INT);
    }
    if (mask) esp_sleep_enable_ext1_wakeup_io(mask, ESP_EXT1_WAKEUP_ANY_LOW);

    Serial.printf("[magnet] sleeping %lu s, wake pins 0x%x\n", (unsigned long)secs, pins);
    Serial.flush();
    esp_deep_sleep_start();
}

static void end_double_press(void *) { prefs.putBool("dbl_press", false); }

/* The reset button, or first power-up. With a photo stored, drawing it starts inside the
 * double-press window: a second press restarts the chip wherever it is, straight into setup. */
static void run_press(void)
{
    prefs.putBool("dbl_press", true);        /* a second press now lands in BOOT_SETUP */
    uint32_t start = millis();
    uint8_t *held = frame_buffer(1);
    String stored = held ? store_load(held) : String();
    esp_timer_handle_t timer = NULL;
    esp_timer_create_args_t args = {};
    args.callback = end_double_press;
    args.name = "dbl_press";
    if (stored.length() && esp_timer_create(&args, &timer) == ESP_OK
        && esp_timer_start_once(timer, DOUBLE_PRESS_WINDOW_MS * 1000ULL) == ESP_OK) {
        run_daily(stored);
        while (millis() - start < DOUBLE_PRESS_WINDOW_MS + 200) delay(10);   /* only if drawing failed early */
        return;
    }
    delay(DOUBLE_PRESS_WINDOW_MS);
    prefs.putBool("dbl_press", false);
    run_daily();
}

void setup()
{
#ifdef PIN_RED_LED
    /* Left alone, this pin floats and the red LED stays lit. Held off, also through deep sleep
     * (epd_prepare_sleep turns on gpio_deep_sleep_hold_en). */
    gpio_hold_dis((gpio_num_t)PIN_RED_LED);
    pinMode(PIN_RED_LED, OUTPUT);
    digitalWrite(PIN_RED_LED, RED_LED_OFF);
    gpio_hold_en((gpio_num_t)PIN_RED_LED);
#endif
    Serial.begin(115200);
    delay(50);
    prefs.begin("magnet", false);

    esp_reset_reason_t reason = esp_reset_reason();
    uint32_t causes = esp_sleep_get_wakeup_causes();   /* bit per esp_sleep_wakeup_cause_t */
    Serial.printf("[magnet] reset reason %d, wake causes 0x%lx\n", (int)reason, (unsigned long)causes);

    if (reason == ESP_RST_BROWNOUT) {
        /* Ruling: a brownout means the battery cannot carry the Wi-Fi burst. Retrying at once
         * would loop and drain it; sleep a day instead (the panel keeps the last photo). */
        Serial.println("[magnet] brownout: sleeping a day");
        next_daily_deadline_us = now_us() + (uint64_t)DAILY_SLEEP_SECONDS * US;
        go_to_sleep();
    }

    if (causes & (1UL << ESP_SLEEP_WAKEUP_EXT1)) {
        uint64_t woke = esp_sleep_get_ext1_wakeup_status();
        if (HAS_EDGE_BUTTON && (woke & (1ULL << PIN_BUTTON))) handle_button();
#if HAS_MPU
        else if (woke & (1ULL << PIN_MPU_INT)) handle_shake();
#endif
        go_to_sleep();
    }

    wake_kind_t wake = reason == ESP_RST_POWERON ? WAKE_POWER_ON
                     : reason == ESP_RST_DEEPSLEEP ? WAKE_DEEP_SLEEP : WAKE_OTHER;
    bool pressed = prefs.getBool("dbl_press", false);
    /* Left over from a press whose window was cut short by another kind of restart: without
     * this, the next single press, even days later, would open setup. */
    if (pressed && wake != WAKE_POWER_ON) prefs.putBool("dbl_press", false);
    switch (boot_action(wake, pressed)) {
    case BOOT_SETUP:
        prefs.putBool("dbl_press", false);
        run_manual_setup();
        break;
    case BOOT_ARM_DOUBLE_PRESS:
        run_press();
        break;
    case BOOT_NORMAL:
        run_daily();
        break;
    }
    go_to_sleep();
}

void loop() {}
