/* The stored next photo: see photo_store.h. Sector 0 of the slot holds the header, the frame
 * starts at sector 1. The header goes in last, so losing power halfway leaves no photo. */
#include <esp_ota_ops.h>
#include <esp_partition.h>

#include "logic.h"
#include "photo_store.h"

static const size_t SECTOR = 4096;
static const size_t FRAME_AREA = (FRAME_BYTES + SECTOR - 1) / SECTOR * SECTOR;

static const esp_partition_t *slot(void)
{
    const esp_partition_t *p = esp_ota_get_next_update_partition(NULL);
    return p && p != esp_ota_get_running_partition() && p->size >= SECTOR + FRAME_AREA ? p : NULL;
}

String store_load(uint8_t *frame)
{
    const esp_partition_t *p = slot();
    store_header_t h;
    if (!p || !frame || esp_partition_read(p, 0, &h, sizeof h) != ESP_OK || !store_header_ok(&h)) return "";
    if (esp_partition_read(p, SECTOR, frame, FRAME_BYTES) != ESP_OK || !store_frame_ok(&h, frame)) {
        Serial.println("[store] stored photo is damaged; ignoring it");
        return "";
    }
    return h.tag;
}

bool store_save(const uint8_t *frame, const char *tag)
{
    const esp_partition_t *p = slot();
    store_header_t h;
    if (!p || !store_header_make(&h, tag, frame)) return false;
    uint32_t t0 = millis();
    bool ok = esp_partition_erase_range(p, 0, SECTOR + FRAME_AREA) == ESP_OK
           && esp_partition_write(p, SECTOR, frame, FRAME_BYTES) == ESP_OK
           && esp_partition_write(p, 0, &h, sizeof h) == ESP_OK;
    Serial.printf("[store] photo %s %s in %lu ms\n", tag, ok ? "stored" : "NOT stored", (unsigned long)(millis() - t0));
    return ok;
}

void store_clear(void)
{
    const esp_partition_t *p = slot();
    if (p) esp_partition_erase_range(p, 0, SECTOR);
}
