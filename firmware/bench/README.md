# Bench bring-up (Task 1)

`bench.ino` is a serial menu for testing the panel on the bench, on the ESP32-S3 Super Mini (the board,
below). Arduino-ESP32 4.0.0 or later. Open the Serial Monitor at 115200 and send one letter (the list
is at the top of `bench.ino`). Record what you see in `RESULTS.md`. The XIAO's wiring is archived in
`archive/firmware/bench/xiao-wiring.md` (the XIAO pin map still builds, behind a board check).

## ESP32-S3 Super Mini

The board (Erik, 2026-12-16; ledger 2026-12-15/16). Its chip is the
ESP32-S3FH4R2 (4 MB flash, 2 MB quad PSRAM; read the marking on the chip). Its charger is a TP4054
(100 mA, from the seller's schematic) feeding the **B+ / B−** pads on the back.

**Arduino IDE board settings:** board **ESP32S3 Dev Module**; PSRAM **QSPI PSRAM**; Flash Size
**4MB (32Mb)**; Partition Scheme **Minimal SPIFFS (1.9MB APP with OTA/128KB SPIFFS)** (the magnet
sketch is 1.43 MB, too big for the default 1.2 MB slot); USB CDC On Boot **Enabled** (else the
Serial Monitor stays silent). If it will not upload, hold BOOT while plugging in USB.
After a BOOT start the board can stay in the bootloader once flashed (no serial output): press reset, or
run `esptool --port COMx --after watchdog-reset read-mac`.

The pin map (`settings.h`; the XIAO's is kept behind a board check) is laid out so no wires cross at the
board (Erik, 2026-12-16). Every wire goes to an edge pin, by the GPIO number printed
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
| MPU VCC / GND | battery + / − leads, at the battery (not the board) | the MPU board has its own 3.3 V regulator (Erik's beep test, 2026-12-19), so it runs from the battery; no wire passes the flap |
| 3V3 / GND | **3V3** / **GND** | wall-side column, near the USB-C. On the built magnet 3V3 feeds the adapter and the MPU (Erik, 2026-12-26); run it straight left to the ribbon's area, not up behind the panel |
| Battery + / − | **B+ / B−** pads | on the underside, by the USB-C (below the panel) |

Erik's board (GY-521 style) has one row: VCC, GND, SCL, SDA, XDA, XCL, AD0, INT. XDA, XCL and AD0 stay
unconnected (AD0 open gives address 0x68).

Its VCC feeds a 5-pin regulator (the chip beside VCC; Erik, 2026-12-19, meter unpowered: GND beeps to its
left middle leg, VCC to its two other left legs, nothing to its right legs), so VCC takes the battery's 3.0
to 4.2 V. B− beeps to the Super Mini's GND, so the battery's − lead is the common ground. The board's power
LED (the small pale part below AD0, if it lights) is on all the time: remove it for sleep current.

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

- **Sleep current.** The seller says about 43 µA. The board has three LEDs (Erik, 2026-12-23): an
  addressable RGB one on GPIO48 (a sleep drain even when dark; broken off on the built magnet, and
  the firmware does not use it), a blue one that lights while charging, and a red one, also on
  GPIO48, which `magnet.ino` holds off awake and asleep (seen off on battery, a minute
  after a photo is drawn). Other sketches leave the pin alone, and then it is lit.
- **Lowest battery voltage that still runs Wi-Fi.** The schematic does not show how B+ reaches
  the 3.3 V regulator (the seller says B+ takes 3.3 to 6 V) or which regulator it is. Run the
  magnet from a bench supply on B+ and lower it until a Wi-Fi join browns out; if that is near
  `LOW_BATTERY_MV` (3500), the low-battery warning must rise.
- **Wi-Fi at the fridge.** The antenna is on the board (some units ship with it soldered on
  backwards, says espboards.dev); `firmware/rssi` shows the signal where the magnet will sit.

## Measuring the Super Mini's sleep current

Use `firmware/sleeptest/sleeptest.ino`: it needs no serial input, waits 15 s after boot, then deep-sleeps
for good (reset or power-cycle to run it again). Flash it over USB first.

1. **Unplug USB.** With USB in, the charger feeds the battery and the reading means nothing.
2. Put the meter **in series in the battery + lead** (break the lead; meter COM toward the board, the
   µA/mA input toward the battery's +), on its **µA or mA range**, with the leads in the matching jacks.
3. **Clip a jumper across the meter's two leads** before connecting the battery. Boot draws tens of mA;
   through the µA range's shunt that would drop the voltage and reset the board in a loop.
4. Connect the battery. The board boots through the jumper. Within the 15 s, or after it (it is asleep
   by then), **remove the jumper**: the meter now carries the current. Do not switch ranges with the
   board running: most meters open the circuit for a moment and the board reboots.
5. Read the value after it settles (a few seconds). Under ~100 µA: fine. Around 0.5 mA or more: the
   WS2812 (the white "48" part by pin 10) or the red LED (GPIO48; lit unless held low) is the likely cause.

Record it in `RESULTS.md` (Super Mini: deep-sleep current). The board's LDO, the charger chip and the
LED all count; this is what the battery really sees.

