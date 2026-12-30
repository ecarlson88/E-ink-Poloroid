"""Writes magnet_case_acrylic_supermini.json, a SolidCraft script that builds the magnet's case as a
parametric design: every size is a named parameter (Parameters panel), derived sizes are expressions
of them, and sketches follow the parameters when they change. It also writes acrylic_sheet.svg (the
sheet and its mask window), which case/acrylic_template.py turns into the cutting template.

The case: an acrylic-front tray for the ESP32-S3 Super Mini (Erik). A 1 mm acrylic sheet (no holes, so
glass can replace it) with its border painted on the back covers the whole front, set into a lip on one
FDM tray. The Super Mini sits upright at the bottom right in mounting A (parts and buttons toward the
back, USB-C flush with the bottom edge in a notch), with a U-shaped reset flap in the back wall over its
reset button and wire grooves along its pin rows. The DESPI-E01 adapter lies flat along the bottom,
parts facing the front, in a pocket in the back wall, its inductor below the panel in the chin; the
cavity is wider in the chin than round the panel (SideExtra). A separate chin strip under the sheet
stops the panel's bottom edge. Two foam-topped ribs press the panel onto the sheet; the MPU board lies
between them. Six 8 mm disc magnets sit flush in the back wall. FitAdapter, FitPanel, FitBattery and
FitMcu are modelled for the fit checks only (check_acrylic_stack.py).

Earlier cases (layout v1 with bars or discs, the XIAO acrylic case) and the script that built them are
in archive/case/solidcraft/ (build_case_all_variants.py).

Build (from this folder, solidcraft-cli 0.61):
    python3 build_case.py
    solidcraft-cli run magnet_case_acrylic_supermini.json --save magnet_case_acrylic_supermini.solidcraft --out magnet_case_acrylic_supermini.step
    python3 check_acrylic_stack.py

Coordinates (mm): x to the right and y up as seen from the front, z from the back face (on the
fridge, z = 0) toward the front.
"""
import json
import math
from pathlib import Path

# name, expression, comment. Plain values are measured or chosen; the rest are derived.
PARAMS = [
    # Parts (Erik measured where the comment says so). The Xiao* names are kept from the XIAO case: here they are the Super Mini's.
    ('PanelW', '58 mm', 'panel outline width'),
    ('PanelH', '85.64 mm', 'panel outline height'),
    ('PanelT', '1 mm', 'panel thickness (datasheet 0.85-0.9)'),
    ('AAW', '51.6 mm', 'active area width (drawing; the table says 50.4: measure)'),
    ('AAH', '77.04 mm', 'active area height (drawing; the table says 75.6: measure)'),
    ('AALeft', '3.2 mm', 'panel left edge to active area'),
    ('AATop', '2.55 mm', 'panel top edge to active area'),
    ('AdapterW', '20.5 mm', 'DESPI-E01 board width (Erik measured)'),
    ('AdapterH', '35 mm', 'DESPI-E01 board length, header removed (Erik measured)'),
    ('BattT', '3.3 mm', '303450 battery thickness at its protection board (Erik measured; 2.8 elsewhere)'),
    ('XiaoW', '23.5 mm', 'Super Mini board length (Erik measured, 2026-12-16)'),
    ('XiaoH', '18 mm', 'Super Mini width (Erik measured)'),
    ('XiaoBodyT', '2.2 mm', 'Super Mini board + its tallest part other than the buttons and USB-C: the antenna (Erik measured)'),
    ('XiaoT', '4.4 mm', 'Super Mini board + USB-C (Erik measured: height at the USB-C)'),
    ('UsbOver', '1.5 mm', "USB-C overhang past the Super Mini's end (Erik measured: 25 to the USB-C face - 23.5 board)"),
    ('UsbW', '8.8 mm', 'Super Mini USB-C shell width (Erik measured)'),
    ('UsbLen', '7.3 mm', 'Super Mini USB-C shell length, face to back end (Erik measured)'),
    ('UsbClear', '0.2 mm', 'USB-C notch: gap each side of the receptacle (Erik: 0.1 narrower than Clear)'),
    ('UsbSkinT', '0.1 mm', 'skin filling the USB-C notch on the bed, cut away after printing (Erik 2026-12-20: the corner piece beside the notch peeled up)'),
    ('TiltRelief', '0.25 mm', "relief at the USB-C notch's inner end, in the inside 0.6 of the back wall: the shell's back corner swings past it as the board tilts in"),
    ('BridgeSag', '0.1 mm', 'extra room under the bridge over the USB-C, for the sag of a printed bridge (0.3 in all)'),
    ('BtnFromEnd', '7.8 mm', "button centre from the board's USB-C end (Erik measured)"),
    ('BtnFromSide', '4.5 mm', 'button centre from a long edge (Erik measured)'),
    ('MagD', '8 mm', 'magnet disc diameter'),
    ('MagT', '0.6 mm', 'magnet disc thickness (Erik measured 0.6)'),
    # Case choices
    ('Clear', '0.3 mm', 'gap around parts'),
    ('SheetT', '1 mm', 'front sheet: 1 mm acrylic (glass-ready: flat, no holes)'),
    ('MaskT', '0.1 mm', 'white vinyl mask on the back of the sheet (all of it but the window)'),
    ('TapeT', '0.15 mm', "tape between the mask and the tray's rim and chin strip (Erik: 3M 9448A, 0.15)"),
    ('XiaoGap', '0.65 mm', "panel back to the board's underside: 0.45 joints + 0.2 clearance (the mask took 0.1)"),
    ('Fold', '2.5 mm', 'room under the panel for the cable fold (Erik: 2 was snug)'),
    ('ChinWall', '1.5 mm', 'bottom wall; the chin strip carries the sheet there (Erik: 1.0 printed poorly by the USB-C; 1.5, the USB-C recessed 0.3)'),
    ('RimW', '1.2 mm', 'side and top rim the sheet rests on (through the mask and tape)'),
    ('SheetGap', '0.15 mm', 'fit gap round the sheet in its pocket, per side'),
    ('SheetLip', '0.8 mm', 'lip round the sheet, flush with its face (Erik); keep SheetLip + SheetGap below ChinWall, or the bottom lip runs past the bottom wall'),
    ('SideExtra', '1.5 mm', 'extra width each side (Erik): a wider sheet; thicker walls round the panel, a wider cavity in the chin'),
    ('ChinExtra', '1.5 mm', 'chin made taller (Erik); must leave the inductor below the panel (checked)'),
    ('Wall', 'RimW + SheetGap + SheetLip', 'side and top wall: rim + gap + lip'),
    ('CornerR', '0.8 mm', 'outer corner radius (Erik: 0.8; the sheet, its pocket and the cavity are square)'),
    ('Mask', '0.5 mm', 'frame overlap onto the active area, per side'),
    ('RecessD', '0 mm', "recess in the printed front's back, in the chin (0: none cut, Erik 2026-12-29; was 0.2)"),
    ('RecessH', '10 mm', "recess height, up from the chin strip's top edge by the ribbon (LedgeTop)"),
    ('RecessSide', '2 mm', "recess ends, from the front's sides"),
    ('WinGrow', '0.6 mm', "printed front's window, wider than the acrylic's mask window by this at the left and the right (Erik 2026-12-29)"),
    ('WinChamfer', '0.6 mm', "45 degree chamfer on the printed front's window, front edge (0.4 of straight edge left behind it)"),
    ('PicRatio', '4 / 3', 'picture height / width (Erik: 3:4; 1 = square, 1.5 = full screen)'),
    ('MagSkin', '0.4 mm', 'plastic between magnet and fridge'),
    ('MagGap', '0.4 mm', 'magnet pocket oversize, on the diameter (Erik 2026-12-26: 0.2 more, was 0.2)'),
    ('BackWall', 'MagSkin + MagT', 'back wall thickness: exactly skin + magnet, so the pockets are flush inside'),
    ('BackR', '0.8 mm', "fillet on the back face's outer edge (keep it no larger than CornerR)"),
    ('RimR', '0.3 mm', "fillet on the lip's top outer edge"),
    # Derived
    ('CaseW', 'PanelW + 2 * (Clear + SideExtra + Wall)', 'overall width (no frame: the mask covers the panel border)'),
    ('PanelY', 'max(7.3 mm + Clear, ChinWall + Fold + Clear) + ChinExtra', "panel bottom edge (9.1, as the archived XIAO case: the sheet and template stay); the Super Mini's USB-C lies behind the board, clear of the panel, so it no longer sets this"),
    ('CaseH', 'PanelY + PanelH + Clear + Wall', 'overall height'),
    ('InnerD', 'max(max(MaskT + PanelT + BattT + 2 * Clear, MaskT + PanelT + XiaoGap + XiaoBodyT + Clear), MaskT + PanelT + XiaoGap + XiaoT - BackWall, 7.15 mm - SheetT - BackWall)', 'inside depth: panel + battery, panel + board, the USB-C ending flush with the back face, and never under 7.15 overall'),
    ('ShellH', 'BackWall + InnerD', 'back shell height; the front frame sits on it'),
    ('PanelX', 'Wall + SideExtra + Clear', 'panel left edge'),
    ('WinX', 'PanelX + AALeft + Mask', 'window left'),
    ('WinY', 'PanelY + PanelH - AATop - Mask - (AAW - 2 * Mask) * PicRatio', 'window bottom (the picture sits at the top of the panel)'),
    ('WinW', 'AAW - 2 * Mask', 'window width'),
    ('WinH', 'WinW * PicRatio', 'window height'),
    ('XiaoX', 'CaseW - Wall - Clear - XiaoH', 'XIAO left edge (upright, at the right)'),
    ('XiaoY', 'max(UsbOver, ChinWall + Clear)', "Super Mini bottom edge: the USB-C face flush with the case's bottom edge, unless that would put the board's end within Clear of the bottom wall; then the face sits back from the edge"),
    ('UsbCX', 'XiaoX + XiaoH / 2', 'USB-C centre x'),
    ('PinX', 'XiaoX + XiaoH - BtnFromSide', "reset button x: RST is on the 5V/GND edge, against the side wall in mounting A (Erik's photos)"),
    ('PinY', 'XiaoY + BtnFromEnd', 'front pinhole y'),
    # Chin strip
    ('LedgeT', '0.8 mm', 'chin strip thickness (a separate part under the sheet: tape area)'),
    ('LedgeTop', 'PanelY - Fold - Clear', 'top edge of the chin strip under the cable fold and the board'),
    ('FpcExitW', '20.256 mm', 'panel cable width where it leaves the panel (datasheet)'),
    ('StopY', 'PanelY - Clear', "top edge of the chin strip left of the cable fold: stops the panel's bottom edge"),
    ('StopEnd', 'PanelX + (PanelW - FpcExitW) / 2 - Clear', 'right end of the panel stop (the cable fold starts here)'),
    ('StripGap', '0.1 mm', 'fit gap between the chin strip and its step'),
    ('StripEnd', 'UsbCX - UsbW / 2 - UsbClear - 1 mm', 'right end of the chin strip and its step: 1.0 short of the USB-C notch, so the wall between them is no thin fin (Erik)'),
    ('StripChamfer', '0.2 mm', "chamfer on the strip's outer corner (the step's corner stays off the lip's inside corner)"),
    ('BondZ', 'ShellH - MaskT - TapeT', 'tray rim height: the mask and the tape lie on the rim, rib and ledge'),
    # DESPI-E01 adapter (Erik measured), flat along the bottom, parts facing the front
    ('BoardT', '1.6 mm', 'adapter board thickness'),
    ('IndW', '5 mm', 'inductor footprint (square)'),
    ('IndT', '3.7 mm', 'inductor height above the board (5.3 with the board)'),
    ('IndFromEdge', '1.7 mm', "inductor from the board's long (bottom) edge"),
    ('IndFromEnd', '7.5 mm', "inductor from the board's header end (left)"),
    ('IndClear', '0.2 mm', 'inductor face to the mask on the back of the sheet'),
    ('AdGap', '0.3 mm', 'adapter pocket oversize, per side (Erik: 0.2 was tight; at 0.3 it meets the left and chin walls)'),
    ('AdX', 'Wall + Clear', 'adapter left edge (header end)'),
    ('AdY', 'ChinWall + Clear', 'adapter bottom edge'),
    ('AdPocket', 'MaskT + IndClear + IndT + BoardT - InnerD', 'adapter pocket depth into the back wall (the inductor reaches to IndClear behind the mask)'),
    ('ChinBoxTop', 'max(AdY + AdapterW, XiaoY + XiaoW) + Clear', 'top of the wider chin box (adapter and board)'),
    # Battery
    ('BattL', '51.5 mm', 'battery length, across the case (Erik measured)'),
    ('BattH', '34 mm', 'battery width, up the case (Erik measured)'),
    ('BattX', '(CaseW - BattL) / 2', 'battery left edge (centred)'),
    ('BattY', 'CaseH - Wall - Clear - BattH', 'battery bottom edge (at the top of the cavity)'),
    # Magnet discs
    ('DiscInset', 'Wall + SideExtra + 1 mm + MagD / 2', 'disc centre from the outer side (inside the thicker side walls)'),
    ('DiscLowY', 'ChinBoxTop + 1 mm + MagD / 2', 'lower disc row (above the adapter and the board)'),
    ('DiscTopY', 'CaseH - 9 mm', 'upper disc row (acrylic: where it sat with the 4 mm corners)'),
    ('DiscMidY', '(DiscLowY + DiscTopY) / 2', 'middle disc row'),
    ('DiscLowYR', 'DiscLowY', 'lower right disc (same row)'),
    ('PanelTMeas', '0.9 mm', 'panel thickness Erik measured (PanelT stays 1.0 so the case stays 7.15); the ribs use this'),
    # Foam ribs
    ('FoamT', '1 mm', 'foam tape on the ribs (Erik: 1 mm)'),
    ('FoamSquash', '0.3 mm', 'how much the panel squeezes the rib foam'),
    ('RibW', '3 mm', 'rib width (a 3 mm strip of foam on top)'),
    ('RibTopZ', 'ShellH - MaskT - PanelTMeas - FoamT + FoamSquash', 'rib top, from the back face'),
    ('RibLowX0', 'DiscInset + (MagD + MagGap) / 2 + 0.5 mm', 'left end of both ribs (clear of the left discs; wires pass left of it)'),
    ('RibLowX1', 'AdX + AdapterH', "right end of the lower rib (the adapter's end: ribbon, wires and cables pass right of it)"),
    ('RibLowY', 'ChinBoxTop', 'lower rib, just above the adapter and the board (wires run above it)'),
    ('MpuW', '15.7 mm', 'MPU board width (Erik measured 20.2 x 15.7); it lies between the ribs (Erik)'),
    ('RibHiX0', 'RibLowX0', 'left end of the upper rib'),
    ('RibHiX1', 'CaseW - RibLowX0', 'right end of the upper rib (clear of the right discs; battery wires pass right of it)'),
    ('RibHiY', 'RibLowY + RibW + MpuW + 2 * Clear', 'upper rib: just far enough above the lower rib for the MPU board between them (no stock antenna on this board)'),
    # Super Mini (mounting A: parts and buttons toward the back, USB-C at the bottom edge)
    ('McuPcbT', '1.2 mm', 'Super Mini board thickness (Erik measured)'),
    ('BtnW', '4 mm', 'button size across the board (EST: detailed STEP model)'),
    ('BtnL', '2.4 mm', 'button size along the board (EST: detailed STEP model)'),
    ('BtnT', '1.8 mm', 'button height above the board (Erik measured: 3.0 with the 1.2 board)'),
    ('McuFront', 'ShellH - MaskT - PanelT - XiaoGap', "z of the Super Mini's underside (pads, toward the front)"),
    ('UsbR', '(XiaoT - McuPcbT) / 2', "USB-C shell's corner radius: half its height (EST: the USB-C shape, fully round ends)"),
    ('UsbZ', 'McuFront - McuPcbT - UsbR', "USB-C shell's middle, from the back face"),
    ('UnderT', '0.5 mm', "height of the parts on the board's underside (Erik: about 0.5)"),
    ('UnderAX0', '7.7 mm', 'underside parts by B+/B- (charger side): x from the 5V/GND edge (EST, photo)'),
    ('UnderAX1', '11.8 mm', 'underside parts by B+/B-: x end (EST, photo)'),
    ('UnderAY0', '2.3 mm', 'underside parts by B+/B-: y from the USB-C end (EST, photo)'),
    ('UnderAY1', '5.8 mm', 'underside parts by B+/B-: y end (EST, photo); below the panel'),
    ('UnderBX0', '10.2 mm', 'two underside parts by pads 47/48: x from the 5V/GND edge (EST, photo)'),
    ('UnderBX1', '11.9 mm', 'two underside parts by pads 47/48: x end (EST, photo)'),
    ('UnderBY0', '8 mm', "two underside parts by pads 47/48: y from the board's USB-C end (Erik measured)"),
    ('UnderBY1', '10 mm', 'two underside parts by pads 47/48: y end (Erik measured); partly behind the panel'),
    ('BtnBackZ', 'McuFront - McuPcbT - BtnT', 'z of the button tops (toward the back)'),
    ('BtnRecess', 'max(BackWall + 0.2 mm - BtnBackZ, 0 mm)', 'recess in the back wall over the buttons when they stand taller than the room behind them (0: none cut)'),
    # Reset flap (Erik): a U-shaped tab cut free in the back wall, hinged at the top, a nub over the reset button
    ('SlotW', '0.6 mm', 'slot round the reset tab (Erik 2026-12-26: 0.4 squished closed on the printed magnet)'),
    ('FlapChamfer', '0.3 mm', "45 degree chamfer on the back face, on the reset tab's edge and the wall's round it (Erik)"),
    ('TabW', '4 mm', 'reset tab width (Erik 2026-12-19: slimmer; the plunger is 1.6)'),
    ('TabFreeY', 'XiaoY - UsbOver + UsbLen + Clear + SlotW + 0.8 mm', "tab's free end: 0.8 of wall above the USB-C notch, then the slot (Erik 2026-12-19: no cut into the notch)"),
    ('TabHinge', '8.5 mm', 'hinge distance above the button (sets the press: about 2-3 N to flex the tab to it)'),
    ('TabL', 'PinY + TabHinge - TabFreeY', 'reset tab length, free end to hinge'),
    ('NubW', '1.2 mm', "nub on the tab's inside, over the reset button (square)"),
    ('NubY', 'max(PinY, TabFreeY + 0.2 mm + NubW / 2)', "nub centre: on the tab's round end, pressing the upper part of the 1.6 plunger"),
    ('NubGap', '0.3 mm', 'nub to button gap at rest, so the flush tab never presses it'),
    ('StopGap', '0.1 mm', "board's travel along its length, between the bottom stops and the posts (Erik: snug)"),
    # Wire grooves (Erik): the wires reach the pins from the parts side, so the back wall is thinned along both pin rows
    ('PinRow', '1.38 mm', "pin-hole centres from the board's long edges (rows 15.24 apart; EST)"),
    ('GrooveD', 'AdPocket', "depth of the wire grooves in the back wall (Erik: as deep as the adapter's pocket)"),
    ('GrooveInX0', 'XiaoX - 1 mm', 'adapter-side groove: left edge (wires arrive from the left)'),
    ('GrooveInX1', 'XiaoX + PinRow + 1 mm', 'adapter-side groove: right edge, 1 past the hole centres'),
    ('GrooveInY0', 'XiaoY + 5 mm', 'adapter-side groove: bottom, below pin 1'),
    ('GrooveY1', 'XiaoY + XiaoW + StopGap', "top of both grooves: the board's top end (the stop posts start there)"),
    ('GrooveWallX0', 'XiaoX + XiaoH - PinRow - 2.6 mm', 'wall-side groove: left edge (MPU wires arrive across the board)'),
    ('GrooveWallY0', 'TabFreeY + TabL + 1.2 mm', "wall-side groove: bottom, 1.2 above the flap's slot ends"),
    ('NubH', 'max(BtnBackZ - BackWall - NubGap, 0 mm)', "nub height from the back wall's inside (built only when 0.1 or more; else the flat tab presses the button)"),
    # Chip pad and stop posts (Erik): the board rests on a pad under its ESP chip, so it sits at its drawn height
    # (USB-C flush, buttons clear of the wall), and two posts past its top end stop it when a plug is pushed in.
    ('ChipBoardT', '2.1 mm', 'Super Mini board + ESP chip (Erik measured)'),
    ('ChipFromEnd', '15 mm', "ESP chip centre from the board's USB-C end (Erik measured); centred across the board (photo)"),
    ('ChipW', '6.5 mm', 'ESP chip body, square, turned 45 degrees on the board (Erik measured: about 6.5)'),
    ('PadD', '4.2 mm', "chip pad diameter: the largest round pad that keeps 0.4 from the flap's slot (and 0.5 inside the chip)"),
    ('PadShift', '1.1 mm', "pad centre moved from the chip's centre toward the TX side, off the reset flap's slot"),
    ('PadX', 'XiaoX + XiaoH / 2 - PadShift', 'chip pad centre x'),
    ('PadY', 'XiaoY + ChipFromEnd', 'chip pad centre y'),
    ('PadTopZ', 'McuFront - ChipBoardT', 'chip pad top: on the chip with the board at its drawn height'),
    ('AntX0', '3.5 mm', "chip antenna's near end from the board's TX (pin 7) edge (Erik measured)"),
    ('AntX1', 'XiaoH - 7.7 mm', "chip antenna's far end from the board's TX edge (Erik measured: 7.7 from the pin 8 edge)"),
    ('StopY0', 'XiaoY + XiaoW + StopGap', "stop posts: StopGap past the board's top end"),
    ('BotStopY1', 'XiaoY', "bottom stops' face: the board's end, with the USB-C face flush with the case's edge"),
    ('BotStopTopZ', 'McuFront - McuPcbT + 0.5 mm', "bottom stops' top: they catch the back 0.5 of the board's edge, so its front corner clears them while it tilts in under the bridge"),
    ('StopTopZ', 'ShellH - MaskT - PanelT - Clear', "stop posts' top: Clear behind the panel's back (catches the board's whole edge)"),
    ('StopLX0', 'XiaoX', "left stop post: from the board's TX edge"),
    ('StopLX1', 'XiaoX + AntX0 - 0.6 mm', 'left stop post: to 0.6 short of the antenna'),
    ('StopLL', '2 mm', 'left stop post depth along the board'),
    ('StopRX0', 'XiaoX + XiaoH - 3.45 mm', 'right stop post: from here to the side wall (joins the wall step, clear of the antenna)'),
    ('StopRL', '1.2 mm', 'right stop post depth along the board (keeps 0.5 from the lower-right disc pocket)'),
]

cmds = []


def c(command, **params):
    cmds.append({"command": command, "params": params})


def rect(x0, y0, x1, y1):
    c("sketch.line", points=[[x0, y0], [x1, y0], [x1, y1], [x0, y1]], closed=True)


def rounded_rect(x0, y0, x1, y1, r, first_line):
    """Closed outline with expression corners, its corners rounded with radius r.
    first_line: the id number the sketch will give its first line (l1, l5, ...)."""
    rect(x0, y0, x1, y1)
    n = first_line
    c("sketch.fillet", points=[f"l{n}.start", f"l{n}.end", f"l{n + 1}.end", f"l{n + 2}.end"], radius=r)


def values():
    env = {"max": max, "min": min}
    for name, expr, _ in PARAMS:
        env[name] = eval(expr.replace(" mm", "").replace("mm", ""), {}, env)
    return env


v = values()   # parameter values: to decide which optional features to build, and to pick edges

UNITLESS = {"PicRatio"}   # SolidCraft reads a bare number as mm unless the unit is given as ""
for name, expr, comment in PARAMS:
    if name in UNITLESS:
        c("parameters.add", name=name, expression=expr, unit="", comment=comment)
    else:
        c("parameters.add", name=name, expression=expr, comment=comment)

SHELL = "Tray"
# Tray: a rounded block, hollowed from the front down to the back wall.
c("sketch.create", plane="XY", name="ShellOutline")
rounded_rect(0, 0, "CaseW", "CaseH", "CornerR", 1)
c("sketch.finish")
c("solid.extrude", distance="ShellH + SheetT", name="Shell", body_name=SHELL)
# Pocket for the sheet: inset by the lip, down to the rim (BondZ) where the mask and tape sit.
c("sketch.create", plane="XY", offset="ShellH + SheetT", name="SheetPocket")
rect("SheetLip", "SheetLip", "CaseW - SheetLip", "CaseH - SheetLip")   # square, like the sheet (Erik)
c("sketch.finish")
c("solid.extrude", distance="SheetT + MaskT + TapeT", direction="negative", operation="cut", targets=[SHELL],
  name="SheetPocketCut")

# Cavity: square inside (0.8 outer corners); full width in the chin, SideExtra narrower round the panel.
c("sketch.create", plane="XY", offset="BondZ", name="Cavity")
c("sketch.line", points=[["Wall", "ChinWall"], ["CaseW - Wall", "ChinWall"], ["CaseW - Wall", "ChinBoxTop"],
                         ["CaseW - Wall - SideExtra", "ChinBoxTop"], ["CaseW - Wall - SideExtra", "CaseH - Wall"],
                         ["Wall + SideExtra", "CaseH - Wall"], ["Wall + SideExtra", "ChinBoxTop"], ["Wall", "ChinBoxTop"]],
  closed=True)
c("sketch.finish")
c("solid.extrude", distance="InnerD - MaskT - TapeT", direction="negative", operation="cut", targets=[SHELL], name="Hollow")

# Flush disc pockets from the inside of the back wall, leaving MagSkin.
discs = [(x, y) for y in ("DiscLowY", "DiscMidY", "DiscTopY") for x in ("DiscInset", "CaseW - DiscInset")]
discs[1] = ("CaseW - DiscInset", "DiscLowYR")
c("sketch.create", plane="XY", offset="BackWall", name="MagnetPockets")
for i, (dx, dy) in enumerate(discs, start=1):
    c("sketch.circle.center", center=[dx, dy], diameter=8)
    c("sketch.dimension", entities=[f"c{i}"], type="diameter", value="MagD + MagGap")
c("sketch.finish")
c("solid.extrude", distance="MagT", direction="negative", operation="cut", targets=[SHELL], name="Pockets")


# Chin strip: a separate flat part (printed on the bed, so no overhang in the tray) under the sheet
# across the chin: tape area. Left of the cable fold it rises to just under the panel and stops its
# bottom edge (it lies at the panel's depth); under the fold and the board it stays low. A hole clears
# the adapter's inductor. It rests on a step cut into the bottom and left walls out to the lip (Erik), so it
# alone carries the sheet in the chin (the step faces up, so it prints). Glue it to the step.
def chin_outline(inset):
    x0, y0 = f"SheetLip + {inset}", f"SheetLip + {inset}"   # Erik: the step runs out to the lip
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
if v["NubH"] >= 0.1:   # else the flat tab presses the button
    c("sketch.create", plane="XY", offset="BackWall", name="ResetNub")
    rect("PinX - NubW / 2", "NubY - NubW / 2", "PinX + NubW / 2", "NubY + NubW / 2")
    c("sketch.finish")
    c("solid.extrude", distance="NubH", operation="join", targets=[SHELL], name="ResetNubJoin")
# Wire grooves along both pin rows (Erik): the wires reach the pins from the parts side.
c("sketch.create", plane="XY", offset="BackWall", name="WireGrooves")
rect("GrooveInX0", "GrooveInY0", "GrooveInX1", "GrooveY1")
rect("GrooveWallX0", "GrooveWallY0", "CaseW - Wall", "GrooveY1")
c("sketch.finish")
c("solid.extrude", distance="GrooveD", direction="negative", operation="cut", targets=[SHELL], name="WireGrooveCut")
# Chip pad (Erik): the board's ESP chip rests on it, so the board sits at its drawn height. A little off the
# chip's centre, toward the TX side, so it stands on solid wall beside the reset flap.
c("sketch.create", plane="XY", offset="BackWall", name="ChipPad")
c("sketch.circle.center", center=["PadX", "PadY"], diameter=3)
c("sketch.dimension", entities=["c1"], type="diameter", value="PadD")
c("sketch.finish")
c("solid.extrude", distance="PadTopZ - BackWall", operation="join", targets=[SHELL], name="ChipPadJoin")
# Stop posts (Erik): past the board's top end, one each side of its antenna; pushing a plug in pushes the board
# against them. The right one joins the side wall's step. The wires cross the top end between them.
c("sketch.create", plane="XY", offset="BackWall", name="StopPosts")
rect("StopLX0", "StopY0", "StopLX1", "StopY0 + StopLL")
rect("StopRX0", "StopY0", "CaseW - Wall", "StopY0 + StopRL")
c("sketch.finish")
c("solid.extrude", distance="StopTopZ - BackWall", operation="join", targets=[SHELL], name="StopPostsJoin")
# The side wall's thicker part (above ChinBoxTop) comes down to the right post's face, up to the rim, so the
# post does not stick out past it as a low ledge (Erik). Clear of the panel, which ends inside the wall.
if v["ChinBoxTop"] > v["StopY0"]:
    c("sketch.create", plane="XY", offset="BackWall", name="SideWallToPost")
    rect("CaseW - Wall - SideExtra", "StopY0", "CaseW - Wall", "ChinBoxTop")
    c("sketch.finish")
    c("solid.extrude", distance="BondZ - BackWall", operation="join", targets=[SHELL], name="SideWallToPostJoin")
# Bottom stops (Erik): the board's USB-C end rests on them, one each side of the USB-C notch (the notch cut
# trims them), so the board sits snug between them and the posts.
c("sketch.create", plane="XY", offset="BackWall", name="BottomStops")
rect("XiaoX", "ChinWall - 0.1 mm", "XiaoX + XiaoH", "BotStopY1")
c("sketch.finish")
c("solid.extrude", distance="BotStopTopZ - BackWall", operation="join", targets=[SHELL], name="BottomStopsJoin")

if v["BtnRecess"] > 1e-9:   # buttons taller than the room behind them: a pocket in the back wall
    c("sketch.create", plane="XY", offset="BackWall", name="ButtonRecess")
    for x in ("XiaoX + BtnFromSide", "XiaoX + XiaoH - BtnFromSide"):
        rect(f"{x} - BtnW / 2 - Clear", "XiaoY + BtnFromEnd - BtnL / 2 - Clear",
             f"{x} + BtnW / 2 + Clear", "XiaoY + BtnFromEnd + BtnL / 2 + Clear")
    c("sketch.finish")
    c("solid.extrude", distance="BtnRecess", direction="negative", operation="cut", targets=[SHELL], name="ButtonRecessCut")

# USB-C notch through the back and bottom walls (and the ledge): the receptacle's face is flush with
# the bottom edge and its body ends at the back face.
# In the cavity it is open to the front. In the bottom wall it is a hole that follows the shell's rounded shape
# (Erik, 2026-12-26: a bridge over the USB-C, in one piece with the tray): the board goes in tilted, USB-C first,
# then its top end drops behind the stop posts. Behind the connector's middle the back wall follows the shell too.
c("sketch.create", plane="XY", offset="UsbZ", name="UsbNotch")
rect("UsbCX - UsbW / 2 - UsbClear", "ChinWall", "UsbCX + UsbW / 2 + UsbClear", "XiaoY - UsbOver + UsbLen + Clear")
c("sketch.finish")
c("solid.extrude", distance="ShellH + SheetT - UsbZ", operation="cut", targets=[SHELL], name="UsbNotchCut")
c("solid.box", length="UsbW + 2 * UsbClear", width="ChinWall + 1.5 mm", height="BridgeSag",
  corner=["UsbCX - UsbW / 2 - UsbClear", "-1 mm", "UsbZ"], operation="cut", targets=[SHELL], name="UsbHoleMiddle")
c("solid.box", length="UsbW - 2 * UsbR", width="ChinWall + 1.5 mm", height="BridgeSag + UsbR + UsbClear",
  corner=["UsbCX - UsbW / 2 + UsbR", "-1 mm", "UsbZ"], operation="cut", targets=[SHELL], name="UsbHoleTop")
for side, x in (("L", "UsbCX - UsbW / 2 + UsbR"), ("R", "UsbCX + UsbW / 2 - UsbR")):
    c("solid.cylinder", base=[x, "-1 mm", "UsbZ + BridgeSag"], axis="Y", radius="UsbR + UsbClear",
      height="ChinWall + 1.5 mm", operation="cut", targets=[SHELL], name=f"UsbHoleRound{side}")
c("solid.box", length="UsbW - 2 * UsbR", width="XiaoY - UsbOver + UsbLen + Clear + 1 mm", height="UsbZ + 1 mm",
  corner=["UsbCX - UsbW / 2 + UsbR", "-1 mm", "-1 mm"], operation="cut", targets=[SHELL], name="UsbNotchFlat")
for side, x in (("L", "UsbCX - UsbW / 2 + UsbR"), ("R", "UsbCX + UsbW / 2 - UsbR")):
    c("solid.cylinder", base=[x, "-1 mm", "UsbZ"], axis="Y", radius="UsbR + UsbClear",
      height="XiaoY - UsbOver + UsbLen + Clear + 1 mm", operation="cut", targets=[SHELL], name=f"UsbNotchRound{side}")

c("solid.box", length="UsbW + 2 * UsbClear", width="TiltRelief + 0.5 mm", height="0.6 mm",
  corner=["UsbCX - UsbW / 2 - UsbClear", "XiaoY - UsbOver + UsbLen + Clear - 0.5 mm", "BackWall - 0.6 mm"],
  operation="cut", targets=[SHELL], name="UsbTiltRelief")

# A skin over the notch's footprint on the bed (Erik, 2026-12-20): it ties the corner piece between the
# notch and the side wall to the rest while printing, so it does not peel up; cut it away with a knife
# before the board goes in. Its own body, so the fit checks still see the case as assembled; the tray STL
# carries it.
c("solid.box", length="UsbW + 2 * UsbClear", width="XiaoY - UsbOver + UsbLen + Clear", height="UsbSkinT",
  corner=["UsbCX - UsbW / 2 - UsbClear", "0 mm", "0 mm"], operation="new", name="UsbSkinBox", body_name="UsbSkin")
c("solid.combine", target="UsbSkin", tools=[SHELL], operation="cut", keep_tools=True, name="UsbSkinTrim")   # to the notch's rounded corners

# Front: printed, in place of the acrylic sheet and its vinyl or painted border (Erik, 2026-12-29), so the window is
# open. An acrylic sheet of the same outline can still be cut by hand to acrylic_sheet.svg.
c("sketch.create", plane="XY", offset="ShellH", name="SheetOutline")
rect("SheetLip + SheetGap", "SheetLip + SheetGap", "CaseW - SheetLip - SheetGap", "CaseH - SheetLip - SheetGap")  # square (Erik)
c("sketch.finish")
c("solid.extrude", distance="SheetT", operation="new", name="Sheet", body_name="FrontSheet")
c("sketch.create", plane="XY", offset="ShellH", name="SheetWindow")
rect("WinX - WinGrow", "WinY", "WinX + WinW + WinGrow", "WinY + WinH")
c("sketch.finish")
c("solid.extrude", distance="SheetT", operation="cut", targets=["FrontSheet"], name="SheetWindowCut")
wx, wy, wz = v["WinX"] + v["WinW"] / 2, v["WinY"] + v["WinH"] / 2, v["ShellH"] + v["SheetT"]
wg = v["WinGrow"]
c("solid.chamfer", edges=[[wx, v["WinY"], wz], [wx, v["WinY"] + v["WinH"], wz], [v["WinX"] - wg, wy, wz],
                          [v["WinX"] + v["WinW"] + wg, wy, wz]], distance="WinChamfer", body="FrontSheet", name="WindowChamfer")
# Recess in its back, in the chin, over the ribbon's fold and the board (Erik). At the left it takes in the top 2.5
# of the chin strip's taller part: no tape there.
if v["RecessD"] > 1e-9:
    c("sketch.create", plane="XY", offset="ShellH", name="SheetRecess")
    rect("SheetLip + SheetGap + RecessSide", "LedgeTop", "CaseW - SheetLip - SheetGap - RecessSide", "LedgeTop + RecessH")
    c("sketch.finish")
    c("solid.extrude", distance="RecessD", operation="cut", targets=["FrontSheet"], name="SheetRecessCut")

# Foam ribs (Erik): two cross ribs from the back wall, each topped with a strip of foam tape that presses
# the panel forward onto the sheet: one just above the adapter and the board (the wires run above it),
# one above the MPU board (below the battery, which carries its own foam). They stop short of the discs
# and leave the right side open for the ribbon, wires and cables.
c("sketch.create", plane="XY", offset="BackWall", name="FoamRibs")
rect("RibLowX0", "RibLowY", "RibLowX1", "RibLowY + RibW")
rect("RibHiX0", "RibHiY", "RibHiX1", "RibHiY + RibW")
c("sketch.finish")
c("solid.extrude", distance="RibTopZ - BackWall", operation="join", targets=[SHELL], name="Ribs")

# Fit-check bodies (not printed): the adapter board with its inductor, the panel, the battery and the Super Mini.
c("solid.box", length="AdapterH", width="AdapterW", height="BoardT", corner=["AdX", "AdY", "BackWall - AdPocket"],
  operation="new", name="FitBoard", body_name="FitAdapter")
c("solid.box", length="IndW", width="IndW", height="IndT",
  corner=["AdX + IndFromEnd", "AdY + IndFromEdge", "BackWall - AdPocket + BoardT"],
  operation="join", targets=["FitAdapter"], name="FitInductor")
c("solid.box", length="PanelW", width="PanelH", height="PanelT", corner=["PanelX", "PanelY", "ShellH - MaskT - PanelT"],
  operation="new", name="FitPanelBox", body_name="FitPanel")
c("solid.box", length="BattL", width="BattH", height="BattT", corner=["BattX", "BattY", "BackWall"],
  operation="new", name="FitBatteryBox", body_name="FitBattery")
# The Super Mini: board (with its parts behind the panel), USB-C, both buttons and the underside parts, one fit body.
c("solid.box", length="XiaoH", width="XiaoW", height="XiaoBodyT", corner=["XiaoX", "XiaoY", "McuFront - XiaoBodyT"],
  operation="new", name="FitMcuBoard", body_name="FitMcu")
c("solid.box", length="UsbW - 2 * UsbR", width="UsbLen", height="XiaoT - McuPcbT",
  corner=["UsbCX - UsbW / 2 + UsbR", "XiaoY - UsbOver", "McuFront - XiaoT"], operation="join", targets=["FitMcu"], name="FitMcuUsb")
for side, x in (("L", "UsbCX - UsbW / 2 + UsbR"), ("R", "UsbCX + UsbW / 2 - UsbR")):   # its round ends
    c("solid.cylinder", base=[x, "XiaoY - UsbOver", "UsbZ"], axis="Y", radius="UsbR", height="UsbLen",
      operation="join", targets=["FitMcu"], name=f"FitMcuUsb{side}")
for side, x in (("A", "XiaoX + XiaoH - BtnFromSide"), ("B", "XiaoX + BtnFromSide")):
    c("solid.box", length="BtnW", width="BtnL", height="BtnT",
      corner=[f"{x} - BtnW / 2", "XiaoY + BtnFromEnd - BtnL / 2", "BtnBackZ"],
      operation="join", targets=["FitMcu"], name=f"FitMcuBtn{side}")
# The parts envelope is the antenna's height; over the pad there is only the chip. The chip rests on the pad:
# the fit body stops 0.01 short of it so the interference check does not count the touch.
c("solid.cylinder", base=["PadX", "PadY", "McuFront - XiaoBodyT - 0.1 mm"], radius="PadD / 2 + 0.1 mm",
  height="max(XiaoBodyT - ChipBoardT, 0 mm) + 0.11 mm", operation="cut", targets=["FitMcu"], name="FitMcuChip")
for grp in ("A", "B"):   # underside parts, toward the front (the panel's back above PanelY)
    c("solid.box", length=f"Under{grp}X1 - Under{grp}X0", width=f"Under{grp}Y1 - Under{grp}Y0", height="UnderT",
      corner=[f"XiaoX + XiaoH - Under{grp}X1", f"XiaoY + Under{grp}Y0", "McuFront"],
      operation="join", targets=["FitMcu"], name=f"FitMcuUnder{grp}")

# --- Edge finishing ------------------------------------------------------------------------------
# SolidCraft picks an edge by a point on it (plain numbers) and then keeps it by geometry, so these
# points come from the default parameter values and the fillets follow later changes. Each rounded
# outline is listed edge by edge: four straight edges and four corner arcs; the USB-C hole splits
# the bottom edge at the back face only.
W, H, R = v["CaseW"], v["CaseH"], v["CornerR"]
k = R * (1 - 1 / math.sqrt(2))                     # 45 degree point on a corner arc
notch_hi = v["UsbCX"] + v["UsbW"] / 2 + v["UsbClear"]


def outline(z):
    return [[W / 2, 0, z], [W / 2, H, z], [0, H / 2, z],
            [k, k, z], [W - k, k, z], [W - k, H - k, z], [k, H - k, z],
            [W, H / 2, z], [(notch_hi + W - R) / 2, 0, z]]


c("solid.fillet", edges=outline(0), radius="BackR", body=SHELL, name="BackEdgeFillet")
# Both sides of the reset flap's slot, on the back face (Erik): two straight edges and an arc each, and the slot's ends.
fx, fw, fs, fy, fe = v["PinX"], v["TabW"] / 2, v["SlotW"], v["TabFreeY"], v["TabFreeY"] + v["TabL"]
fm = (fy + fw + fe) / 2
c("solid.chamfer", edges=[[fx - fw, fm, 0], [fx + fw, fm, 0], [fx, fy, 0],
                          [fx - fw - fs, fm, 0], [fx + fw + fs, fm, 0], [fx, fy - fs, 0],
                          [fx - fw - fs / 2, fe, 0], [fx + fw + fs / 2, fe, 0]],
  distance="FlapChamfer", body=SHELL, name="FlapChamfer")
c("solid.fillet", edges=outline(v["ShellH"] + v["SheetT"])[:-1], radius="RimR", body=SHELL, name="LipFillet")
c("inspect.measure")

out = Path(__file__).with_name("magnet_case_acrylic_supermini.json")
out.write_text(json.dumps(cmds, indent=1) + "\n")
print(f"wrote {out} ({len(cmds)} commands, {len(PARAMS)} parameters)")

# The front on its own, turned over (not mirrored) so it lies on its flat front with a corner at the origin.
# Running export_sheet.json with solidcraft-cli writes front_sheet_printed.stl.
sheet = cmds[:-1] + [
    {"command": "solid.move", "params": {"bodies": ["FrontSheet"], "axis": [0, 1, 0], "angle": 180, "origin": [0, 0, 0],
                                         "translate": ["CaseW - SheetLip - SheetGap", "-(SheetLip + SheetGap)", "ShellH + SheetT"]}},
    {"command": "file.export_stl", "params": {"path": "front_sheet_printed.stl", "bodies": ["FrontSheet"], "flat_faces": "compact"}}]
sheet_out = Path(__file__).with_name("export_sheet.json")
sheet_out.write_text(json.dumps(sheet, indent=1) + "\n")
print(f"wrote {sheet_out}")

# Cut file for the sheet and its mask, seen from the back (the mask is painted on the back, so the
# window is mirrored left-right). Red: sheet outline. Blue: mask window. case/acrylic_template.py reads it.
ins = v["SheetLip"] + v["SheetGap"]                # the sheet sits in the lip's pocket
SW, SH = W - 2 * ins, H - 2 * ins                  # square sheet (Erik)
wx_back = SW - (v["WinX"] - ins) - v["WinW"]       # mirrored for the back, in sheet coordinates
wy_svg = SH - (v["WinY"] - ins) - v["WinH"]        # SVG y runs down
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{SW:.3f}mm" height="{SH:.3f}mm" viewBox="0 0 {SW:.3f} {SH:.3f}">\n'
       f'<!-- Acrylic-front case: sheet {SW:.2f} x {SH:.2f} mm, square corners, {v["SheetT"]:g} mm thick. Red: cut the sheet. '
       f'Blue: the mask window, {v["WinW"]:.2f} x {v["WinH"]:.2f} mm; seen from the back (mask on the back, window mirrored). '
       f'Generated by build_case.py. -->\n'
       f'<rect x="0" y="0" width="{SW:.3f}" height="{SH:.3f}" fill="none" stroke="#ff0000" stroke-width="0.01"/>\n'
       f'<rect x="{wx_back:.3f}" y="{wy_svg:.3f}" width="{v["WinW"]:.3f}" height="{v["WinH"]:.3f}" fill="none" '
       f'stroke="#0000ff" stroke-width="0.01"/>\n</svg>\n')
svg_out = Path(__file__).with_name("acrylic_sheet.svg")
svg_out.write_text(svg)
print(f"wrote {svg_out} (case {W:.2f} x {H:.2f}; sheet {SW:.2f} x {SH:.2f} square, window {v['WinW']:.2f} x {v['WinH']:.2f} at {wx_back:.2f}, {wy_svg:.2f} from the top left, seen from the back)")
