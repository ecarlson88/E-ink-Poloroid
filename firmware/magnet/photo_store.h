/* The next photo, kept in flash so a press or shake can draw it at once
 * (docs/superpowers/specs/2026-12-24-stored-next-photo-design.md). It lives in the app slot
 * that over-the-air updates would use; this firmware has none. Never store there if OTA is
 * ever added. One photo at a time; a half-written or damaged one reads as empty. */
#pragma once

#include <Arduino.h>
#include <stdint.h>

/* Read the stored photo into frame (FRAME_BYTES). Returns its tag, "" if there is none. */
String store_load(uint8_t *frame);
bool store_save(const uint8_t *frame, const char *tag);
void store_clear(void);
