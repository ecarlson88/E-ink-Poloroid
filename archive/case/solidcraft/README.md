# Archived SolidCraft cases

> Archived 2026-12-16 (Erik): the case to build is the Super Mini case in `case/solidcraft/`. This is the
> old `case/solidcraft/README.md`, kept as it was. Its files are here: `layout_v1/` (the bars and discs
> versions), `xiao_acrylic/` (the XIAO acrylic case), and `build_case_all_variants.py`, the script that
> built every variant (`python3 build_case_all_variants.py [discs | acrylic | acrylic supermini]`; it
> writes its output next to itself). The Super Mini section below describes the case as it was on that day;
> `case/solidcraft/README.md` is current.

A native, parametric SolidCraft design of layout v1 (`../layout_v1.png`), built by script
with SolidCraft 0.22.0's command-line tool. Unmeasured: every size comes from the
datasheets (`docs/case-dimensions.md`).

The **acrylic-front case** below is the one to build (Erik). The compact case (printed front
frame, XIAO mounting B, 64.6 x 96.5 x 6.85) was dropped: it put the adapter behind the panel at a
guessed 3 mm, and the real board is 5.3 at its inductor. Its files are in git history. Layout v1 is
kept further down for reference.

## Acrylic-front version (the case to build; mounting A)

`magnet_case_acrylic.*`, with `tray_acrylic.stl`, `chin_strip_acrylic.stl`, `front_sheet_acrylic.stl` (for fit checks only) and
`acrylic_sheet.svg`. **Discs only** (Erik's 8 mm discs; no bar version of this case).
**65.9 x 97.19 x 7.15**, laid out round the real DESPI-E01 adapter. Layout: `../layout_acrylic_chin.png`
(the earlier 62.9 x 95.7 layout, `../layout_acrylic.png`, is kept for comparison). Build: `python3 build_case.py acrylic`.
Spec: `docs/superpowers/specs/2026-11-22-acrylic-front-case-design.md` (written for the earlier layout).

- **Front:** a 1 mm clear acrylic sheet over the whole front (`SheetT`), **64.0 x 95.29**, square corners,
  glass-ready: flat, no holes or pockets. Its border is painted on the back (modelled as `MaskT` 0.1;
  paint is thinner, which only adds clearance), leaving the same 3:4 window as before
  (**50.6 x 67.47**, 6.70 from each side and 4.55 from the top). Cutting and paint-mask template:
  `../acrylic_template.pdf` (from `acrylic_sheet.svg`; red is the sheet, blue the window, drawn **seen from the back**).
- **Wider and taller than the first layout (Erik):** `SideExtra` 1.5 per side, as a wider sheet; round the
  panel the cavity is unchanged (thicker side walls), and in the chin it is the full width, up to
  `ChinBoxTop` (wiring room). `ChinExtra` 1.5: the panel's bottom edge is 9.1 from the case's bottom (was 7.6).
  The picture is unchanged.
- **Bond stack:** the paint and the tape lie on the rim, so the rim and the chin strip stop
  `MaskT + TapeT` (0.1 + 0.15) below the sheet (`BondZ` 5.90) and the case is still **7.15** with the tape.
  Tape (Erik): **3M 9448A**, 0.15 thick (`TapeT`); cut 1 to 1.2 strips for the rim from the 10 mm roll
  on its liner, full width on the chin strip. Check the printed rim is flat with a straightedge first:
  thin tape does not fill gaps.
- **Lip:** the sheet drops into a pocket: a 0.8 lip (`SheetLip`) flush with its face, 0.15 fit gap
  (`SheetGap`) all round; the case's outer corners are R 0.8 (`CornerR`), the pocket square.
  Print a test corner to check the fit.
- **Adapter (DESPI-E01, header removed):** flat along the bottom, 1.3 up and 2.45 in from the left
  edge, parts facing the **front**, connector on the right toward the XIAO. Its 5 x 5 x 3.7 inductor
  (1.7 from the long edge, 7.5 from the header end, both measured by Erik) sits wholly below the panel,
  0.2 behind the paint (`IndClear`). The board lies in a 0.45 pocket in the back wall (`AdPocket`;
  0.55 of wall left under it). The connector is 0.9 from the panel's back. `FitAdapter` (board and
  inductor), `FitPanel`, `FitBattery` and `FitAntenna` (on its 2 mm foam, `AntFoamT`) are fit-check bodies
  only, not printed.
- **Ribbon and wires:** 8.2 between the adapter and the XIAO for the panel ribbon's fold back and
  curl into the connector (Erik's test fit), and for the wires from the header pads.
- **Foam ribs (Erik):** two cross ribs, 3 wide, from the back wall, each topped with a 3 mm strip of
  **1 mm foam tape** (`FoamT`) that presses the panel forward onto the sheet. Rib tops are sized to the
  **measured** 0.9 panel (`PanelTMeas`; `PanelT` stays 1.0 so the case stays 7.15), so the foam is squeezed
  0.3 (`FoamSquash`). The lower rib runs just above the adapter and the XIAO (`RibLowY`), from right of the
  left discs to the adapter's end (`RibLowX0`..`RibLowX1`); the adapter wires come up left of it and run
  above it. The upper rib runs just above the antenna (`RibHiY`), between the left and right discs; the
  battery wires and the antenna cable pass right of it. The battery (`FitBattery`, 51.5 x 34 x 3.3 measured)
  supports the top: it sits on the back wall with foam on its front (two layers of 1 mm on the pouch, which
  is 2.8; none on the 3.3 protection-board end, which stays 0.85 clear of the panel).
- **Cable fold room:** 2.5 under the panel (`Fold`; Erik: 2 was snug), where the chin strip is low.
- **Tray:** one FDM print, back on the bed. Outer walls 2.15 (`Wall` = 1.2 rim + gap + lip), bottom
  1.0 (`ChinWall`), back 1.0. No cross ribs (the adapter lies where the left one was). The rim and the
  chin strip carry the sheet. The changes add no overhangs (the adapter pocket opens upward, and the
  plunger slot is gone), but this has not been rechecked in a slicer.
- **Chin strip (`chin_strip_acrylic.stl`):** a separate flat part, 47.95 x 8.1 x 0.8 (`LedgeT`),
  printed flat, glued (CA) onto a 0.4 step (`StripStep`, 0.1 fit gap) in the bottom and left walls,
  from the left wall to the USB-C notch. Left of the cable fold its top edge is 0.3 below the panel
  (`StopY`), so it stops the panel's bottom edge; under the fold and the XIAO it is lower (`LedgeTop`).
  It has a hole for the inductor (0.3 clearance).
- **XIAO, mounting A:** upright at the right, parts and buttons facing the back, `XiaoGap` 0.65.
  The USB-C sits in a notch through the back and bottom walls, flush with the bottom edge.
- **Setup (Erik):** no edge button; the reset double press through the **rear pinhole**
  (`PinX`/`PinY`, 1.2) over the XIAO's button nearer the right edge (mounting A mirrors the buttons:
  check which one is reset on the real board).
- **Antenna:** Seeed's stock FPC antenna behind the middle of the panel on foam (not modelled; see
  `../layout_acrylic_chin.py`; the foam thickness waits on the RSSI test, `firmware/rssi/`).
- **Magnets:** six 8 mm discs (0.6 thick), glued into pockets flush with the inside of the back wall
  (`BackWall` = 0.4 skin + 0.6 disc), 8.65 in from each side, in rows 27.8, 58.0 and 88.2 from the
  bottom, clear of the adapter pocket and the XIAO. Same pole facing out on all six.
- **Checked** with solidcraft-cli 0.61 (the other versions were built with 0.22): it builds;
  `check_acrylic_stack.py` passes (case 65.90 x 97.19 x 7.15, sheet 64.0 wide, lip flush, rim 5.90, tape 0.15,
  0.55 skin under the adapter pocket, the inductor below the panel and 0.2 behind the paint, and
  0 interferences between the tray, strip, sheet, adapter, panel, battery and antenna; both ribs are
  probed just under and over their tops). A build with the pocket removed
  makes the check report the sheet touching the adapter, so the interference check does catch it.
  `verify.py` (face counts under parameter changes) was not re-run. Not opened in the desktop app.
- **Assembly:** glue the strip onto its step; 3M 9448A on the rim and the strip, then drop the
  sheet into the lip; paint the back of the sheet first; foam pads behind the panel; no acetic-cure silicone near the panel. The 0.4 skin over each magnet is two FDM layers:
  print a test patch first.
- **Renders:** `render_acrylic_inside.png` (front view, sheet hidden, panel ghosted, adapter green),
  `render_acrylic_back.png`, `render_acrylic_edge.png` (bottom edge: USB-C notch),
  `render_acrylic_chin.png` (from above, sheet and panel hidden: adapter, chin strip, ribs, discs; the faint
  outlines are the battery and antenna).
- **Unmeasured:** datasheet sizes as for the other versions; the connector's depth along the board (6 EST); the ribbon fold.

## Super Mini variant (stand-in board, 2026-12-15)

`magnet_case_acrylic_supermini.*`, `tray_acrylic_supermini.stl`, `chin_strip_acrylic_supermini.stl`. Build:
`python3 build_case.py acrylic supermini`; check: `python3 check_acrylic_stack.py magnet_case_acrylic_supermini.json`.
The same case as above (65.9 x 97.19 x 7.15; **the sheet and its template are unchanged**) with the
ESP32-S3 Super Mini in the XIAO's place and orientation (mounting A: parts and buttons toward the back,
USB-C at the bottom edge, a flexing reset tab in the back over the reset button). The XIAO case still builds unchanged (with its pinhole).

- **Measured by Erik (2026-12-16, HW-747 V0.0.2 board):** board 23.5 long (`XiaoW`), 18 wide (`XiaoH`),
  1.2 thick (`McuPcbT`); 25 to the USB-C face, so the USB-C overhangs 1.5 (`UsbOver`) and its face is
  flush with the case's bottom edge (board end 1.5 up, clear of the 1.2 wall); 4.4 at the USB-C, board
  included (`XiaoT`; assumed all on the parts side, as the photos show); buttons 3.0 tall with the board
  (`BtnT` 1.8), centred 7.8 from the USB-C end and 4.5 from each long edge. **RST is on the 5V/GND edge**,
  the one against the side wall in mounting A, which is where the flap is; BOOT is on the TX edge.
- **Pin columns (Erik's photos):** seen from the case's front (USB-C down), the column facing the adapter
  reads TX, RX, 1, 2 ... 7 from the bottom up; the column against the side wall reads 5V, GND, 3V3, 13 ... 8.
- **Underside parts (Erik: about 0.5 tall):** a group by the B+/B− pads, below the panel (place EST from his
  photo), and two parts by the back's pads 47/48, 8 to 10 from the board's USB-C end (Erik measured), behind the panel (`UnderT`, `UnderA*`, `UnderB*`,
  modelled in `FitMcu`). They leave 0.15 to the model's 1.0 panel (0.25 to the real 0.9 one); the check
  wants 0.1 or more. Solder joints on the underside behind the panel must stay as low (flush-cut).
- **USB-C shell** 7.3 long, face to back end (`UsbLen`, Erik): the notch and the flap's free end end 7.6 up;
  the reset button sits 1.7 in from the flap's tip. The panel stays at 9.1.
- **Board + antenna** (its tallest part other than the buttons and USB-C) 2.2 (`XiaoBodyT`, Erik).
- **Still estimated:** USB-C 8.94 wide (`UsbW`).
- **Thickness:** 7.15 holds; the USB-C (4.4) now sets it exactly (its back flush with the back face).
- **Reset flap in place of the pinhole (Erik):** a U slot (`SlotW` 0.6) through the back wall frees a tab
  (`TabW` 5 wide, the full 1.0 wall) hinged `TabHinge` 8.5 above the reset button, with round reliefs
  (`ReliefD` 1.2) at the slots' hinge ends to spread the bending stress. **U-shaped (Erik):** its free end is
  a half circle (radius `TabW` / 2) whose lowest point is the top of the USB-C notch, which the slot opens
  into (Erik: no thin wall between them); the slot follows the round end, so the wall beside the notch keeps
  the corners a square end would cut. Left of the tip, where the curved slot meets the notch's flat top, a
  small pointed wedge of wall remains (attached to the wall beside it). The tab is about 11 long and the
  button 2.5 in from its free end, near the half circle's centre. A nub (`NubW` 1.5 square) on its inside sits `NubGap` 0.3 above the
  button, so the flush tab never presses it on the fridge. Press the tab (magnet off the fridge): about 2-3 N
  to flex it, plus the button's own. When the button stands within 0.4 of the wall there is no nub (`NubH`
  under 0.1) and the flat tab presses it; within 0.2, the button recess takes over. Checked with the
  detailed S3 model's, the generic model's and the C3's button sizes and positions: the gap at rest is 0.27
  to 0.39 with no nub, and 0.3 above a nub. PLA flexes enough for the few presses it gets; PETG lasts longer.
  Renders: `render_acrylic_supermini_flap.png` (inside, board ghosted), `render_acrylic_supermini_flap_back.png`.
- **Panel position kept:** `PanelY` stays 9.1 (the XIAO case's), so the sheet and template are unchanged
  whatever the Super Mini's USB-C length; it rises only if the USB-C needs it.
- **MPU bay (Erik):** the MPU board lies in the middle, between the two foam ribs. The upper rib sits
  `MpuW` (15.7, measured) + 2 x 0.3 above the lower one (`RibHiY`), so the strip between them is 16.3.
  The MPU itself is not modelled yet (waits for Erik's placement).
- **The board is modelled** (`FitMcu`: board, USB-C, both buttons, underside parts), so the interference check covers it.
- **Wire grooves (Erik):** the wires reach the pins from the board's parts side (about 2.2 of room to the
  back wall there), so the back wall is thinned along both pin rows, as deep as the adapter's pocket
  (`GrooveD` = `AdPocket`, 0.45; 0.55 of wall left): along the adapter-side row from below pin 1 to the
  board's top end, 1 past the hole centres (`PinRow` 1.38 EST) and 1 beyond the board's edge, where the
  adapter's wires arrive; and at the wall-side row's top end (pins 9 and 8, where the MPU's wires arrive across
  the board), stopping 0.6 above the flap's hinge reliefs so the tab keeps the full wall. Render:
  `render_acrylic_supermini_grooves.png` (board ghosted).
- **Wire route:** the adapter's wires leave its pads toward its middle, over the strip with the pad labels
  (about 5 wide beside the inductor), up the adapter's header end and straight along the 3.5 channel between
  the adapter's top edge (21.8) and the lower rib (25.3), behind the panel (4 of depth), to the board's top
  end and down its adapter-side row. Across the adapter's face they would meet the inductor and the
  ribbon connector, and the ribbon's fold beyond it; below it is the chin wall.
- **Buttons:** with the estimates they clear the back wall. If they stand taller than 2.2 above the
  board, a recess is cut in the back wall over them (`BtnRecess`, built only when needed); beyond 2.8 it
  would leave under 0.4 of wall and the check fails (a decision for Erik: a hole there, or a thicker back).
- **Thickness:** `InnerD` never goes below the XIAO case's, so the case stays 7.15 unless the Super Mini
  needs more; then it grows and the 7.15 check fails. A thicker board, USB-C or parts behind the
  panel are what would do that (a 3.8 board-and-parts height makes it 7.85).
- **No stock antenna** (it is on the board): `FitAntenna` is gone. The chin strip ends 0.1 earlier (the board is 0.2 wider).
- **Antenna caution:** the Super Mini's antenna is at its top end, about 1.5 below the lower-right
  magnet disc and 1 mm from the steel door. Run the RSSI test (`firmware/rssi`) with the board in
  place on the fridge before printing; moving that disc up is one parameter (`DiscLowYR`).
- **Checked** with solidcraft-cli 0.61: all checks pass, 0 interferences (rebuilt with Erik's measurements; the
  underside-parts check fails, with an overlap, at 0.7 tall). The new checks were shown to fail on a
  build without the board, with 3.6 tall buttons and no recess, with a 3.8 board-and-parts height, and with
  the USB-C face flush (the board's end then touches the bottom wall); the MPU strip and panel-position
  checks failed on the build before the rib moved.
- **Renders:** `render_acrylic_supermini_inside.png` (from the front, sheet hidden, panel ghosted, Super
  Mini red, adapter green), `render_acrylic_supermini_back.png`, `render_acrylic_supermini_chin.png`.
- Not drawn in 2D (`layout_acrylic_chin.py` is still the XIAO's).

**Installing the CLI** (any Linux or Mac with Python): `pip install "solidcraft==0.61.0"`, then run
`solidcraft` once: it downloads `solidcraft-cli` 0.61.0 to `~/.cache/solidcraft/cli/0.61.0/`. Point the
checks at it with `CLI=~/.cache/solidcraft/cli/0.61.0/solidcraft-cli`.

## Layout v1 (full screen)

Two magnet options, same everything else:

- **Bars** (`magnet_case.*`, `back_shell.stl`): 12 x 8x3x1 bars on raised pads along the side walls.
- **Discs** (`magnet_case_discs.*`, `back_shell_discs.stl`): 6 of Erik's own 8 mm discs, measured
  0.6 thick, in pockets flush with the inside of the back wall (`BackWall = MagSkin + MagT`),
  so nothing stands proud inside and they sit at the top corners (behind the battery), at
  mid-height and just above the chin. A thicker disc thickens the back wall to match: 0.8 mm
  discs make the case 7.05.

`front_frame.stl` is the same for both.

| File | What |
|---|---|
| `magnet_case.solidcraft` | **Open this in SolidCraft.** Editable history: 17 sketches and features, 63 named parameters |
| `magnet_case.step` | Both bodies, for Fusion or anything else (fixed solids, no history) |
| `back_shell.stl`, `front_frame.stl` | Print files, one per part |
| `magnet_case.json` | The SolidCraft script that builds the design |
| `build_case.py` | Writes `magnet_case.json` (or `magnet_case_discs.json` with `discs`); the parameter list with comments lives here |
| `render_front.png`, `render_back.png`, `render_inside.png`, `render_inside_discs.png`, `render_detail.png` | Renders from the SolidCraft CLI (inside: front frame hidden; detail: window chamfer and edge fillets) |

## Two parts

- **BackShell**: an open tray, 64.6 x 110.8 x 5.85. Inside it:
  - 12 pockets for 8 x 3 x 1 magnet bars, six upright along each side wall, from above
    the chin to below the top corners, opened from the inside, leaving a 0.4 mm skin to
    the fridge;
  - a 1.2 mm pinhole over one of the XIAO's buttons;
  - a notch through the back and the right side for the USB-C receptacle, its face flush with the outside;
  - two cross ribs (1.2 thick, `RibT`) from the back wall up to the frame, just below the
    panel's bottom edge, either side of a 30 mm centre gap (`RibGap`) for the panel cable's
    fold and the wires. They support the frame across its middle (a second glue line),
    stop the panel's bottom edge and stiffen the shell. They stop 0.15 mm short of the
    frame's lip at each end.
- **FrontFrame**: a 1.0 mm plate with the window (active area minus 0.5 mm per side) and a
  0.6 mm locating lip that drops inside the shell walls with 0.15 mm clearance.
- **Edge finishing** (`render_detail.png`):
  - 0.45 mm fillet on the front face's outer edge (`FrontR`). SolidCraft 0.22 refuses more
    than ~0.5 on the 1 mm frame ("not supported yet").
  - 0.8 mm fillet on the back face's outer edge (`BackR`).
  - 0.3 mm on both edges of the frame/shell seam (`SeamR`), leaving a small groove that
    hides the glue line.
  - A 0.6 mm x 45 degree chamfer around the window on the front face only (`WinChamfer`),
    so the panel side of the window, and the masking, are unchanged.
  - The USB-C notch and pinhole edges are left sharp.

Overall 64.6 x 110.8 x 6.6 (with Erik's measured XIAO: 2.8 without the USB-C, 4.4 with it, and 0.75 mm under it for clearance plus joints, `XiaoGap`).

## Changing sizes

In SolidCraft, open the **Parameters** panel and change a value. The derived sizes
(`CaseW`, `ChinH`, `InnerD`, window, XIAO, pinhole and magnet positions) are expressions
and rebuild with it. Checked here: changing MagL, MagW, XiaoBodyT and AAW together rebuilt every feature without
errors (an earlier check with the disc magnets changed six values at once). With a 2 mm XIAO the case drops to 6.6
mm, because the panel and battery then set the depth.

Check that the parts don't overlap after a change: run `inspect.interference` (SolidCraft's
Inspect menu, or `solidcraft-cli run` with `[{"command": "inspect.interference", "params": {}}]`).
Both versions report 0. It caught the first rib version running into the frame's lip.

One limit: the magnet boss height is `MagSkin + MagT - BackWall`. If the magnets are
thinner than `BackWall - MagSkin` (0.6 mm), that height is zero or negative and the
`Bosses` feature fails. Thin the back wall or drop the boss in that case. The number of bars
per side (`MAG_ROWS`, 6) is set in `build_case.py`; their spacing follows the parameters.

Rebuild from the script (after editing `build_case.py`):

    python3 build_case.py
    solidcraft-cli run magnet_case.json --save magnet_case.solidcraft --out magnet_case.step

## Not in v0 yet

- **Holding the panel against the frame:** nothing yet. It needs ribs or foam from the back.
- **How the two parts stay together:** only the lip locates them, so they need glue, clips
  or screws.
- **Inside the case:**
  - a guide tube for the pinhole;
  - a pocket for the antenna;
  - cable routing;
  - fillets on the outer edges.
- **Not opened in the SolidCraft desktop app:** this container has no screen. The design
  was built, rebuilt with changed parameters, exported and rendered by `solidcraft-cli`.

## What SolidCraft 0.22 was like for this

- **Edges are picked by a point** (plain numbers, no expressions), then **kept by
  geometry.** The fillets and chamfer survived parameter changes that moved their edges:
  XiaoBodyT, SideFrame, CornerR and the active area changed together, every feature
  rebuilt, the face counts were unchanged and there were no interferences.
- **`tangent_chain` was silently ignored** on fillets, so each rounded outline is listed
  edge by edge (4 lines + 4 arcs, computed in `build_case.py`).

- **Scripting works well.** `solidcraft-cli commands` documents every command's parameters,
  and its error messages point at the exact step and field.
- **Parameter expressions** (including `max()`) work in parameters, sketch-plane offsets,
  line points, dimensions and extrude distances.
- **Not every command takes an expression.** The rectangle and circle commands take
  only plain numbers, so outlines are drawn as lines with expression points and then
  rounded with `sketch.fillet`. Circles take a dimension tied to a parameter.
- **Running with `--in design.solidcraft`** left a `.bak` next to the design. The design's
  parameters were unchanged.
- **Rendering here used the CPU fallback** (no GPU), which still gives usable pictures.
