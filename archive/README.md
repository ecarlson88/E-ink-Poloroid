# Archive

Retired designs and XIAO-era files, moved here on 2026-12-16 (Erik) when the ESP32-S3 Super Mini became
the board. Kept for reference; nothing here is current. Paths mirror where each file used to live.

| Here | What it was |
|---|---|
| `case/README.md` | The old `case/README.md`: layout v1 (full screen) and the case history |
| `case/layout.py`, `layout_v1*.png` | Layout v1, the first full-screen layout (bars or discs) |
| `case/layout_acrylic.py` / `.png` | The first acrylic-front layout (62.9 x 95.7), before the adapter was measured |
| `case/layout_acrylic_chin.py` / `.png` | The XIAO acrylic case's 2D layout (the Super Mini case was never drawn in 2D) |
| `case/aspect_options.py` / `.png` | The picture aspect-ratio options (3:4 was chosen) |
| `case/layout_pcb.py` / `.png` | The parked phase-2 custom board layout (`docs/phase2-custom-pcb.md`) |
| `case/solidcraft/README.md` | The old SolidCraft README: the XIAO acrylic case, layout v1, notes on SolidCraft 0.22 |
| `case/solidcraft/build_case_all_variants.py` | The build script before it was trimmed to the Super Mini case: `python3 build_case_all_variants.py [discs \| acrylic \| acrylic supermini]` (writes next to itself) |
| `case/solidcraft/layout_v1/` | Layout v1 in SolidCraft: `magnet_case*` (bars, discs), `back_shell*.stl`, `front_frame.stl`, renders |
| `case/solidcraft/xiao_acrylic/` | The XIAO acrylic case (pinhole for reset): `magnet_case_acrylic.*`, `tray_acrylic.stl`, `chin_strip_acrylic.stl`, renders |
| `docs/datasheets/xiao-esp32s3/` | Seeed's XIAO ESP32-S3 sheets, schematic, drawing and STEP |
| `firmware/bench/xiao-wiring.md` | The XIAO's bench wiring (the XIAO pin map still builds, behind `#if defined(ARDUINO_XIAO_ESP32S3)` in `settings.h` and `bench.ino`) |

The archived scripts were written to run from their old folders; a rerun needs their paths adjusted.
The compact case (printed front frame) is in git history only.
