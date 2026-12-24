#include "logic.h"

#include <string.h>

bool frame_ok(int http_status, size_t len)
{
    return http_status == 200 && len == FRAME_BYTES;
}

bool no_photo_yet(int http_status)
{
    return http_status == 204;
}

uint32_t next_sleep_seconds(bool success, int consecutive_failures)
{
    /* The failure count is not used yet: Task 5 sends the device to setup
     * mode on the third failure, before this is called. */
    (void)consecutive_failures;
    return success ? DAILY_SLEEP_SECONDS : FAIL_RETRY_SECONDS;
}

bool should_enter_setup(int consecutive_failures)
{
    return consecutive_failures >= SETUP_AFTER_FAILURES;
}

bool battery_low(int mv)
{
    return mv < LOW_BATTERY_MV;
}

/* Panel nibble values (from Good Display's sample). */
#define NIB_BLACK 0x0
#define NIB_WHITE 0x1
#define NIB_RED 0x3

#define FRAME_W 480
#define FRAME_H 720
#define LINE_BYTES (FRAME_H / 2)
#define ICON_W 48
#define ICON_H 24
#define ICON_MARGIN 16

/* (x, y) in the portrait picture, ribbon at the bottom. The frame is in the panel's line
 * order (bench, Task 1 Step 4): line x holds column x from the ribbon end, p = 719 - y. */
static void set_pixel(uint8_t *frame, int x, int y, uint8_t nibble)
{
    int p = FRAME_H - 1 - y;
    uint8_t *b = &frame[(size_t)x * LINE_BYTES + (size_t)p / 2];
    bool high = (p % 2 == 0) == (HIGH_NIBBLE_IS_LEFT != 0);
    *b = high ? (uint8_t)((*b & 0x0F) | (nibble << 4)) : (uint8_t)((*b & 0xF0) | nibble);
}

/* Icon, in icon coordinates: white background, a battery body with a 2 px
 * black outline (x 2..41, y 3..20), a terminal nub on the right
 * (x 42..45, y 8..15) and a red sliver of charge (x 6..11, y 7..16). */
static uint8_t icon_pixel(int x, int y)
{
    bool in_body = x >= 2 && x <= 41 && y >= 3 && y <= 20;
    bool in_inside = x >= 4 && x <= 39 && y >= 5 && y <= 18;
    bool in_nub = x >= 42 && x <= 45 && y >= 8 && y <= 15;
    bool in_charge = x >= 6 && x <= 11 && y >= 7 && y <= 16;
    if (in_charge) return NIB_RED;
    if ((in_body && !in_inside) || in_nub) return NIB_BLACK;
    return NIB_WHITE;
}

void overlay_low_battery(uint8_t *frame)
{
    const int x0 = FRAME_W - ICON_MARGIN - ICON_W, y0 = ICON_MARGIN;
    for (int y = 0; y < ICON_H; y++)
        for (int x = 0; x < ICON_W; x++)
            set_pixel(frame, x0 + x, y0 + y, icon_pixel(x, y));
}

#define SHAKE_MIN_PEAK_GAP 8 /* samples (80 ms at 100 Hz) */

bool shake_is_deliberate(const int16_t *dev_mg, size_t n, int16_t threshold_mg, int min_peaks)
{
    int peaks = 0;
    bool have_last = false;
    size_t last_peak = 0;
    for (size_t i = 0; i < n; i++) {
        bool above = dev_mg[i] >= threshold_mg;
        bool was_above = i > 0 && dev_mg[i - 1] >= threshold_mg;
        if (!above || was_above) continue;  /* not a rising crossing */
        if (have_last && i - last_peak < SHAKE_MIN_PEAK_GAP) continue;
        peaks++;
        have_last = true;
        last_peak = i;
    }
    return peaks >= min_peaks;
}

static uint64_t isqrt64(uint64_t v)    /* floor(sqrt(v)) */
{
    uint64_t r = 0, bit = 1ULL << 62;
    while (bit > v) bit >>= 2;
    while (bit) {
        if (v >= r + bit) {
            v -= r + bit;
            r = (r >> 1) + bit;
        } else {
            r >>= 1;
        }
        bit >>= 2;
    }
    return r;
}

int16_t accel_dev_mg(int16_t ax, int16_t ay, int16_t az, int32_t lsb_per_g)
{
    if (lsb_per_g <= 0) return 0;
    uint64_t sq = (uint64_t)((int64_t)ax * ax) + (uint64_t)((int64_t)ay * ay) + (uint64_t)((int64_t)az * az);
    /* sq <= 3 * 2^30, so sq * 10^6 fits in 64 bits. */
    uint64_t mag_mg = isqrt64(sq * 1000000u / ((uint64_t)lsb_per_g * (uint64_t)lsb_per_g));
    uint64_t dev = mag_mg >= 1000u ? mag_mg - 1000u : 1000u - mag_mg;
    return dev > 32767u ? (int16_t)32767 : (int16_t)dev;
}

bool shake_allowed(int shakes_today, uint32_t seconds_since_last, int cap, uint32_t min_gap_s)
{
    return shakes_today < cap && seconds_since_last >= min_gap_s;
}

uint32_t remaining_sleep_seconds(uint64_t deadline_us, uint64_t now_us)
{
    if (now_us >= deadline_us) return 0;
    /* Round up so the device never wakes before the daily deadline. */
    return (uint32_t)((deadline_us - now_us + 999999u) / 1000000u);
}

boot_action_t boot_action(wake_kind_t wake, bool double_press_flag)
{
    if (wake != WAKE_POWER_ON) return BOOT_NORMAL;
    return double_press_flag ? BOOT_SETUP : BOOT_ARM_DOUBLE_PRESS;
}

button_action_t button_action(uint32_t held_ms, bool released)
{
    if (!released) return BUTTON_STUCK;
    return held_ms >= SETUP_HOLD_MS ? BUTTON_SETUP : BUTTON_NEXT_PHOTO;
}

uint8_t wake_pins(bool has_button, bool button_low, bool has_mpu)
{
    uint8_t pins = 0;
    if (has_button && !button_low) pins |= WAKE_PIN_D5;
    if (has_mpu) pins |= WAKE_PIN_D9;
    return pins;
}

#define STORE_MAGIC 0x31544F50u             /* "POT1" */

uint32_t crc32_of(const uint8_t *data, size_t len)
{
    uint32_t crc = 0xFFFFFFFFu;
    while (len--) {
        crc ^= *data++;
        for (int i = 0; i < 8; i++) crc = (crc >> 1) ^ (0xEDB88320u & (0u - (crc & 1u)));
    }
    return ~crc;
}

int32_t photo_id_of_tag(const char *tag)
{
    int64_t id = 0;
    const char *p = tag;
    for (; *p >= '0' && *p <= '9'; p++) {
        id = id * 10 + (*p - '0');
        if (id > INT32_MAX) return -1;
    }
    return p != tag && *p == '-' ? (int32_t)id : -1;
}

bool store_header_make(store_header_t *h, const char *tag, const uint8_t *frame)
{
    size_t n = strlen(tag);
    if (n >= sizeof h->tag || photo_id_of_tag(tag) < 0) return false;
    memset(h, 0, sizeof *h);
    h->magic = STORE_MAGIC;
    h->len = FRAME_BYTES;
    h->frame_crc = crc32_of(frame, FRAME_BYTES);
    memcpy(h->tag, tag, n);
    h->header_crc = crc32_of((const uint8_t *)h, offsetof(store_header_t, header_crc));
    return true;
}

bool store_header_ok(const store_header_t *h)
{
    return h->magic == STORE_MAGIC && h->len == FRAME_BYTES
        && h->header_crc == crc32_of((const uint8_t *)h, offsetof(store_header_t, header_crc));
}

bool store_frame_ok(const store_header_t *h, const uint8_t *frame)
{
    return h->frame_crc == crc32_of(frame, FRAME_BYTES);
}
