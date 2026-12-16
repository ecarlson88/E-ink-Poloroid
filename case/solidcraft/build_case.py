"""Writes magnet_case.json, a SolidCraft script that builds the case v0 as a parametric
design: every size is a named parameter (Parameters panel), derived sizes are
expressions of them, and sketches follow the parameters when they change.

Layout and numbers: case/layout.py and docs/case-dimensions.md (datasheets, unmeasured).

Build (from this folder, SolidCraft 0.22):
    python3 build_case.py                 # layout v1, magnet bars    -> magnet_case.json
    python3 build_case.py discs           # layout v1, 8 x 0.6 discs  -> magnet_case_discs.json
    python3 build_case.py acrylic         # acrylic-front case (discs only) -> magnet_case_acrylic.json (+ acrylic_sheet.svg)
    python3 build_case.py acrylic supermini   # the same case for the ESP32-S3 Super Mini -> magnet_case_acrylic_supermini.json
    solidcraft-cli run magnet_case.json --save magnet_case.solidcraft --out magnet_case.step

Coordinates (mm): x to the right and y up as seen from the front, z from the back face
(on the fridge, z = 0) toward the front. Two bodies: BackShell (an open tray) and
FrontFrame (the front plate with the window and a locating lip).
"""
import json
import sys
from pathlib import Path

# "bars": 12 x 8x3x1 bars upright along the side walls, on raised pads.
# "discs": 6 x 8 mm discs, 0.6 thick (Erik's measured magnets), flush with the inside of the
#          back wall (BackWall = MagSkin + MagT), so they can sit anywhere, even behind the battery.
# The compact case (mounting B, printed front frame) was dropped (Erik): it did not fit the real
#          adapter. Its 3:4 picture and chin (the SQUARE parameters below) are the acrylic case's base.
# "acrylic" (Erik): the case to build: a 1 mm acrylic sheet (no holes,
#          so glass can replace it) with a vinyl mask on its back covers the whole front; one tray
#          holds everything. XIAO in mounting A (parts face the back, USB-C flush in a notch through
#          the back and bottom walls, rear reset pinhole for setup; Erik dropped the edge button).
#          The DESPI-E01 adapter lies flat along the bottom, parts facing the front, in a pocket in
#          the back wall, its inductor wholly below the panel in the chin; the cavity is wider in the
#          chin than round the panel (SideExtra). A chin strip under the sheet (tape area) stops the
#          panel's bottom edge. FitAdapter, FitPanel, FitBattery and FitAntenna are modelled for fit checks only. See
#          case/layout_acrylic.py and docs/superpowers/specs/2026-11-22-acrylic-front-case-design.md.
# "supermini" (with acrylic): the stand-in ESP32-S3 Super Mini in the XIAO's place and orientation (mounting A:
#          parts and buttons face the back, USB-C flush with the bottom edge, rear pinhole over reset). Its
#          stock-antenna fit body goes (the Super Mini's antenna is on the board) and the board is modelled
#          (FitMcu) for the fit checks. Sizes marked EST wait for Erik's measurements. The sheet is unchanged.
ARGS = set(sys.argv[1:])
assert ARGS <= {"discs", "acrylic", "supermini"}, ARGS
ACRYLIC = "acrylic" in ARGS
SUPERMINI = "supermini" in ARGS
assert not SUPERMINI or ACRYLIC, "supermini is a variant of the acrylic case"
STYLE = "discs" if "discs" in ARGS or ACRYLIC else "bars"   # Erik: the acrylic case uses his 8 mm discs only
SQUARE = ACRYLIC   # the 3:4 picture and chin of the dropped compact layout, which the acrylic case builds on
MAG_ROWS_R = 5 if SQUARE else 6  # right-side bars (above the XIAO in the compact layouts)

# name, expression, comment. Plain values are measured or chosen; the rest are derived.
MAG_ROWS = 6  # magnet bars per side; changing it needs a rebuild from this script

PARAMS = [
    # Parts (datasheets; measure and update)
    ("PanelW", "58 mm", "panel outline width"),
    ("PanelH", "85.64 mm", "panel outline height"),
    ("PanelT", "1 mm", "panel thickness (datasheet 0.85-0.9)"),
    ("AAW", "51.6 mm", "active area width (drawing; the table says 50.4: measure)"),
    ("AAH", "77.04 mm", "active area height (drawing; the table says 75.6: measure)"),
    ("AALeft", "3.2 mm", "panel left edge to active area"),
    ("AATop", "2.55 mm", "panel top edge to active area"),
    ("FpcLen", "20 mm", "panel cable length beyond the panel edge"),
    ("AdapterW", "20.647 mm", "DESPI-E01 width"),
    ("AdapterH", "35.185 mm", "DESPI-E01 length"),
    ("AdapterT", "3 mm", "adapter thickness with the header removed (guess: measure)"),
    ("BattT", "3 mm", "303450 battery thickness"),
    ("XiaoW", "21 mm", "XIAO ESP32-S3 length"),
    ("XiaoH", "17.8 mm", "XIAO ESP32-S3 width"),
    ("XiaoBodyT", "2.8 mm", "XIAO height without the USB-C (Erik measured 2.8; STEP model said 3.25)"),
    ("XiaoT", "4.4 mm", "XIAO height to the top of the USB-C (Erik measured 4.4; STEP model said 4.46)"),
    ("UsbOver", "1.5 mm", "USB-C overhang past the XIAO edge"),
    ("UsbW", "8.9 mm", "USB-C receptacle width"),
    ("UsbLen", "7.3 mm", "USB-C receptacle length including the overhang"),
    ("BtnFromEnd", "1.6 mm", "XIAO button centre from the USB-C end of the board"),
    ("BtnFromSide", "3 mm", "XIAO button centre from a long edge"),
    ("MagW", "3 mm", "magnet bar width (Erik: 8 x 3 x 1 bars)"),
    ("MagL", "8 mm", "magnet bar length (upright, along the side)"),
    ("MagT", "1 mm", "magnet bar thickness"),
    # Case choices
    ("Clear", "0.3 mm", "gap around parts"),
    ("XiaoGap", "0.75 mm", "space between the front wall and the XIAO's underside: clearance plus battery wire joints (Erik)"),
    ("SideFrame", "3 mm", "frame width beside the panel"),
    ("TopFrame", "3 mm", "frame width above the panel"),
    ("Fold", "2 mm", "room under the panel for the cable fold"),
    ("ChinWall", "1.2 mm", "chin wall below the XIAO"),
    ("Wall", "1.2 mm", "back shell side wall"),
    ("FrontWall", "1 mm", "front frame thickness"),
    ("BackWall", "1 mm", "back wall thickness"),
    ("CornerR", "4 mm", "outer corner radius"),
    ("Mask", "0.5 mm", "frame overlap onto the active area, per side"),
    ("PinD", "1.2 mm", "pinhole for a paperclip"),
    ("MagSkin", "0.4 mm", "plastic between magnet and fridge"),
    ("MagGap", "0.2 mm", "magnet pocket oversize"),
    ("BossWall", "1 mm", "wall around a magnet pocket"),
    ("RibT", "1.2 mm", "cross rib thickness (under the panel's bottom edge)"),
    ("RibGap", "30 mm", "centre gap in the cross ribs for the panel cable and wires"),
    ("FrontR", "0.45 mm", "fillet on the front face's outer edge (SolidCraft 0.22 allows up to ~0.5 on this 1 mm frame)"),
    ("BackR", "0.8 mm", "fillet on the back face's outer edge"),
    ("SeamR", "0.3 mm", "fillet on both edges of the frame/shell seam (a small glue-hiding groove)"),
    ("WinChamfer", "0.6 mm", "45 degree chamfer around the window on the front face"),
    ("LipW", "0.8 mm", "front frame locating lip width"),
    ("LipH", "0.6 mm", "front frame locating lip height"),
    ("LipGap", "0.15 mm", "lip clearance to the shell wall"),
    # Derived
    ("CaseW", "PanelW + 2 * (SideFrame + Clear)", "overall width"),
    ("ChinH", "Fold + XiaoH + 2 * Clear + ChinWall", "chin height"),
    ("CaseH", "ChinH + PanelH + 2 * Clear + TopFrame", "overall height"),
    ("Joint", "XiaoGap - Clear", "room left for the battery wire joints on the XIAO's underside pads"),
    ("InnerD", "max(max(PanelT + max(BattT, AdapterT), Joint + XiaoBodyT) + 2 * Clear, Clear + Joint + XiaoT - BackWall)",
     "inside depth: the thickest stack, and deep enough that the USB-C (through the back notch) stays flush with the back face"),
    ("ShellH", "BackWall + InnerD", "back shell height; the front frame sits on it"),
    ("PanelX", "SideFrame + Clear", "panel left edge"),
    ("PanelY", "ChinH + Clear", "panel bottom edge"),
    ("WinX", "PanelX + AALeft + Mask", "window left"),
    ("WinY", "PanelY + PanelH - AATop - AAH + Mask", "window bottom"),
    ("WinW", "AAW - 2 * Mask", "window width"),
    ("WinH", "AAH - 2 * Mask", "window height"),
    ("XiaoX", "CaseW - UsbOver - XiaoW", "XIAO left edge (USB-C face flush with the right side)"),
    ("XiaoY", "ChinWall + Clear", "XIAO bottom edge"),
    ("UsbCY", "XiaoY + XiaoH / 2", "USB-C centre height"),
    ("RibY", "PanelY - Clear - RibT", "cross rib bottom edge"),
    ("PinX", "XiaoX + XiaoW - BtnFromEnd", "pinhole x (over a XIAO button)"),
    ("PinY", "XiaoY + BtnFromSide", "pinhole y (the lower button: check which is reset)"),
    ("AdapterY", "PanelY + FpcLen - Fold - 3 mm", "adapter bottom edge (folded cable end)"),
    ("BossW", "MagW + MagGap + BossWall", "magnet boss width from the side wall inward"),
    ("BossL", "MagL + MagGap + 2 * BossWall", "magnet boss length"),
    ("MagBottom", "PanelY + 1 mm", "bottom of the lowest magnet boss"),
    ("MagTop", "CaseH - CornerR - 1 mm", "top of the highest magnet boss (below the rounded corner)"),
    ("MagPitch", f"(MagTop - MagBottom - BossL) / {MAG_ROWS - 1}", "spacing between magnet rows"),
]

cmds = []


def c(command, **params):
    cmds.append({"command": command, "params": params})


def rounded_rect(x0, y0, x1, y1, r, first_line):
    """Closed outline with expression corners, its corners rounded with radius r.
    first_line: the id number the sketch will give its first line (l1, l5, ...)."""
    c("sketch.line", points=[[x0, y0], [x1, y0], [x1, y1], [x0, y1]], closed=True)
    n = first_line
    c("sketch.fillet", points=[f"l{n}.start", f"l{n}.end", f"l{n + 1}.end", f"l{n + 2}.end"], radius=r)


def rect(x0, y0, x1, y1):
    c("sketch.line", points=[[x0, y0], [x1, y0], [x1, y1], [x0, y1]], closed=True)


def set_param(name, expr, comment=None, after=None):
    """Replace a parameter's expression in place, or insert it after another one."""
    names = [n for n, _, _ in PARAMS]
    if name in names:
        i = names.index(name)
        PARAMS[i] = (name, expr, comment or PARAMS[i][2])
    else:
        PARAMS.insert(names.index(after) + 1 if after else len(PARAMS), (name, expr, comment or ""))


if SQUARE:
    # The panel sits just above the USB-C body; ChinH's slot becomes PanelY so later expressions see it.
    i = [n for n, _, _ in PARAMS].index("ChinH")
    PARAMS[i] = ("PanelY", "max(UsbLen + Clear, ChinWall + Fold + Clear)", "panel bottom edge: just above the USB-C body")
    PARAMS[:] = [p for j, p in enumerate(PARAMS) if not (p[0] == "PanelY" and j > i)]
    set_param("CaseH", "PanelY + PanelH + Clear + TopFrame", "overall height")
    set_param("InnerD", "max(PanelT + max(BattT, AdapterT) + 2 * Clear, PanelT + Clear + XiaoBodyT + XiaoGap)",
              "inside depth: the panel + battery stack, or the panel + the flipped XIAO behind it")
    set_param("XiaoGap", "0.75 mm", "space between the back wall and the flipped XIAO's underside: clearance plus battery wire joints (Erik)")
    set_param("PicRatio", "4 / 3", "picture height / width (Erik: 3:4; 1 = square, 1.5 = full screen)", after="Mask")
    set_param("WinY", "PanelY + PanelH - AATop - Mask - (AAW - 2 * Mask) * PicRatio", "window bottom (the picture sits at the top of the panel)")
    set_param("WinH", "WinW * PicRatio", "window height")
    set_param("XiaoX", "CaseW - Wall - Clear - XiaoH", "XIAO left edge (upright, at the right)")
    set_param("XiaoY", "UsbOver", "XIAO bottom edge (USB-C face flush with the bottom edge)")
    i = [n for n, _, _ in PARAMS].index("UsbCY")
    PARAMS[i] = ("UsbCX", "XiaoX + XiaoH / 2", "USB-C centre x")
    set_param("PinX", "XiaoX + BtnFromSide", "front pinhole x (over a XIAO button: check which one is reset)")
    set_param("PinY", "XiaoY + BtnFromEnd", "front pinhole y")
    PARAMS.append(("UsbPocket", "BackWall + XiaoGap + XiaoT + 0.1 mm - ShellH", "how far the USB-C pocket goes into the front frame"))
    if STYLE == "bars":
        PARAMS += [
            ("MagBottomR", "XiaoY + XiaoW + Clear + 0.5 mm", "bottom of the lowest right magnet boss (above the XIAO)"),
            ("MagPitchR", f"(MagTop - MagBottomR - BossL) / {MAG_ROWS_R - 1}", "spacing between right magnet rows"),
        ]

if ACRYLIC:
    drop = {"SideFrame", "TopFrame", "FrontWall", "FrontR", "SeamR", "WinChamfer", "LipW", "LipH", "LipGap", "UsbPocket",
            "RibT", "RibGap", "RibY", "AdapterY", "FpcLen", "AdapterT"}
    PARAMS = [p for p in PARAMS if p[0] not in drop]
    set_param("SheetT", "1 mm", "front sheet: 1 mm acrylic (glass-ready: flat, no holes)", after="Clear")
    set_param("MaskT", "0.1 mm", "white vinyl mask on the back of the sheet (all of it but the window)", after="SheetT")
    set_param("TapeT", "0.15 mm", "tape between the mask and the tray's rim and chin strip (Erik: 3M 9448A, 0.15)", after="MaskT")
    set_param("RimR", "0.3 mm", "fillet on the lip's top outer edge", after="BackR")
    set_param("ChinWall", "1 mm", "bottom wall; the chin strip carries the sheet there")
    set_param("RimW", "1.2 mm", "side and top rim the sheet rests on (through the mask and tape)", after="ChinWall")
    set_param("SheetGap", "0.15 mm", "fit gap round the sheet in its pocket, per side", after="RimW")
    set_param("SheetLip", "0.8 mm", "lip round the sheet, flush with its face (Erik); keep SheetLip + SheetGap below ChinWall, or the bottom lip runs past the bottom wall", after="SheetGap")
    set_param("SideExtra", "1.5 mm", "extra width each side (Erik): a wider sheet; thicker walls round the panel, a wider cavity in the chin", after="SheetLip")
    set_param("ChinExtra", "1.5 mm", "chin made taller (Erik); must leave the inductor below the panel (checked)", after="SideExtra")
    set_param("PanelY", "max(UsbLen + Clear, ChinWall + Fold + Clear) + ChinExtra", "panel bottom edge: above the USB-C body, plus ChinExtra")
    set_param("Wall", "RimW + SheetGap + SheetLip", "side and top wall: rim + gap + lip")
    set_param("XiaoGap", "0.65 mm", "panel back to the XIAO's underside: 0.45 joints + 0.2 clearance (the mask took 0.1)")
    set_param("BattT", "3.3 mm", "303450 battery thickness at its protection board (Erik measured; 2.8 elsewhere)")
    set_param("Fold", "2.5 mm", "room under the panel for the cable fold (Erik: 2 was snug)")
    set_param("CaseW", "PanelW + 2 * (Clear + SideExtra + Wall)", "overall width (no frame: the mask covers the panel border)")
    set_param("CaseH", "PanelY + PanelH + Clear + Wall", "overall height")
    set_param("PanelX", "Wall + SideExtra + Clear", "panel left edge")
    set_param("AdapterW", "20.5 mm", "DESPI-E01 board width (Erik measured)")
    set_param("AdapterH", "35 mm", "DESPI-E01 board length, header removed (Erik measured)")
    set_param("InnerD", "max(max(MaskT + PanelT + BattT + 2 * Clear, MaskT + PanelT + XiaoGap + XiaoBodyT + Clear), "
              "MaskT + PanelT + XiaoGap + XiaoT - BackWall)",
              "inside depth: panel + battery, panel + XIAO, or deep enough that the USB-C ends flush with the back face (the adapter has its own pocket)")
    set_param("PinX", "XiaoX + XiaoH - BtnFromSide", "rear pinhole x (mounting A mirrors the buttons: check which one is reset)")
    set_param("CornerR", "0.8 mm", "outer corner radius (Erik: 0.8; the sheet, its pocket and the cavity are square)")
    set_param("BackR", "0.8 mm", "fillet on the back face's outer edge (keep it no larger than CornerR)")
    PARAMS += [
        ("LedgeT", "0.8 mm", "chin strip thickness (a separate part under the sheet: tape area)"),
        ("LedgeTop", "PanelY - Fold - Clear", "top edge of the chin strip under the cable fold and the XIAO"),
        ("FpcExitW", "20.256 mm", "panel cable width where it leaves the panel (datasheet)"),
        ("StopY", "PanelY - Clear", "top edge of the chin strip left of the cable fold: stops the panel's bottom edge"),
        ("StopEnd", "PanelX + (PanelW - FpcExitW) / 2 - Clear", "right end of the panel stop (the cable fold starts here)"),
        ("StripStep", "0.4 mm", "step cut into the bottom and left walls that the chin strip rests on"),
        ("StripGap", "0.1 mm", "fit gap between the chin strip and its step"),
        ("StripEnd", "UsbCX - UsbW / 2 - Clear", "right end of the chin strip and its step (the USB-C notch)"),
        ("StripChamfer", "max(CornerR - Wall + StripStep, 0.2 mm)", "chamfer on the strip's outer corner (keeps the step inside a rounded case corner)"),
        ("BondZ", "ShellH - MaskT - TapeT", "tray rim height: the mask and the tape lie on the rim, rib and ledge"),
        # The DESPI-E01 adapter (Erik measured), lying flat along the bottom, parts facing the front
        ("BoardT", "1.6 mm", "adapter board thickness"),
        ("IndW", "5 mm", "inductor footprint (square)"),
        ("IndT", "3.7 mm", "inductor height above the board (5.3 with the board)"),
        ("IndFromEdge", "1.7 mm", "inductor from the board's long (bottom) edge"),
        ("IndFromEnd", "7.5 mm", "inductor from the board's header end (left)"),
        ("IndClear", "0.2 mm", "inductor face to the mask on the back of the sheet"),
        ("AdGap", "0.2 mm", "adapter pocket oversize, per side"),
        ("AdX", "Wall + Clear", "adapter left edge (header end)"),
        ("AdY", "ChinWall + Clear", "adapter bottom edge"),
        ("AdPocket", "MaskT + IndClear + IndT + BoardT - InnerD", "adapter pocket depth into the back wall (the inductor reaches to IndClear behind the mask)"),
        ("ChinBoxTop", "max(AdY + AdapterW, XiaoY + XiaoW) + Clear", "top of the wider chin box (adapter and XIAO)"),
        ("BattL", "51.5 mm", "battery length, across the case (Erik measured)"),
        ("BattH", "34 mm", "battery width, up the case (Erik measured)"),
        ("BattX", "(CaseW - BattL) / 2", "battery left edge (centred)"),
        ("BattY", "CaseH - Wall - Clear - BattH", "battery bottom edge (at the top of the cavity)"),
        ("AntW", "37.4 mm", "Seeed stock FPC antenna length"),
        ("AntH", "17.5 mm", "Seeed stock FPC antenna width"),
        ("AntT", "0.2 mm", "antenna thickness"),
        ("AntFoamT", "2 mm", "foam under the antenna (the RSSI test sets it)"),
        ("AntX", "(CaseW - AntW) / 2", "antenna left edge (centred)"),
        ("AntY", "(AdY + AdapterW + BattY) / 2 - AntH / 2", "antenna bottom edge (centred between the adapter and the battery)"),
    ]

if STYLE == "discs":
    drop = {"MagW", "MagL", "BossW", "BossL", "MagBottom", "MagTop", "MagPitch", "BossWall", "BackWall"}
    PARAMS = [p for p in PARAMS if p[0] not in drop]
    i = [n for n, _, _ in PARAMS].index("MagT")
    PARAMS[i] = ("MagT", "0.6 mm", "magnet disc thickness (Erik measured 0.6)")
    PARAMS.insert(i, ("MagD", "8 mm", "magnet disc diameter"))
    i = [n for n, _, _ in PARAMS].index("MagGap") + 1
    PARAMS.insert(i, ("BackWall", "MagSkin + MagT", "back wall thickness: exactly skin + magnet, so the pockets are flush inside"))
    PARAMS += [
        ("DiscInset", "Wall + 1 mm + MagD / 2", "disc centre from the outer side"),
        ("DiscLowY", "PanelY + 1 mm + MagD / 2", "lower disc row (just above the chin)"),
        ("DiscTopY", "CaseH - 9 mm" if ACRYLIC else "CaseH - CornerR - 1 mm - MagD / 2",
         "upper disc row (acrylic: where it sat with the 4 mm corners)" if ACRYLIC else "upper disc row (below the rounded corners)"),
        ("DiscMidY", "(DiscLowY + DiscTopY) / 2", "middle disc row"),
    ]
    if SQUARE:
        PARAMS.append(("DiscLowYR", "XiaoY + XiaoW + Clear + 1 mm + MagD / 2", "lower right disc (above the XIAO)"))
    if ACRYLIC:
        set_param("DiscInset", "Wall + SideExtra + 1 mm + MagD / 2", "disc centre from the outer side (inside the thicker side walls)")
        set_param("DiscLowY", "ChinBoxTop + 1 mm + MagD / 2", "lower disc row (above the adapter and the XIAO)")
        set_param("DiscLowYR", "DiscLowY", "lower right disc (same row)")
        PARAMS += [   # foam ribs (after the discs, which they keep clear of)
        ("PanelTMeas", "0.9 mm", "panel thickness Erik measured (PanelT stays 1.0 so the case stays 7.15); the ribs use this"),
        ("FoamT", "1 mm", "foam tape on the ribs (Erik: 1 mm)"),
        ("FoamSquash", "0.3 mm", "how much the panel squeezes the rib foam"),
        ("RibW", "3 mm", "rib width (a 3 mm strip of foam on top)"),
        ("RibTopZ", "ShellH - MaskT - PanelTMeas - FoamT + FoamSquash", "rib top, from the back face"),
        ("RibLowX0", "DiscInset + (MagD + MagGap) / 2 + 0.5 mm", "left end of both ribs (clear of the left discs; wires pass left of it)"),
        ("RibLowX1", "AdX + AdapterH", "right end of the lower rib (the adapter's end: ribbon, wires and cables pass right of it)"),
        ("RibLowY", "ChinBoxTop", "lower rib, just above the adapter and the XIAO (wires run above it)"),
        ("RibHiX0", "RibLowX0", "left end of the upper rib"),
        ("RibHiX1", "CaseW - RibLowX0", "right end of the upper rib (clear of the right discs; battery wires and the antenna cable pass right of it)"),
        ("RibHiY", "AntY + AntH + 1 mm", "upper rib, just above the antenna, below the battery"),
        ]

if SUPERMINI:
    # ESP32-S3 Super Mini in the XIAO's place. The XIAO parameter names are kept (the layout's formulas use
    # them); the comments say what they mean here. EST: estimated until Erik measures the board.
    set_param("XiaoW", "23.5 mm", "Super Mini board length (Erik measured, 2026-12-16)")
    set_param("XiaoH", "18 mm", "Super Mini width (Erik measured)")
    set_param("XiaoBodyT", "2.2 mm", "Super Mini board + its tallest part other than the buttons and USB-C: the antenna (Erik measured)")
    set_param("XiaoT", "4.4 mm", "Super Mini board + USB-C (Erik measured: height at the USB-C)")
    set_param("UsbOver", "1.5 mm", "USB-C overhang past the Super Mini's end (Erik measured: 25 to the USB-C face - 23.5 board)")
    set_param("XiaoY", "max(UsbOver, ChinWall + Clear)",
              "Super Mini bottom edge: the USB-C face flush with the case's bottom edge, unless that would put the board's end within Clear of the bottom wall; then the face sits back from the edge")
    set_param("BtnFromEnd", "7.8 mm", "button centre from the board's USB-C end (Erik measured)")
    set_param("BtnFromSide", "4.5 mm", "button centre from a long edge (Erik measured)")
    set_param("PinX", "XiaoX + XiaoH - BtnFromSide", "reset button x: RST is on the 5V/GND edge, against the side wall in mounting A (Erik's photos)")
    set_param("InnerD", "max(max(MaskT + PanelT + BattT + 2 * Clear, MaskT + PanelT + XiaoGap + XiaoBodyT + Clear), "
              "MaskT + PanelT + XiaoGap + XiaoT - BackWall, 7.15 mm - SheetT - BackWall)",
              "inside depth: as the XIAO case, never thinner than its 7.15 overall (the case grows if the Super Mini needs it)")
    PARAMS[:] = [p for p in PARAMS if not p[0].startswith("Ant")]
    set_param("PanelY", "max(7.3 mm + Clear, max(UsbOver, ChinWall + Clear) - UsbOver + UsbLen + Clear, ChinWall + Fold + Clear) + ChinExtra",
              "panel bottom edge: where the XIAO case has it (9.1; the sheet and template stay), higher only if the Super Mini's USB-C needs it")
    set_param("UsbW", "8.94 mm", "Super Mini USB-C width (EST: detailed STEP model)")
    set_param("UsbLen", "7.3 mm", "Super Mini USB-C shell length, face to back end (Erik measured)")
    set_param("MpuW", "15.7 mm", "MPU board width (Erik measured 20.2 x 15.7); it lies between the ribs (Erik)", after="RibLowY")
    set_param("RibHiY", "RibLowY + RibW + MpuW + 2 * Clear",
              "upper rib: just far enough above the lower rib for the MPU board between them (no stock antenna on this board)")
    set_param("RibHiX1", "CaseW - RibLowX0", "right end of the upper rib (clear of the right discs; battery wires pass right of it)")
    PARAMS += [
        ("McuPcbT", "1.2 mm", "Super Mini board thickness (Erik measured)"),
        ("BtnW", "4 mm", "button size across the board (EST: detailed STEP model)"),
        ("BtnL", "2.4 mm", "button size along the board (EST: detailed STEP model)"),
        ("BtnT", "1.8 mm", "button height above the board (Erik measured: 3.0 with the 1.2 board)"),
        ("McuFront", "ShellH - MaskT - PanelT - XiaoGap", "z of the Super Mini's underside (pads, toward the front)"),
        # Small parts on the underside (Erik: "about 0.5 tall"; positions EST from his photo of the board's back).
        # x from the board's 5V/GND edge (against the side wall), y from its USB-C end.
        ("UnderT", "0.5 mm", "height of the parts on the board's underside (Erik: about 0.5)"),
        ("UnderAX0", "7.7 mm", "underside parts by B+/B- (charger side): x from the 5V/GND edge (EST, photo)"),
        ("UnderAX1", "11.8 mm", "underside parts by B+/B-: x end (EST, photo)"),
        ("UnderAY0", "2.3 mm", "underside parts by B+/B-: y from the USB-C end (EST, photo)"),
        ("UnderAY1", "5.8 mm", "underside parts by B+/B-: y end (EST, photo); below the panel"),
        ("UnderBX0", "10.2 mm", "two underside parts by pads 47/48: x from the 5V/GND edge (EST, photo)"),
        ("UnderBX1", "11.9 mm", "two underside parts by pads 47/48: x end (EST, photo)"),
        ("UnderBY0", "8 mm", "two underside parts by pads 47/48: y from the board's USB-C end (Erik measured)"),
        ("UnderBY1", "10 mm", "two underside parts by pads 47/48: y end (Erik measured); partly behind the panel"),
        ("BtnBackZ", "McuFront - McuPcbT - BtnT", "z of the button tops (toward the back)"),
        ("BtnRecess", "max(BackWall + 0.2 mm - BtnBackZ, 0 mm)",
         "recess in the back wall over the buttons when they stand taller than the room behind them (0: none cut)"),
        # Reset flap (Erik): a tab cut free on three sides in the back wall, hinged at the top, with a nub on its
        # inside over the reset button, in place of the pinhole. Flush with the back face, so the fridge cannot press it.
        ("SlotW", "0.6 mm", "slot round the reset tab (prints with a 0.4 nozzle)"),
        ("TabW", "5 mm", "reset tab width"),
        ("TabFreeY", "XiaoY - UsbOver + UsbLen + Clear",
         "tab's free end: the top of the USB-C notch, which its slot opens into (Erik: no thin wall between them)"),
        ("TabHinge", "8.5 mm", "hinge distance above the button (sets the press: about 2-3 N to flex the tab to it)"),
        ("TabL", "PinY + TabHinge - TabFreeY", "reset tab length, free end to hinge"),
        ("ReliefD", "1.2 mm", "round reliefs at the hinge ends of the side slots (spread the bending stress)"),
        ("NubW", "1.5 mm", "nub on the tab's inside, over the reset button (square)"),
        ("NubGap", "0.3 mm", "nub to button gap at rest, so the flush tab never presses it"),
        # Wire grooves (Erik): the wires reach the pins from the parts side, so the back wall is thinned along
        # both pin rows, as deep as the adapter's pocket. The wall-side groove stops above the flap's hinge.
        ("PinRow", "1.38 mm", "pin-hole centres from the board's long edges (rows 15.24 apart; EST)"),
        ("GrooveD", "AdPocket", "depth of the wire grooves in the back wall (Erik: as deep as the adapter's pocket)"),
        ("GrooveInX0", "XiaoX - 1 mm", "adapter-side groove: left edge (wires arrive from the left)"),
        ("GrooveInX1", "XiaoX + PinRow + 1 mm", "adapter-side groove: right edge, 1 past the hole centres"),
        ("GrooveInY0", "XiaoY + 5 mm", "adapter-side groove: bottom, below pin 1"),
        ("GrooveY1", "XiaoY + XiaoW + Clear", "top of both grooves: the board's top end"),
        ("GrooveWallX0", "XiaoX + XiaoH - PinRow - 2.6 mm", "wall-side groove: left edge (MPU wires arrive across the board)"),
        ("GrooveWallY0", "TabFreeY + TabL + ReliefD / 2 + 0.6 mm", "wall-side groove: bottom, 0.6 above the flap's hinge reliefs"),
        ("NubH", "max(BtnBackZ - BackWall - NubGap, 0 mm)",
         "nub height from the back wall's inside (built only when 0.1 or more; else the flat tab presses the button)"),
    ]

UNITLESS = {"PicRatio"}   # SolidCraft reads a bare number as mm unless the unit is given as ""
for name, expr, comment in PARAMS:
    if name in UNITLESS:
        c("parameters.add", name=name, expression=expr, unit="", comment=comment)
    else:
        c("parameters.add", name=name, expression=expr, comment=comment)

# Back shell (the acrylic case's Tray): a rounded block, hollowed from the front down to the back wall.
SHELL = "Tray" if ACRYLIC else "BackShell"
c("sketch.create", plane="XY", name="ShellOutline")
rounded_rect(0, 0, "CaseW", "CaseH", "CornerR", 1)
c("sketch.finish")
c("solid.extrude", distance="ShellH + SheetT" if ACRYLIC else "ShellH", name="Shell", body_name=SHELL)
if ACRYLIC:
    # Pocket for the sheet: inset by the lip, down to the rim (BondZ) where the mask and tape sit.
    c("sketch.create", plane="XY", offset="ShellH + SheetT", name="SheetPocket")
    rect("SheetLip", "SheetLip", "CaseW - SheetLip", "CaseH - SheetLip")   # square, like the sheet (Erik)
    c("sketch.finish")
    c("solid.extrude", distance="SheetT + MaskT + TapeT", direction="negative", operation="cut", targets=[SHELL],
      name="SheetPocketCut")

c("sketch.create", plane="XY", offset="BondZ" if ACRYLIC else "ShellH", name="Cavity")
if ACRYLIC:   # square inside (0.8 outer corners); full width in the chin, SideExtra narrower round the panel
    c("sketch.line", points=[["Wall", "ChinWall"], ["CaseW - Wall", "ChinWall"], ["CaseW - Wall", "ChinBoxTop"],
                             ["CaseW - Wall - SideExtra", "ChinBoxTop"], ["CaseW - Wall - SideExtra", "CaseH - Wall"],
                             ["Wall + SideExtra", "CaseH - Wall"], ["Wall + SideExtra", "ChinBoxTop"], ["Wall", "ChinBoxTop"]],
      closed=True)
else:
    rounded_rect("Wall", "Wall", "CaseW - Wall", "CaseH - Wall", "CornerR - Wall", 1)
c("sketch.finish")
c("solid.extrude", distance="InnerD - MaskT - TapeT" if ACRYLIC else "InnerD", direction="negative", operation="cut",
  targets=[SHELL], name="Hollow")

if STYLE == "bars":
    # Magnet bars stand upright against each side wall: a boss on the inside of the back wall
    # (the side wall is its outer side) with a pocket open on the inside, leaving MagSkin.
    bosses, pockets = [], []
    for i in range(MAG_ROWS):
        y0 = f"MagBottom + {i} * MagPitch"
        # left side: the boss starts inside the side wall so it merges with it
        bosses.append(("Wall - 0.5 mm", y0, "Wall + BossW", f"{y0} + BossL"))
        pockets.append(("Wall", f"{y0} + BossWall", "Wall + MagW + MagGap", f"{y0} + BossWall + MagL + MagGap"))
    for i in range(MAG_ROWS_R):
        y0 = f"MagBottomR + {i} * MagPitchR" if SQUARE else f"MagBottom + {i} * MagPitch"
        # right side, mirrored
        bosses.append(("CaseW - Wall - BossW", y0, "CaseW - Wall + 0.5 mm", f"{y0} + BossL"))
        pockets.append(("CaseW - Wall - MagW - MagGap", f"{y0} + BossWall", "CaseW - Wall", f"{y0} + BossWall + MagL + MagGap"))

    c("sketch.create", plane="XY", offset="BackWall", name="MagnetBosses")
    for b in bosses:
        rect(*b)
    c("sketch.finish")
    c("solid.extrude", distance="MagSkin + MagT - BackWall", operation="join", targets=[SHELL], name="Bosses")

    c("sketch.create", plane="XY", offset="MagSkin + MagT", name="MagnetPockets")
    for p in pockets:
        rect(*p)
    c("sketch.finish")
    c("solid.extrude", distance="MagT", direction="negative", operation="cut", targets=[SHELL], name="Pockets")

else:
    # Flush disc pockets from the inside of the back wall, leaving MagSkin.
    discs = [(x, y) for y in ("DiscLowY", "DiscMidY", "DiscTopY") for x in ("DiscInset", "CaseW - DiscInset")]
    if SQUARE:
        discs[1] = ("CaseW - DiscInset", "DiscLowYR")
    c("sketch.create", plane="XY", offset="BackWall", name="MagnetPockets")
    for i, (dx, dy) in enumerate(discs, start=1):
        c("sketch.circle.center", center=[dx, dy], diameter=8)
        c("sketch.dimension", entities=[f"c{i}"], type="diameter", value="MagD + MagGap")
    c("sketch.finish")
    c("solid.extrude", distance="MagT", direction="negative", operation="cut", targets=[SHELL], name="Pockets")

# Cross ribs: from the back wall up to the front frame, just below the panel's bottom edge,
# with a centre gap for the panel cable's fold and the wires. They support the frame across
# its middle (a second glue line), stop the panel's bottom edge and stiffen the shell.
# (Not in the acrylic case: the adapter lies there; its chin strip stops the panel instead.)
if not ACRYLIC:
    c("sketch.create", plane="XY", offset="BackWall", name="CrossRibs")
    # The ribs stop short of the side walls so the front frame's lip (just inside the walls) passes.
    rect("Wall + 2 * LipGap + LipW", "RibY", "CaseW / 2 - RibGap / 2", "RibY + RibT")
    if not SQUARE:   # in the square layout the XIAO takes the right rib's place
        rect("CaseW / 2 + RibGap / 2", "RibY", "CaseW - Wall - 2 * LipGap - LipW", "RibY + RibT")
    c("sketch.finish")
    c("solid.extrude", distance="InnerD", operation="join", targets=[SHELL], name="Ribs")

if ACRYLIC:
    # Chin strip: a separate flat part (printed on the bed, so no overhang in the tray) under the
    # sheet across the chin: tape area. Left of the cable fold it rises to just under the panel and
    # stops its bottom edge (it lies at the panel's depth); under the fold and the XIAO's battery
    # joints it stays low. A hole clears the adapter's inductor. It rests on a step cut into the
    # bottom and left walls (the step faces up, so it prints); outer corner chamfered so the step
    # stays inside the case's corner. Glue it to the step.
    def chin_outline(inset):
        x0, y0 = f"Wall - StripStep + {inset}", f"ChinWall - StripStep + {inset}"
        c("sketch.line", points=[[f"{x0} + StripChamfer", y0], ["StripEnd", y0], ["StripEnd", "LedgeTop"],
                                 ["StopEnd", "LedgeTop"], ["StopEnd", "StopY"],
                                 [x0, "StopY"], [x0, f"{y0} + StripChamfer"]], closed=True)

    c("sketch.create", plane="XY", offset="BondZ", name="ChinStep")
    chin_outline("0 mm")
    c("sketch.finish")
    c("solid.extrude", distance="LedgeT", direction="negative", operation="cut", targets=[SHELL], name="ChinStepCut")
    c("sketch.create", plane="XY", offset="BondZ - LedgeT", name="ChinStripOutline")
    chin_outline("StripGap")
    c("sketch.finish")
    c("solid.extrude", distance="LedgeT", operation="new", name="Strip", body_name="ChinStrip")
    c("sketch.create", plane="XY", offset="BondZ", name="InductorHole")
    rect("AdX + IndFromEnd - Clear", "AdY + IndFromEdge - Clear", "AdX + IndFromEnd + IndW + Clear", "AdY + IndFromEdge + IndW + Clear")
    c("sketch.finish")
    c("solid.extrude", distance="LedgeT", direction="negative", operation="cut", targets=["ChinStrip"], name="InductorHoleCut")

    # Adapter pocket in the back wall: the board lies in it, parts toward the front.
    c("sketch.create", plane="XY", offset="BackWall", name="AdapterPocket")
    rect("AdX - AdGap", "AdY - AdGap", "AdX + AdapterH + AdGap", "AdY + AdapterW + AdGap")
    c("sketch.finish")
    c("solid.extrude", distance="AdPocket", direction="negative", operation="cut", targets=[SHELL], name="AdapterPocketCut")

    if SUPERMINI:
        env = {"max": max, "min": min}   # parameter values, to decide which optional features to build
        for name, expr, _ in PARAMS:
            env[name] = eval(expr.replace(" mm", "").replace("mm", ""), {}, env)
        # Reset flap (Erik): a U slot through the back wall frees a tab hinged at its top; a nub on its inside
        # sits NubGap above the reset button. Press the tab (magnet off the fridge) to press reset.
        xl0, xl1 = "PinX - TabW / 2 - SlotW", "PinX - TabW / 2"
        xr0, xr1 = "PinX + TabW / 2", "PinX + TabW / 2 + SlotW"
        yf, yt = "TabFreeY", "TabFreeY + TabL"
        # U-shaped tab (Erik): its free end is a half circle (radius TabW / 2) whose lowest point is TabFreeY;
        # the slot follows it, so the wall beside the notch keeps the corners a square end would cut.
        cy = "TabFreeY + TabW / 2"
        c("sketch.create", plane="XY", name="ResetFlapSlot")
        c("sketch.line", points=[[xl1, yt], [xl0, yt], [xl0, cy]])
        c("sketch.arc.three_point", start=[xl0, cy], through=["PinX", f"{yf} - SlotW"], end=[xr1, cy])
        c("sketch.line", points=[[xr1, cy], [xr1, yt], [xr0, yt], [xr0, cy]])
        c("sketch.arc.three_point", start=[xr0, cy], through=["PinX", yf], end=[xl1, cy])
        c("sketch.line", points=[[xl1, cy], [xl1, yt]])
        c("sketch.finish")
        c("solid.extrude", distance="BackWall", operation="cut", targets=[SHELL], name="ResetFlapSlotCut")
        c("sketch.create", plane="XY", name="HingeReliefs")
        for i, x in enumerate(("PinX - TabW / 2 - SlotW / 2", "PinX + TabW / 2 + SlotW / 2"), start=1):
            c("sketch.circle.center", center=[x, yt], diameter=1.2)
            c("sketch.dimension", entities=[f"c{i}"], type="diameter", value="ReliefD")
        c("sketch.finish")
        c("solid.extrude", distance="BackWall", operation="cut", targets=[SHELL], name="HingeReliefCut")
        if env["NubH"] >= 0.1:
            c("sketch.create", plane="XY", offset="BackWall", name="ResetNub")
            rect("PinX - NubW / 2", "PinY - NubW / 2", "PinX + NubW / 2", "PinY + NubW / 2")
            c("sketch.finish")
            c("solid.extrude", distance="NubH", operation="join", targets=[SHELL], name="ResetNubJoin")
        # Wire grooves along both pin rows (Erik): the wires reach the pins from the parts side.
        c("sketch.create", plane="XY", offset="BackWall", name="WireGrooves")
        rect("GrooveInX0", "GrooveInY0", "GrooveInX1", "GrooveY1")
        rect("GrooveWallX0", "GrooveWallY0", "CaseW - Wall", "GrooveY1")
        c("sketch.finish")
        c("solid.extrude", distance="GrooveD", direction="negative", operation="cut", targets=[SHELL], name="WireGrooveCut")
    else:
        # Rear pinhole over the XIAO's reset button (mounting A: the buttons face the back).
        c("sketch.create", plane="XY", name="Pinhole")
        c("sketch.circle.center", center=["PinX", "PinY"], diameter=1.2)
        c("sketch.dimension", entities=["c1"], type="diameter", value="PinD")
        c("sketch.finish")
        c("solid.extrude", distance="BackWall", operation="cut", targets=[SHELL], name="PinholeCut")

    if SUPERMINI:
        if env["BtnRecess"] > 1e-9:   # buttons taller than the room behind them: a pocket in the back wall
            c("sketch.create", plane="XY", offset="BackWall", name="ButtonRecess")
            for x in ("XiaoX + BtnFromSide", "XiaoX + XiaoH - BtnFromSide"):
                rect(f"{x} - BtnW / 2 - Clear", "XiaoY + BtnFromEnd - BtnL / 2 - Clear",
                     f"{x} + BtnW / 2 + Clear", "XiaoY + BtnFromEnd + BtnL / 2 + Clear")
            c("sketch.finish")
            c("solid.extrude", distance="BtnRecess", direction="negative", operation="cut", targets=[SHELL], name="ButtonRecessCut")

    # USB-C notch through the back and bottom walls (and the ledge): the receptacle's face is
    # flush with the bottom edge and its body ends at the back face.
    c("sketch.create", plane="XY", name="UsbNotch")
    rect("UsbCX - UsbW / 2 - Clear", "-1 mm", "UsbCX + UsbW / 2 + Clear", "XiaoY - UsbOver + UsbLen + Clear" if SUPERMINI else "UsbLen + Clear")
    c("sketch.finish")
    c("solid.extrude", distance="ShellH + SheetT", operation="cut", targets=[SHELL], name="UsbNotchCut")

    # Front sheet: modelled for fit checks and the STEP; it is laser cut, not printed.
    c("sketch.create", plane="XY", offset="ShellH", name="SheetOutline")
    rect("SheetLip + SheetGap", "SheetLip + SheetGap", "CaseW - SheetLip - SheetGap", "CaseH - SheetLip - SheetGap")  # square (Erik)
    c("sketch.finish")
    c("solid.extrude", distance="SheetT", operation="new", name="Sheet", body_name="FrontSheet")

    # Foam ribs (Erik): two cross ribs from the back wall, each topped with a strip of foam tape that
    # presses the panel forward onto the sheet: one just above the adapter and the XIAO (the wires
    # run above it), one just above the antenna (below the battery, which carries its own foam).
    # They stop short of the discs and leave the right side open for the ribbon, wires and cables.
    c("sketch.create", plane="XY", offset="BackWall", name="FoamRibs")
    rect("RibLowX0", "RibLowY", "RibLowX1", "RibLowY + RibW")
    rect("RibHiX0", "RibHiY", "RibHiX1", "RibHiY + RibW")
    c("sketch.finish")
    c("solid.extrude", distance="RibTopZ - BackWall", operation="join", targets=[SHELL], name="Ribs")

    # Fit-check bodies (not printed): the adapter board with its inductor, and the panel.
    c("solid.box", length="AdapterH", width="AdapterW", height="BoardT", corner=["AdX", "AdY", "BackWall - AdPocket"],
      operation="new", name="FitBoard", body_name="FitAdapter")
    c("solid.box", length="IndW", width="IndW", height="IndT",
      corner=["AdX + IndFromEnd", "AdY + IndFromEdge", "BackWall - AdPocket + BoardT"],
      operation="join", targets=["FitAdapter"], name="FitInductor")
    c("solid.box", length="PanelW", width="PanelH", height="PanelT", corner=["PanelX", "PanelY", "ShellH - MaskT - PanelT"],
      operation="new", name="FitPanelBox", body_name="FitPanel")
    c("solid.box", length="BattL", width="BattH", height="BattT", corner=["BattX", "BattY", "BackWall"],
      operation="new", name="FitBatteryBox", body_name="FitBattery")
    if SUPERMINI:
        # The Super Mini: board (with its parts behind the panel), USB-C and both buttons, one fit body.
        c("solid.box", length="XiaoH", width="XiaoW", height="XiaoBodyT", corner=["XiaoX", "XiaoY", "McuFront - XiaoBodyT"],
          operation="new", name="FitMcuBoard", body_name="FitMcu")
        c("solid.box", length="UsbW", width="UsbLen", height="XiaoT - McuPcbT",
          corner=["UsbCX - UsbW / 2", "XiaoY - UsbOver", "McuFront - XiaoT"], operation="join", targets=["FitMcu"], name="FitMcuUsb")
        for side, x in (("A", "XiaoX + XiaoH - BtnFromSide"), ("B", "XiaoX + BtnFromSide")):
            c("solid.box", length="BtnW", width="BtnL", height="BtnT",
              corner=[f"{x} - BtnW / 2", "XiaoY + BtnFromEnd - BtnL / 2", "BtnBackZ"],
              operation="join", targets=["FitMcu"], name=f"FitMcuBtn{side}")
        for grp in ("A", "B"):   # underside parts, toward the front (the panel's back above PanelY)
            c("solid.box", length=f"Under{grp}X1 - Under{grp}X0", width=f"Under{grp}Y1 - Under{grp}Y0", height="UnderT",
              corner=[f"XiaoX + XiaoH - Under{grp}X1", f"XiaoY + Under{grp}Y0", "McuFront"],
              operation="join", targets=["FitMcu"], name=f"FitMcuUnder{grp}")
    else:
        c("solid.box", length="AntW", width="AntH", height="AntT", corner=["AntX", "AntY", "BackWall + AntFoamT"],
          operation="new", name="FitAntennaBox", body_name="FitAntenna")

elif not SQUARE:
    # Pinhole through the back wall, over one of the XIAO's buttons.
    c("sketch.create", plane="XY", name="Pinhole")
    c("sketch.circle.center", center=["PinX", "PinY"], diameter=1.2)
    c("sketch.dimension", entities=["c1"], type="diameter", value="PinD")
    c("sketch.finish")
    c("solid.extrude", distance="BackWall", operation="cut", targets=[SHELL], name="PinholeCut")

    # USB-C: the receptacle sits in a notch through the back wall and the side wall, its face
    # flush with the outside, so a cable's plug (whose grip stays outside the case) seats fully.
    c("sketch.create", plane="XY", name="UsbNotch")
    rect("XiaoX + XiaoW - (UsbLen - UsbOver) - Clear", "UsbCY - UsbW / 2 - Clear", "CaseW + 1 mm", "UsbCY + UsbW / 2 + Clear")
    c("sketch.finish")
    c("solid.extrude", distance="ShellH", operation="cut", targets=[SHELL], name="UsbNotchCut")

# Front frame: a plate on the shell with the window cut through it.
if not ACRYLIC:
    c("sketch.create", plane="XY", offset="ShellH", name="FrameOutline")
    rounded_rect(0, 0, "CaseW", "CaseH", "CornerR", 1)
    c("sketch.finish")
    c("solid.extrude", distance="FrontWall", operation="new", name="Frame", body_name="FrontFrame")

    c("sketch.create", plane="XY", offset="ShellH + FrontWall", name="Window")
    rect("WinX", "WinY", "WinX + WinW", "WinY + WinH")
    c("sketch.finish")
    c("solid.extrude", distance="FrontWall", direction="negative", operation="cut", targets=["FrontFrame"], name="WindowCut")

    # Locating lip under the frame, just inside the shell walls.
    c("sketch.create", plane="XY", offset="ShellH", name="Lip")
    rounded_rect("Wall + LipGap", "Wall + LipGap", "CaseW - Wall - LipGap", "CaseH - Wall - LipGap", "CornerR - Wall - LipGap", 1)
    rounded_rect("Wall + LipGap + LipW", "Wall + LipGap + LipW", "CaseW - Wall - LipGap - LipW", "CaseH - Wall - LipGap - LipW",
                 "CornerR - Wall - LipGap - LipW", 5)
    c("sketch.finish")
    c("solid.extrude", distance="LipH", direction="negative", operation="join", targets=["FrontFrame"], name="LipRing")

# --- Edge finishing ------------------------------------------------------------------------
# SolidCraft picks an edge by a point on it (plain numbers) and then keeps it by geometry, so
# these points come from the default parameter values and the fillets follow later changes.
# Each rounded outline is listed edge by edge: four straight edges and four corner arcs.
import math


def values():
    env = {"max": max, "min": min}
    for name, expr, _ in PARAMS:
        env[name] = eval(expr.replace(" mm", "").replace("mm", ""), {}, env)
    return env


v = values()
W, H, R = v["CaseW"], v["CaseH"], v["CornerR"]
k = R * (1 - 1 / math.sqrt(2))                     # 45 degree point on a corner arc
if SQUARE:
    notch_hi = v["UsbCX"] + v["UsbW"] / 2 + v["Clear"]
else:
    notch_lo = v["UsbCY"] - v["UsbW"] / 2 - v["Clear"]


def outline(z, right_split=False, bottom_split=False):
    pts = [[W / 2, 0, z], [W / 2, H, z], [0, H / 2, z],
           [k, k, z], [W - k, k, z], [W - k, H - k, z], [k, H - k, z]]
    if right_split:   # the USB-C notch splits the right edge in two
        pts += [[W, (R + notch_lo) / 2, z], [W, H / 2, z]]
    else:
        pts += [[W, H / 2, z]]
    if bottom_split:  # the bottom USB-C opening splits the bottom edge: add the piece to its right
        pts += [[(notch_hi + W - R) / 2, 0, z]]
    return pts


if ACRYLIC:
    # The USB-C notch splits the bottom edge at both the back face and the tray's top.
    c("solid.fillet", edges=outline(0, bottom_split=True), radius="BackR", body=SHELL, name="BackEdgeFillet")
    c("solid.fillet", edges=outline(v["ShellH"] + v["SheetT"], bottom_split=True), radius="RimR", body=SHELL, name="LipFillet")
else:
    top = v["ShellH"] + v["FrontWall"]
    c("solid.fillet", edges=outline(top), radius="FrontR", body="FrontFrame", name="FrontEdgeFillet")
    c("solid.fillet", edges=outline(v["ShellH"], bottom_split=SQUARE), radius="SeamR", body="FrontFrame", name="FrameSeamFillet")
    c("solid.fillet", edges=outline(v["ShellH"], right_split=not SQUARE, bottom_split=SQUARE), radius="SeamR", body="BackShell", name="ShellSeamFillet")
    c("solid.fillet", edges=outline(0, right_split=not SQUARE), radius="BackR", body="BackShell", name="BackEdgeFillet")
    wx, wy, ww, wh = v["WinX"], v["WinY"], v["WinW"], v["WinH"]
    c("solid.chamfer", edges=[[wx + ww / 2, wy, top], [wx + ww / 2, wy + wh, top], [wx, wy + wh / 2, top], [wx + ww, wy + wh / 2, top]],
      distance="WinChamfer", body="FrontFrame", name="WindowChamfer")

c("inspect.measure")

out = Path(__file__).with_name("magnet_case" + ("_acrylic" if ACRYLIC else "") + ("_supermini" if SUPERMINI else "")
                               + ("_discs" if STYLE == "discs" and not ACRYLIC else "") + ".json")
out.write_text(json.dumps(cmds, indent=1) + "\n")
print(f"wrote {out} ({len(cmds)} commands, {len(PARAMS)} parameters)")

if ACRYLIC and not SUPERMINI:   # the Super Mini case has the same sheet
    # Cut file for the sheet and the vinyl mask, seen from the back (the vinyl goes on the back,
    # so the window is mirrored left-right). Red: sheet outline (laser). Blue: mask window (vinyl).
    ins = v["SheetLip"] + v["SheetGap"]                # the sheet sits in the lip's pocket
    SW, SH = W - 2 * ins, H - 2 * ins                  # square sheet (Erik)
    wx_back = SW - (v["WinX"] - ins) - v["WinW"]       # mirrored for the back, in sheet coordinates
    wy_svg = SH - (v["WinY"] - ins) - v["WinH"]        # SVG y runs down
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{SW:.3f}mm" height="{SH:.3f}mm" viewBox="0 0 {SW:.3f} {SH:.3f}">\n'
           f'<!-- Acrylic-front case: sheet {SW:.2f} x {SH:.2f} mm, square corners, {v["SheetT"]:g} mm thick. Red: cut the sheet. '
           f'Blue: the mask window, {v["WinW"]:.2f} x {v["WinH"]:.2f} mm; seen from the back (vinyl on the back, window mirrored). '
           f'Generated by build_case.py acrylic. -->\n'
           f'<rect x="0" y="0" width="{SW:.3f}" height="{SH:.3f}" fill="none" stroke="#ff0000" stroke-width="0.01"/>\n'
           f'<rect x="{wx_back:.3f}" y="{wy_svg:.3f}" width="{v["WinW"]:.3f}" height="{v["WinH"]:.3f}" fill="none" '
           f'stroke="#0000ff" stroke-width="0.01"/>\n</svg>\n')
    svg_out = Path(__file__).with_name("acrylic_sheet.svg")
    svg_out.write_text(svg)
    print(f"wrote {svg_out} (case {W:.2f} x {H:.2f}; sheet {SW:.2f} x {SH:.2f} square, window {v['WinW']:.2f} x {v['WinH']:.2f} at {wx_back:.2f}, {wy_svg:.2f} from the top left, seen from the back)")
