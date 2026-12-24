/* Wi-Fi and the server (Task 4; pairing for Task 5). */
#pragma once

#include <Arduino.h>
#include <stddef.h>
#include <stdint.h>

/* Join a network as a station. True once connected, false after timeout_ms. */
bool wifi_join(const char *ssid, const char *pass, uint32_t timeout_ms, bool retry = false);

/* What else a photo request says and learns, for the photo kept on the magnet (photo_store.h). */
struct photo_request {
    bool keep = false;       /* ask for the photo to store (/upcoming), not the one to show (/next) */
    String have;             /* tag of the stored photo; "" for none */
    int32_t shown = -1;      /* a stored photo drawn since the last contact; -1 for none */
    uint32_t seq = 0;        /* its number, the same on every resend */
    String tag;              /* reply: the photo's tag */
    bool same = false;       /* reply: it is the one in have; nothing was downloaded */
};

/* GET /api/device/next?bat_mv=... over HTTPS with this magnet's key (bat_mv below 0: left
 * out). Fills buf (cap bytes)
 * and sets *out_len and *http_status (negative: no HTTP answer). True only for a full frame
 * (frame_ok), or when req->same is set. A reply longer than cap reports cap + 1 bytes. */
bool net_fetch_frame(uint8_t *buf, size_t cap, size_t *out_len, int bat_mv, int *http_status, photo_request *req = NULL);

/* The magnet's key: NVS namespace "server", key "token", else secrets.h's DEVICE_TOKEN.
 * Empty when the magnet was never paired. */
String net_token(void);

/* Task 5: trade a pairing code for this magnet's key (POST /api/device/pair) and save the
 * key to NVS. On success name is the magnet's name on the page; on failure err says why, in
 * words for the setup page. Needs Wi-Fi. */
bool net_pair(const char *code, String &name, String &err);

/* Saved Wi-Fi (NVS namespace "wifi"), else secrets.h's development network. */
void net_wifi_creds(String &ssid, String &pass);
void net_save_wifi(const String &ssid, const String &pass);
