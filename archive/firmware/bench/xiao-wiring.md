# XIAO ESP32-S3 bench wiring (archived)

> Archived 2026-12-16 from `firmware/bench/README.md`: the Super Mini is now the board (Erik). This is the
> XIAO's wiring, kept as it was. `settings.h` and `bench.ino` still hold the XIAO pin map behind
> `#if defined(ARDUINO_XIAO_ESP32S3)`, so a XIAO (board XIAO_ESP32S3, PSRAM "OPI PSRAM") still builds with these pins.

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
