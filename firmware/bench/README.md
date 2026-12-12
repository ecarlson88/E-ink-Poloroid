# Bench bring-up (Task 1)

`bench.ino` is a serial menu for testing the panel on the bench. Board: XIAO_ESP32S3, PSRAM "OPI PSRAM",
Arduino-ESP32 4.0.0 or later. Open the Serial Monitor at 115200 and send one letter (the list is at the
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
| Battery sense | **D0**: two 1 MΩ resistors in series from BAT + to GND, the middle to D0 |

### MPU6050 (only if shake is fitted)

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
