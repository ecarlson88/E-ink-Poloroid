/* Bench bring-up for the panel (Task 1 Steps 3 to 7). Board: XIAO_ESP32S3, PSRAM "OPI PSRAM",
 * or for the ESP32-S3 Super Mini "ESP32S3 Dev Module", PSRAM "QSPI PSRAM", flash 4MB, partition
 * "Minimal SPIFFS", USB CDC On Boot enabled; Arduino-ESP32 4.0.0 or later. Open the Serial Monitor at 115200 and send one letter:
 *
 *   c  corner test frame (Step 4: orientation and nibble order; see tools/make_test_frames.py)
 *   t  the corner frame re-sent as 480 lines of 720 along the long side (the bench finding),
 *      with two horizontal-line patches near the bottom: left = high nibble first, right = low
 *   r  receive a server frame (172,800 raw bytes) over USB and draw it as is
 *   u  receive a portrait-row frame over USB and draw it in line order
 *   s  six-color swatch (Task 4 Step 6)
 *   w  all white          k  all black
 *   m  write mode: one byte per CS pulse as in Good Display's sample, or 4,092-byte batches (Step 5)
 *   f  SPI clock: 2 -> 4 -> 8 -> 10 MHz -> 2 (Step 5)
 *   p  detect the BUSY polarity, as the sample does at start
 *   z  wake path (Step 7): panel deep sleep, hardware reset, init and draw again
 *   d  ESP32 deep sleep with the panel asleep, for the current measurement (Step 6);
 *      press the reset button to come back
 *
 * Every draw logs the data transfer time and the refresh time (0x12 to BUSY release).
 * Record the results in firmware/bench/RESULTS.md. The pins are the plan's (settings.h). */
#include <Arduino.h>
#include <driver/gpio.h>
#include <driver/spi_master.h>
#include <esp_heap_caps.h>
#include <esp_sleep.h>

#include "test_frames.h"

/* GPIO numbers, as firmware/magnet/settings.h (MOSI SCK CS DC RST BUSY): XIAO D10 D8 D1 D2 D3 D4; the Super Mini prints them. */
#if defined(ARDUINO_XIAO_ESP32S3)
static const int PIN_MOSI = 9, PIN_SCK = 7, PIN_CS = 2, PIN_DC = 3, PIN_RST = 4, PIN_BUSY = 5;
#else   /* ESP32-S3 Super Mini: the same as firmware/magnet/settings.h */
static const int PIN_MOSI = 2, PIN_SCK = 3, PIN_CS = 4, PIN_DC = 5, PIN_RST = 6, PIN_BUSY = 7;
#endif
static const size_t FRAME_BYTES = 172800;
static const size_t CHUNK = 4092;
static const uint32_t CLOCKS[] = {2000000, 4000000, 8000000, 10000000};

static spi_device_handle_t spi;
static bool spi_ready = false;
static int clock_index = 0;
static bool batched = false;                 /* start as the sample does */
static bool busy_active_low = true;          /* the datasheet: L = busy */
static bool ignore_busy = false;
static uint8_t *frame;

static void spi_setup(void)
{
    if (spi_ready) spi_bus_remove_device(spi);
    else {
        spi_bus_config_t bus = {};
        bus.mosi_io_num = PIN_MOSI;
        bus.miso_io_num = -1;                /* GPIO8 is the XIAO default MISO: keep it free for the MPU */
        bus.sclk_io_num = PIN_SCK;
        bus.quadwp_io_num = -1;
        bus.quadhd_io_num = -1;
        bus.max_transfer_sz = 4096;
        ESP_ERROR_CHECK(spi_bus_initialize(SPI2_HOST, &bus, SPI_DMA_CH_AUTO));
    }
    spi_device_interface_config_t dev = {};
    dev.mode = 0;
    dev.clock_speed_hz = CLOCKS[clock_index];
    dev.spics_io_num = -1;
    dev.queue_size = 1;
    ESP_ERROR_CHECK(spi_bus_add_device(SPI2_HOST, &dev, &spi));
    spi_ready = true;
    Serial.printf("SPI %lu Hz, %s writes\n", (unsigned long)CLOCKS[clock_index], batched ? "batched" : "byte-at-a-time");
}

static void spi_send(const uint8_t *p, size_t n)
{
    while (n) {
        size_t k = n < CHUNK ? n : CHUNK;
        spi_transaction_t t = {};
        t.length = k * 8;
        t.tx_buffer = p;
        spi_device_polling_transmit(spi, &t);
        p += k;
        n -= k;
    }
}

static void command(uint8_t c)
{
    digitalWrite(PIN_DC, LOW);
    digitalWrite(PIN_CS, LOW);
    spi_send(&c, 1);
    digitalWrite(PIN_CS, HIGH);
}

static void data(const uint8_t *p, size_t n)
{
    digitalWrite(PIN_DC, HIGH);
    if (batched) {
        digitalWrite(PIN_CS, LOW);
        spi_send(p, n);
        digitalWrite(PIN_CS, HIGH);
    } else {
        for (size_t i = 0; i < n; i++) {     /* as the sample: CS around every byte */
            digitalWrite(PIN_CS, LOW);
            spi_send(p + i, 1);
            digitalWrite(PIN_CS, HIGH);
        }
    }
}

static void data1(uint8_t b) { data(&b, 1); }

static bool wait_busy(const char *stage, uint32_t timeout_ms)
{
    if (ignore_busy) return true;
    uint32_t t = millis();
    while (digitalRead(PIN_BUSY) == (busy_active_low ? LOW : HIGH)) {
        if (millis() - t > timeout_ms) {
            Serial.printf("  BUSY timeout at %s (pin=%d)\n", stage, digitalRead(PIN_BUSY));
            return false;
        }
        delay(1);
    }
    return true;
}

static void reset_panel(void)
{
    digitalWrite(PIN_RST, LOW);
    delay(20);
    digitalWrite(PIN_RST, HIGH);
    delay(20);
    wait_busy("reset", 15000);
    delay(10);
}

static void detect_busy_polarity(void)
{
    ignore_busy = false;
    if (wait_busy("polarity", 3000)) {
        Serial.printf("BUSY polarity ok, active %s\n", busy_active_low ? "low" : "high");
        return;
    }
    busy_active_low = !busy_active_low;
    if (wait_busy("polarity", 3000)) {
        Serial.printf("BUSY polarity switched: active %s\n", busy_active_low ? "low" : "high");
    } else {
        Serial.println("BUSY never idle: check the BUSY wire and panel power. Ignoring BUSY.");
        ignore_busy = true;
    }
}

static bool draw(const uint8_t *f)
{
    uint32_t t_all = millis();
    reset_panel();
    command(0xE9);
    data1(0x01);
    command(0x10);
    bool ok = wait_busy("DTM1", 15000);
    uint32_t t0 = millis();
    data(f, FRAME_BYTES);
    uint32_t transfer = millis() - t0;
    command(0x04);
    ok &= wait_busy("power on", 60000);
    delay(10);
    command(0x12);
    data1(0x00);
    t0 = millis();
    delay(10);
    ok &= wait_busy("refresh", 120000);
    uint32_t refresh = millis() - t0;
    command(0x02);
    data1(0x00);
    ok &= wait_busy("power off", 60000);
    delay(20);
    command(0x07);
    data1(0xA5);
    Serial.printf("  transfer %lu ms, refresh %lu ms, total %lu ms: %s\n", (unsigned long)transfer,
                  (unsigned long)refresh, (unsigned long)(millis() - t_all), ok ? "ok" : "BUSY TIMEOUT");
    return ok;
}

static void expand(const uint8_t *rle, size_t n)
{
    size_t o = 0;
    for (size_t i = 0; i + 1 < n && o < FRAME_BYTES; i += 2)
        for (uint8_t k = 0; k < rle[i] && o < FRAME_BYTES; k++) frame[o++] = rle[i + 1];
    if (o != FRAME_BYTES) Serial.printf("  frame expanded to %u bytes, expected %u\n", (unsigned)o, (unsigned)FRAME_BYTES);
}

static void solid(uint8_t b) { memset(frame, b, FRAME_BYTES); }

/* Bench finding (2026-12-13): the panel takes 480 lines of 720 pixels along its long side,
 * line 0 at the left edge (ribbon at the bottom), each line starting at the ribbon end.
 * 't' re-sends the portrait corner frame (480 x 720, row by row, high nibble = left) in that
 * order, and adds two horizontal-line patches (every 3rd row) near the bottom: LEFT packed with
 * the high nibble as the first pixel along the line, RIGHT with the low nibble first. The right
 * one shows even thin lines; the wrong one doubled lines. */
static uint8_t *line_frame;

static inline uint8_t portrait_px(const uint8_t *src, int x, int y)
{
    uint8_t b = src[y * 240 + x / 2];
    return (x & 1) ? (b & 0x0F) : (b >> 4);
}

static void to_lines(bool patches)
{
    if (!line_frame) line_frame = (uint8_t *)heap_caps_malloc(FRAME_BYTES, MALLOC_CAP_SPIRAM | MALLOC_CAP_8BIT);
    if (!line_frame) { Serial.println("  no memory for the line frame"); return; }
    for (int line = 0; line < 480; line++) {
        int x = line;
        for (int p = 0; p < 720; p += 2) {
            int y0 = 719 - p, y1 = 718 - p;
            uint8_t a = portrait_px(frame, x, y0), b = portrait_px(frame, x, y1);
            bool left = x >= 100 && x < 230, right = x >= 250 && x < 380;
            if (patches && (left || right) && y1 >= 575 && y0 < 616) {
                a = (y0 % 3 == 0) ? 0 : 1;
                b = (y1 % 3 == 0) ? 0 : 1;
            }
            line_frame[line * 360 + p / 2] = patches && right && y1 >= 575 && y0 < 616 ? (uint8_t)((b << 4) | a)
                                                                         : (uint8_t)((a << 4) | b);
        }
    }
}

static void help(void)
{
    Serial.println("c corner  t corner as long-side lines  r frame over USB  u portrait frame  s swatch  w white  k black  m write mode  f SPI clock  p BUSY polarity"
                   "  z wake path  d ESP32 deep sleep");
}

void setup()
{
    Serial.setRxBufferSize(32768);   /* room for a frame sent with 'u' */
    Serial.begin(115200);
    uint32_t t = millis();
    while (!Serial && millis() - t < 3000) delay(10);
    gpio_hold_dis((gpio_num_t)PIN_CS);
    gpio_hold_dis((gpio_num_t)PIN_RST);
    pinMode(PIN_CS, OUTPUT);
    pinMode(PIN_DC, OUTPUT);
    pinMode(PIN_RST, OUTPUT);
    pinMode(PIN_BUSY, INPUT);
    digitalWrite(PIN_CS, HIGH);
    digitalWrite(PIN_DC, HIGH);
    digitalWrite(PIN_RST, HIGH);
    frame = (uint8_t *)heap_caps_malloc(FRAME_BYTES, MALLOC_CAP_SPIRAM | MALLOC_CAP_8BIT);
    if (!frame) frame = (uint8_t *)malloc(FRAME_BYTES);
    Serial.printf("\nbench: frame buffer %s, BUSY pin now %d\n", frame ? "ok" : "FAILED", digitalRead(PIN_BUSY));
    spi_setup();
    delay(300);
    reset_panel();
    detect_busy_polarity();
    help();
}

void loop()
{
    if (!Serial.available() || !frame) return;
    char c = Serial.read();
    switch (c) {
    case 'c': Serial.println("corner test frame"); expand(corner_frame_rle, sizeof(corner_frame_rle)); draw(frame); break;
    case 't':
        Serial.println("corner test frame as 480 lines of 720 (long side), + nibble patches");
        expand(corner_frame_rle, sizeof(corner_frame_rle));
        to_lines(true);
        if (line_frame) draw(line_frame);
        break;
    case 'u':
    case 'r': {
        /* A frame (172,800 bytes) over USB; send the letter, then the raw bytes within 10 s.
         * 'r': drawn as received (a server frame since RENDER_VERSION 3, as the magnet does).
         * 'u': a portrait-row frame (480-pixel rows, high nibble left, like the test frames
         * and server frames before version 3), re-sent in the panel's line order. */
        Serial.printf("%c: send 172800 frame bytes now\n", c);
        size_t got = 0;
        uint32_t t = millis();
        while (got < FRAME_BYTES && millis() - t < 10000) {
            int n = Serial.available();
            if (n > 0) {
                got += Serial.readBytes(frame + got, min((size_t)n, FRAME_BYTES - got));
                t = millis();
            } else delay(1);
        }
        Serial.printf("  received %u bytes\n", (unsigned)got);
        if (got == FRAME_BYTES && c == 'r') draw(frame);
        if (got == FRAME_BYTES && c == 'u') {
            to_lines(false);
            if (line_frame) draw(line_frame);
        }
        break;
    }
    case 's': Serial.println("swatch"); expand(swatch_frame_rle, sizeof(swatch_frame_rle)); draw(frame); break;
    case 'w': Serial.println("white"); solid(0x11); draw(frame); break;
    case 'k': Serial.println("black"); solid(0x00); draw(frame); break;
    case 'm': batched = !batched; spi_setup(); break;
    case 'f': clock_index = (clock_index + 1) % 4; spi_setup(); break;
    case 'p': reset_panel(); detect_busy_polarity(); break;
    case 'z':
        Serial.println("wake path: the panel is asleep after the last draw; reset and draw again");
        expand(corner_frame_rle, sizeof(corner_frame_rle));
        Serial.println(draw(frame) ? "  PASS: second draw after deep sleep" : "  FAIL: BUSY stuck after deep sleep");
        break;
    case 'd':
        Serial.println("ESP32 deep sleep now (panel asleep, RST and CS held high). Reset to return.");
        Serial.flush();
        digitalWrite(PIN_CS, HIGH);
        digitalWrite(PIN_RST, HIGH);
        gpio_hold_en((gpio_num_t)PIN_CS);
        gpio_hold_en((gpio_num_t)PIN_RST);
        gpio_deep_sleep_hold_en();
        esp_deep_sleep_start();
        break;
    case '\n': case '\r': break;
    default: help();
    }
}
