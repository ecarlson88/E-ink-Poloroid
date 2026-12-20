# The case in SolidCraft (Super Mini, acrylic front)

A native, parametric SolidCraft design built by script (`build_case.py`) with solidcraft-cli 0.61. Every
size is a named parameter; derived sizes are expressions. Measured sizes say so in their comments;
the rest come from datasheets (`docs/case-dimensions.md`) or are marked EST. The parameter names
`Xiao*` are kept from the XIAO case: here they are the Super Mini's.

| File | What |
|---|---|
| `tray_acrylic_supermini.stl` | **Print:** the tray (back on the bed) |
| `chin_strip_acrylic_supermini.stl` | **Print:** the chin strip (flat) |
| `magnet_case_acrylic_supermini.solidcraft` | Open in SolidCraft: editable history and parameters |
| `magnet_case_acrylic_supermini.step` | All bodies, fixed solids (tray, strip, sheet and the fit-check parts) |
| `magnet_case_acrylic_supermini.json` | The SolidCraft script `build_case.py` writes |
| `acrylic_sheet.svg` | Sheet and mask window, seen from the back; `../acrylic_template.py` makes the PDF from it |
| `front_sheet_acrylic.stl` | The acrylic sheet (for fit checks; it is hand-cut, not printed) |
| `check_acrylic_stack.py` | The checks (sizes, stack, fit, flap, grooves, probes, interference) |
| `render_acrylic_supermini_*.png` | Renders: `inside` (front, sheet hidden, panel ghosted, board red, adapter green), `back`, `chin`, `flap`, `flap_back`, `grooves`, `pad` (the chip pad and stop posts, board see-through) |

**Build and check** (from this folder):

    python3 build_case.py
    solidcraft-cli run magnet_case_acrylic_supermini.json --save magnet_case_acrylic_supermini.solidcraft --out magnet_case_acrylic_supermini.step
    CLI=~/.cache/solidcraft/cli/0.61.0/solidcraft-cli python3 check_acrylic_stack.py

STLs: add `file.export_stl` steps (`{"path": "tray_acrylic_supermini.stl", "bodies": ["Tray"]}`, the same
for `ChinStrip`) to a copy of the JSON and run it. **Installing the CLI** (any Linux or Mac with Python):
`pip install "solidcraft==0.61.0"`, then run `solidcraft` once: it downloads `solidcraft-cli` to
`~/.cache/solidcraft/cli/0.61.0/`.

## The case

Coordinates: x right and y up seen from the front, z from the back face (on the fridge) forward.

- **Front:** a 1 mm clear acrylic sheet over the whole front (`SheetT`), **64.0 x 95.29**, square corners,
  glass-ready: flat, no holes. Its border is painted on the back (modelled as `MaskT` 0.1; paint is
  thinner, which only adds clearance), leaving a 3:4 window **50.6 x 67.47**, 6.70 from each side and
  4.55 from the top. Cutting and paint-mask template: `../acrylic_template.pdf`.
- **Bond stack:** the paint and the tape lie on the rim, so the rim and the chin strip stop
  `MaskT + TapeT` (0.1 + 0.15) below the sheet (`BondZ` 5.90) and the case is **7.15** with the tape.
  Tape (Erik): **3M 9448A**, 0.15 (`TapeT`); cut 1 to 1.2 strips for the rim from the 10 mm roll on its
  liner, full width on the chin strip. Check the printed rim is flat with a straightedge first.
- **Lip:** the sheet drops into a pocket: a 0.8 lip (`SheetLip`) flush with its face, 0.15 fit gap
  (`SheetGap`) all round; outer corners R 0.8 (`CornerR`). Print a test corner to check the fit.
- **Width and chin (Erik):** `SideExtra` 1.5 per side; round the panel the cavity is the panel's width
  plus clearance (thicker side walls), in the chin it is the full width, up to `ChinBoxTop` (25.3).
  The panel's bottom edge is 9.1 from the case's bottom (`PanelY`).
- **Tray:** one FDM print, back on the bed. Walls 2.15 (`Wall` = 1.2 rim + gap + lip), bottom 1.5
  (`ChinWall`; Erik: 1.0 printed poorly by the USB-C), back 1.0. No overhangs (pockets and grooves open upward); not yet checked in a slicer.
- **Chin strip:** a separate flat part, 47.95 x 7.9 x 0.8 (`LedgeT`), glued (CA) onto a step cut into the
  bottom and left walls out to the lip (Erik, 2026-12-19: the strip alone carries the sheet in the chin, with
  more area to glue; 0.1 fit gap), from the left wall to 1.0 short of the USB-C notch (`StripEnd`; Erik:
  the wall left between the step and the notch had been a 0.1 fin). Left of
  the cable fold its top edge is 0.3 below the panel (`StopY`), so it stops the panel's bottom edge;
  under the fold and the board it is lower (`LedgeTop`). A hole clears the inductor.
- **Adapter (DESPI-E01, header removed):** flat along the bottom, 1.8 up and 2.45 in from the left edge,
  parts facing the **front**, ribbon connector at its right end. Its 5 x 5 x 3.7 inductor (1.7 from the
  long edge, 7.5 from the header end, Erik measured) sits below the panel, 0.2 behind the paint
  (`IndClear`). The board lies in a 0.45 pocket in the back wall (`AdPocket`; 0.55 of wall under it).
- **Cable fold:** 2.5 under the panel (`Fold`; Erik: 2 was snug), where the chin strip is low; the
  ribbon folds back between the adapter and the Super Mini.
- **Foam ribs (Erik):** two cross ribs, 3 wide, from the back wall, each topped with a 3 mm strip of
  **1 mm foam tape** (`FoamT`) that presses the panel onto the sheet; rib tops are sized to the measured
  0.9 panel (`PanelTMeas`), so the foam is squeezed 0.3. The lower rib runs just above the adapter
  (`RibLowY` 25.3) from right of the left discs to the adapter's end; the upper rib (`RibHiY` 44.6) leaves
  the **MPU bay** between them, 16.3 tall (`MpuW` 15.7 + 2 x 0.3). The MPU board is not modelled yet.
- **Battery:** 51.5 x 34 x 3.3 (`FitBattery`, Erik measured), centred at the top on the back wall, with
  foam on its front (two layers of 1 mm on the 2.8 pouch; none on the 3.3 protection-board end).
- **Magnets:** six 8 mm discs (0.6 thick), glued into pockets flush with the inside of the back wall
  (`BackWall` = 0.4 skin + 0.6 disc), 8.65 in from each side, in rows 30.3, 59.2 and 88.2 from the
  bottom. Same pole facing out on all six. The 0.4 skin is two FDM layers: print a test patch first.
- **Fit-check bodies** (in the STEP, not printed): `FitAdapter`, `FitPanel`, `FitBattery`, `FitMcu`.

## The Super Mini

HW-747 V0.0.2, measured by Erik (2026-12-16).

- **Board:** 23.5 long (`XiaoW`), 18 wide (`XiaoH`), 1.2 thick (`McuPcbT`); 25 to the USB-C face, so the
  USB-C overhangs 1.5 (`UsbOver`) and its face sits **0.3 inside the case's bottom edge** (board end 1.8 up,
  on the bottom stops in front of the 1.5 wall; Erik: a thicker wall, the USB-C recessed to suit). 4.4 at the USB-C, board included (`XiaoT`; taken as all on the parts side);
  board + antenna, its tallest other part, 2.2 (`XiaoBodyT`). USB-C shell 7.3 long (`UsbLen`), 8.8 wide
  (`UsbW`, measured); its notch leaves 0.2 each side (`UsbClear`; Erik: 0.1 narrower than 0.3). **Mounting A:** upright at the right, parts and buttons facing the back; `XiaoGap` 0.65
  between its underside and the panel's back.
- **Thickness:** 7.15 holds; the USB-C (4.4) sets it exactly (its back flush with the back face).
  `InnerD` never goes below 7.15 overall; a taller board or USB-C grows the case and the 7.15 check fails.
- **Buttons:** 3.0 tall with the board (`BtnT` 1.8), centred 7.8 from the USB-C end and 4.5 from each long
  edge. **RST is on the 5V/GND edge**, against the side wall, under the flap; BOOT is on the TX edge.
  If they stood taller than 2.2 above the board a recess would be cut over them (`BtnRecess`, built only
  when needed).
- **Pin rows (Erik's photos):** from the case's front, USB-C down, the row facing the adapter reads TX, RX,
  1 … 7 upward; the row against the side wall reads 5V, GND, 3V3, 13 … 8. Pin map and wiring:
  `firmware/bench/README.md`.
- **Underside parts (about 0.5 tall):** a group by the B+/B− pads, below the panel (place EST from Erik's
  photo), and two parts 8 to 10 from the board's USB-C end (Erik measured), behind the panel
  (`UnderT`, `UnderA*`, `UnderB*`, in `FitMcu`): 0.15 to the model's 1.0 panel (0.25 to the real 0.9).
  Solder joints on the underside behind the panel must stay as low: flush-cut.
- **Reset flap (Erik), in place of a pinhole:** a U slot (`SlotW` 0.4; Erik 2026-12-19: a 0.2 nozzle if a 0.4 one fuses it) through the back wall frees a tab
  (`TabW` 4 wide, the full 1.0 wall) hinged `TabHinge` 8.5 above the reset button; the slots end square at the hinge
  (Erik, 2026-12-18: the round reliefs were too fine a detail to print). Its free end is a half circle 1.2 above the
  top of the USB-C notch (7.9 up), leaving a 0.8 wall between the notch and the slot round the tip (Erik, 2026-12-19:
  no cut into the notch). The tip sits 0.5 below the button's centre, so the 0.1 nub (`NubH`, `NubW` 1.2 square, centred
  `NubY` 0.3 above the button) presses the upper 1.1 of the 1.6 plunger; it stops 0.3 short of it (`NubGap`), so the flush tab never presses it on
  the fridge. Press the tab (magnet off the fridge): about 2-3 N to flex it, plus the button's own. PLA
  flexes enough for the few presses it gets; PETG lasts longer.
- **USB-C notch skin (Erik, 2026-12-20):** the corner piece between the notch and the side wall peeled up
  while printing (cold garage), so a 0.1 skin (`UsbSkinT`, body `UsbSkin`) fills the notch's footprint on the
  bed, wall to wall and up to the notch's top, tying that piece to the rest. It is in the tray STL; cut it away
  with a knife before the board goes in. The fit checks see the case as assembled (the skin's overlap with the
  USB-C is the one interference allowed). If the slicer's first layer is thicker than 0.1 the skin may vanish
  from the slice: check the preview, or set `UsbSkinT` to the first layer's height.
- **Wire grooves (Erik):** the wires reach the pins from the parts side (about 2.2 of room to the back
  wall), so the back wall is thinned along both pin rows, as deep as the adapter's pocket (`GrooveD` =
  `AdPocket`, 0.45; 0.55 of wall left): along the adapter-side row from below pin 1 to the board's top,
  1 past the hole centres (`PinRow` 1.38 EST) and 1 beyond the board's edge; and at the wall-side row's
  top end (pins 9 and 8), stopping 1.2 above the flap's slot ends so the tab keeps the full wall.
- **Wire route:** the adapter's wires leave its pads toward its middle, over the strip with the pad labels
  (about 5 wide beside the inductor), up the adapter's header end and straight along the 3.5 channel
  between the adapter's top edge (21.8) and the lower rib (25.3), behind the panel (4 of depth), to the
  board's top end and down its adapter-side row. Across the adapter's face they would meet the inductor,
  the ribbon connector and the ribbon's fold; below it is the chin wall. The MPU's SCL, SDA and INT reach the
  wall-side row's top end across the board's parts side; its VCC and GND go to the battery's leads at the top
  (it has its own regulator). The adapter's GND also goes to the battery's − lead; its 3V3 runs with the six along
  the channel and then down the wall-side row from pin 8 to the 3V3 pin, beside the flap's slot (Erik, 2026-12-20),
  the one wire past the flap.
- **Chip pad and stop posts (Erik, 2026-12-18):** the first print let the board drop onto its buttons
  (nothing held it at its drawn height), so the USB-C stood about 0.4 proud of the back and the reset
  button sat on the flap's nub. Now the board's ESP chip rests on a 4.2 mm round pad (`PadD`) on the
  back wall, 1.3 tall (`PadTopZ` = `McuFront` - `ChipBoardT`; `ChipBoardT` 2.1, board + chip, Erik
  measured), which holds it with the USB-C flush and the buttons 0.4 clear of the wall. The pad is moved
  1.1 (`PadShift`) from the chip's centre toward the TX side, onto solid wall beside the flap (0.4 from
  its slot), and stays 0.53 inside the 6.5 chip's outline (`ChipFromEnd` 15, measured). 4.2 is the
  largest round pad that keeps 0.4 of wall to the slot. Two posts
  0.1 past the board's top end (`StopY0`, `StopGap`) stop it when a plug is pushed in: one at the TX corner (2.9 x 2),
  one from the wall step at the 5V/GND corner (3.45 x 1.2; the thicker side wall comes down to its face, up
  to the rim, so the post shows no low ledge past it, Erik; kept 0.59 from the lower-right disc pocket),
  both clear of the antenna, with their tops 0.3 behind the panel (`StopTopZ`), so they catch the board's
  whole edge even if it moves forward. The wires cross the board's top end between them. Two bottom
  stops (Erik, 2026-12-19: snug), one each side of the USB-C notch, fill the 0.5 between the board's
  end and the bottom wall (`BotStopY1` = `XiaoY`), so the board has 0.1 of travel along its length and
  the USB-C face stays 0.3 inside the edge when it is pulled down.
- **Antenna caution:** the Super Mini's antenna is at its top end, about 1.5 below the lower-right disc
  and 1 mm from the steel door. Run the RSSI test (`firmware/rssi`) with the board in place on the
  fridge before printing; moving that disc up is one parameter (`DiscLowYR`).

## Checks

`check_acrylic_stack.py` (91 checks, all pass): overall 7.15, sheet and lip, chin strip (out to the lip, no tray rim beside it), case size, the
adapter pocket's skin, the inductor below the panel and behind the paint, the cable fold room, the
USB-C inside the back face and 0 to 0.5 inside the bottom edge, the bottom wall, the MPU strip, the panel at 9.1, the
underside parts' room, the back wall behind the buttons, tape, rib tops, the flap (free end into the
notch, hinge distance, button position, nub gap, square slot ends), the grooves (depth, skin, clear of the
hinge), the chip pad (height, inside the chip, on solid wall) and the stop posts (top, catch, clear of the
antenna and the disc), point probes (ribs, flap slot and tab, nub, grooves and their floors) and **0 interferences**
between the tray, strip, sheet, adapter, panel, battery and board. Most checks were shown to fail on a
broken build when it was added (see `docs/ledger.md`).

## Changing sizes

In SolidCraft, change a value in the **Parameters** panel; derived sizes follow. Then run the checks.
SolidCraft picks fillet edges by a point (plain numbers from the default values) and then keeps them by
geometry; a change that moves the outline a long way may need `build_case.py` rerun. The rectangle and
circle commands take only plain numbers, so outlines are drawn as lines with expression points.
Rendering here uses the CPU fallback (no GPU), which still gives usable pictures.

Older cases and their notes: `archive/case/solidcraft/`.
