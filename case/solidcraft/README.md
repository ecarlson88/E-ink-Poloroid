# Case v0 in SolidCraft

A native, parametric SolidCraft design of layout v1 (`../layout_v1.png`), built by script
with SolidCraft 0.22.0's command-line tool. Unmeasured: every size comes from the
datasheets (`docs/case-dimensions.md`).

## Compact version, 3:4 picture (Erik's choice, mounting B)

`magnet_case_compact.*` (bars) and `magnet_case_compact_discs.*` (discs), with `back_shell_compact.stl`,
`back_shell_compact_discs.stl` and `front_frame_compact.stl`. **64.6 x 96.5 x 6.85** (14.3 mm shorter
than v1). Layout: `../layout_compact.png`. Build: `python3 build_case.py compact [discs]`.

- **Picture:** the window is 50.6 x 67.5 (3:4, `PicRatio` = 4/3, a parameter with no unit:
  1 = square, ~1.5 = full screen) at the top of the panel. The frame covers the bottom
  ~9 mm of the screen, so the chin (bottom edge to picture) is 22.7 mm, 24% of the
  height. A real Polaroid's is ~21%.
- **XIAO:** stands upright at the right, 14.9 mm of it behind the bottom of the panel,
  **flipped so its parts face the front**. Its pads face the back with 0.75 mm (`XiaoGap`)
  for clearance and wire joints.
- **USB-C:** points down, its face flush with the bottom edge. It goes through an opening
  in the bottom wall (the back stays closed) and 0.3 mm into a pocket under the front
  frame, 0.6 of frame left over it; the frame's lip is notched there.
- **Pinhole:** 1.2 mm, through the front of the chin over a XIAO button (`PinX`/`PinY`;
  check which one is reset).
- **Inside:** only the left cross rib; the XIAO takes the right one's place. Bars: six
  on the left, five on the right above the XIAO (`MagBottomR`). Discs: the lower right
  one moves above the XIAO (`DiscLowYR`).
- **Checked:** both build, 0 interferences, and changing PicRatio, XiaoGap and CornerR
  together rebuilt every feature with face counts unchanged.
- **Renders:** `render_compact_front.png`, `render_compact_face.png`,
  `render_compact_back.png`, `render_compact_inside.png`,
  `render_compact_inside_discs.png`.
- **Still to do:** a slot in the chin for the antenna (its socket ends up behind the
  panel, so route its cable down); the server cropping photos to 3:4.

## Acrylic-front version (an additional case type; mounting A)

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
  `MaskT + TapeT` (0.1 + 0.25) below the sheet (`BondZ` 5.80) and the case is still **7.15** with the tape.
  Measure your tape and set `TapeT`.
- **Lip:** the sheet drops into a pocket: a 0.8 lip (`SheetLip`) flush with its face, 0.15 fit gap
  (`SheetGap`) all round; the case's outer corners are R 0.8 (`CornerR`), the pocket square.
  Print a test corner to check the fit.
- **Adapter (DESPI-E01, header removed):** flat along the bottom, 1.3 up and 2.45 in from the left
  edge, parts facing the **front**, connector on the right toward the XIAO. Its 5 x 5 x 3.7 inductor
  (1.7 from the long edge, 7.5 from the header end, both measured by Erik) sits wholly below the panel,
  0.2 behind the paint (`IndClear`). The board lies in a 0.45 pocket in the back wall (`AdPocket`;
  0.55 of wall left under it). The connector is 0.9 from the panel's back. `FitAdapter` (board and
  inductor) and `FitPanel` are fit-check bodies only, not printed.
- **Ribbon and wires:** 8.2 between the adapter and the XIAO for the panel ribbon's fold back and
  curl into the connector (Erik's test fit), and for the wires from the header pads.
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
  `check_acrylic_stack.py` passes (case 65.90 x 97.19 x 7.15, sheet 64.0 wide, lip flush, rim 5.80,
  0.55 skin under the adapter pocket, the inductor below the panel and 0.2 behind the paint, and
  0 interferences between the tray, strip, sheet, adapter and panel). A build with the pocket removed
  makes the check report the sheet touching the adapter, so the interference check does catch it.
  `verify.py` (face counts under parameter changes) was not re-run. Not opened in the desktop app.
- **Assembly:** glue the strip onto its step; thin VHB tape on the rim and the strip, then drop the
  sheet into the lip; paint the back of the sheet first; foam pads behind the panel as in the compact
  case; no acetic-cure silicone near the panel. The 0.4 skin over each magnet is two FDM layers:
  print a test patch first.
- **Renders:** `render_acrylic_inside.png` (front view, sheet hidden, panel ghosted, adapter green),
  `render_acrylic_back.png`, `render_acrylic_edge.png` (bottom edge: USB-C notch),
  `render_acrylic_chin.png` (from above, sheet and panel hidden: adapter, chin strip, discs).
- **Unmeasured:** datasheet sizes as for the other versions; the connector's depth along the board (6 EST); the ribbon fold.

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
