# Bench bring-up (Task 1)

`bench.ino` is a serial menu for testing the panel on the bench. Board: XIAO_ESP32S3, PSRAM "OPI PSRAM",
Arduino-ESP32 4.0.0 or later. For the ESP32-S3 Super Mini see [its section](#esp32-s3-super-mini) below. Open the Serial Monitor at 115200 and send one letter (the list is at the
top of `bench.ino`). Record what you see in `RESULTS.md`.

## Wiring (by D number)

These are the pins in `firmware/magnet/settings.h`; the bench sketch uses the panel ones. The
silkscreen on the XIAO's underside, USB-C to the left: top row **D0 D1 D2 D3 D4 D5 D6**, bottom row
**VUSB GND 3V3 D10 D9 D8 D7**, and the **BAT − / BAT +** pads in the middle (− nearer the USB-C)
(checked against Erik's board).

### Display adapter (DESPI-E01 header pads)

| Adapter pad | XIAO pin |
|---|---|
| BUSY | **D4** |
| RES | **D3** |
| DC | **D2** |
| CS | **D1** |
| SCLK | **D8** |
| SDI | **D10** |
| 3V3 | **3V3** |
| GND | **GND** |

### Battery

| What | XIAO pin |
|---|---|
| Battery + | **BAT +** pad (underside) |
| Battery − | **BAT −** pad (underside, nearer the USB-C) |
| Battery sense | **D0**: two 1 MΩ resistors in series from battery + to battery −, the middle to D0 (put them at the battery's own leads, so one thin wire runs to the board; Erik, 2026-12-16) |

### MPU6050 (only if shake is fitted)

Erik's board (GY-521 style) has one row: VCC, GND, SCL, SDA, XDA, XCL, AD0, INT. XDA, XCL and AD0 stay
unconnected (AD0 open gives address 0x68).

| MPU6050 pin | XIAO pin |
|---|---|
| VCC | **3V3** |
| GND | **GND** |
| SDA | **D6** |
| SCL | **D7** |
| INT | **D9** |

**Not used:** D5 (the dropped edge button): leave it unconnected. VUSB stays unconnected too.

Unconfirmed until the bench says so: the pin map itself (Task 1 checks it), and shake on D6/D7, which
double as the serial port pins (the chip's start-up messages toggle D6 briefly at power-on).

## ESP32-S3 Super Mini

The stand-in board while a new XIAO is on order (ledger, 2026-12-15). Its chip is the
ESP32-S3FH4R2 (4 MB flash, 2 MB quad PSRAM; read the marking on the chip). Its charger is a TP4054
(100 mA, from the seller's schematic) feeding the **B+ / B−** pads on the back.

**Arduino IDE board settings:** board **ESP32S3 Dev Module**; PSRAM **QSPI PSRAM**; Flash Size
**4MB (32Mb)**; Partition Scheme **Minimal SPIFFS (1.9MB APP with OTA/128KB SPIFFS)** (the magnet
sketch is 1.43 MB, too big for the default 1.2 MB slot); USB CDC On Boot **Enabled** (else the
Serial Monitor stays silent). If it will not upload, hold BOOT while plugging in USB.

The Super Mini has its own pin map (`settings.h`, picked by the board setting), laid out so no wires
cross at the board (Erik, 2026-12-16). Every wire goes to an edge pin, by the GPIO number printed
beside it. In the case, seen from the front with USB-C down, the column facing the adapter reads
TX, RX, 1 … 7 upward; the column against the side wall reads 5V, GND, 3V3, 13 … 8.

| What | Super Mini pin (silkscreen) | Where |
|---|---|---|
| Adapter BUSY | **7** | adapter-side column, top |
| Adapter RES | **6** | |
| Adapter DC | **5** | |
| Adapter CS | **4** | |
| Adapter SCLK | **3** | |
| Adapter SDI | **2** | |
| Battery sense (middle of the 2 × 1 MΩ divider at the battery's leads) | **1** | below the adapter's six |
| MPU SCL | **8** | wall-side column, top |
| MPU SDA | **9** | |
| MPU INT | **10** | (if the MPU lies the other way round, swap SCL and INT in `settings.h` instead of crossing the wires) |
| Free | TX, RX (a serial port for debugging), 11, 12, 13 | |
| 3V3 / GND | **3V3** / **GND** | wall-side column, near the USB-C |
| Battery + / − | **B+ / B−** pads | on the underside, by the USB-C (below the panel) |

Before soldering the battery:

- **Check the pads' polarity with a meter.** Erik's board (HW-747 V0.0.2) prints B+ on the pad nearer the
  5V/GND edge and B− on the one nearer TX/RX (the seller's picture had both as "B+").
  With USB plugged in and no battery, the + pad reads about 4.2 V against GND (the charger's
  output; it may jump about); the − pad reads 0 V and beeps to GND.
- **Leave the BOOST jumper open.** Open charges at 100 mA (fine for the 303450, about 5 to 6 hours
  from empty). The schematic puts 1.5 kΩ beside the 10 kΩ when it is bridged, which asks the TP4054 for
  far more than the battery's 250 mA limit.
- Tape or glue the battery leads to the board before handling it, so no pull reaches the pads.

Unknowns to measure (rows in `RESULTS.md`):

- **Sleep current.** The seller says about 43 µA. The board's WS2812 RGB LED sits on 3V3 all the
  time and such LEDs typically draw a few hundred µA to 1 mA even when dark; if the sleep current
  is high, removing that LED is the first thing to try. The red LED is driven by GPIO48 (through
  1 kΩ), so it is off while the chip sleeps.
- **Lowest battery voltage that still runs Wi-Fi.** The schematic does not show how B+ reaches
  the 3.3 V regulator (the seller says B+ takes 3.3 to 6 V) or which regulator it is. Run the
  magnet from a bench supply on B+ and lower it until a Wi-Fi join browns out; if that is near
  `LOW_BATTERY_MV` (3500), the low-battery warning must rise.
- **Wi-Fi at the fridge.** The antenna is on the board (some units ship with it soldered on
  backwards, says espboards.dev); `firmware/rssi` shows the signal where the magnet will sit.
