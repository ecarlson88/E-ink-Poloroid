"""Check the acrylic case's bond stack: the vinyl mask (on the whole back of the sheet) and the
tape lie on the tray's rim, rib and ledge, so the rim must stop MaskT + TapeT below the sheet
and the overall thickness stays SheetT + InnerD + BackWall (7.15).

    python3 check_acrylic_stack.py [magnet_case_acrylic_supermini.json]    (needs solidcraft-cli on PATH or CLI=...)
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

here = Path(__file__).parent
script = Path(sys.argv[1]) if len(sys.argv) > 1 else here / "magnet_case_acrylic_supermini.json"
cli = os.environ.get("CLI", "solidcraft-cli")
cmds = json.loads(script.read_text())
params = {c["params"]["name"]: c["params"]["expression"] for c in cmds if c["command"] == "parameters.add"}
env = {"max": max, "min": min}
for name, expr in params.items():
    env[name] = eval(expr.replace(" mm", "").replace("mm", ""), {}, env)
mask, tape = env.get("MaskT", 0.0), env.get("TapeT", 0.0)
with tempfile.TemporaryDirectory() as tmp:
    out = Path(tmp) / "res.json"
    subprocess.run([cli, "run", str(script), "--results", "--quiet", "--json-out", str(out)], check=True,
                   capture_output=True)
    measured = json.loads(out.read_text())[-1]["bodies"]
    bodies = {b["name"]: b["bbox"] for b in measured}
    sheet_faces = {b["name"]: b["faces"] for b in measured}["FrontSheet"]
tray_top, sheet_lo, sheet_hi = bodies["Tray"]["max"][2], bodies["FrontSheet"]["min"][2], bodies["FrontSheet"]["max"][2]
ok = True
inset = env.get("SheetLip", 0.0) + env.get("SheetGap", 0.0)
sheet_x0, sheet_y0 = bodies["FrontSheet"]["min"][0], bodies["FrontSheet"]["min"][1]
for what, got, want in (("lip top flush with the sheet face", tray_top, env["ShellH"] + env["SheetT"]),
                        ("sheet back", sheet_lo, env["ShellH"]), ("overall", sheet_hi, 7.15),
                        ("sheet inset from the left edge (lip + gap)", sheet_x0, 0.95),
                        ("sheet inset from the bottom edge (lip + gap)", sheet_y0, 0.95)):
    good = abs(got - want) < 0.01
    ok &= good
    print(f"{'ok  ' if good else 'FAIL'} {what}: {got:.3f} (want {want:.3f})")
# Erik: square acrylic (a plain box: 6 faces, no corner radius) and 0.8 outer corners on the tray.
for what, good, detail in (("square front with a chamfered window, no recess (6 + 4 + 4 faces)", sheet_faces == 14, f"{sheet_faces} faces"),
                           ("outer corner radius 0.8", abs(env["CornerR"] - 0.8) < 1e-9, f"CornerR {env['CornerR']:g}")):
    ok &= good
    print(f"{'ok  ' if good else 'FAIL'} {what}: {detail}")
# The chin strip (a separate flat part, printed on the bed): LedgeT thick, its top flush with the rim,
# stopping short of the USB-C notch; it rests on a step in the tray's bottom and left walls.
strip = bodies.get("ChinStrip")
if strip is None:
    ok = False
    print("FAIL chin strip: no ChinStrip body (the ledge must be a separate part to print without supports)")
else:
    notch_x0 = env["UsbCX"] - env["UsbW"] / 2 - env.get("UsbClear", env["Clear"])
    for what, got, want in (("chin strip bottom", strip["min"][2], env["ShellH"] - mask - tape - env["LedgeT"]),
                            ("chin strip top", strip["max"][2], env["ShellH"] - mask - tape)):
        good = abs(got - want) < 0.01
        ok &= good
        print(f"{'ok  ' if good else 'FAIL'} {what}: {got:.3f} (want {want:.3f})")
    # Erik (2026-12-19): the wall between the strip's step and the USB-C notch was a 0.1 fin; keep 1.0 of it.
    fin = notch_x0 - strip["max"][0]   # the step ends where the strip does
    good = fin >= 1.0 - 1e-6
    ok &= good
    print(f"{'ok  ' if good else 'FAIL'} chin strip ends at x {strip['max'][0]:.2f}; {fin:.2f} of wall between its step and the USB-C notch ({notch_x0:.2f}; want 1.00 or more)")
# Erik (adapter in the chin): case 1.5 wider each side (wider sheet) and the chin 1.5 taller than
# the 62.9 x 95.7 version; the adapter (FitAdapter, modelled for this check) lies in a back-wall
# pocket with its inductor wholly below the panel (FitPanel), and nothing overlaps.
tray = bodies["Tray"]
for what, got, want in (("case width", tray["max"][0] - tray["min"][0], 65.9),
                        ("case height", tray["max"][1] - tray["min"][1], 95.69 + 1.5),
                        ("sheet width", bodies["FrontSheet"]["max"][0] - sheet_x0, 64.0)):
    good = abs(got - want) < 0.02
    ok &= good
    print(f"{'ok  ' if good else 'FAIL'} {what}: {got:.2f} (want {want:.2f})")
ad, panel = bodies.get("FitAdapter"), bodies.get("FitPanel")
if ad is None or panel is None:
    ok = False
    print("FAIL fit bodies: FitAdapter and FitPanel must be modelled")
else:
    # Erik (2026-12-18): the adapter's pocket was tight; 0.2 longer and wider (0.3 each side of the board)
    good = abs(env.get("AdGap", 0) - 0.3) < 1e-9 and env["AdX"] - env["AdGap"] >= env["Wall"] - 1e-6 \
        and env["AdY"] - env["AdGap"] >= env["ChinWall"] - 1e-6
    ok &= good
    print(f"{'ok  ' if good else 'FAIL'} adapter pocket {env['AdapterH'] + 2 * env['AdGap']:.2f} x {env['AdapterW'] + 2 * env['AdGap']:.2f} "
          f"({env['AdGap']:.2f} each side of the board; want 0.30, inside the walls)")
    skin = ad["min"][2]
    good = skin >= 0.4 - 1e-6
    ok &= good
    print(f"{'ok  ' if good else 'FAIL'} back wall under the adapter pocket: {skin:.2f} (want 0.40 or more)")
    ind_top_y = ad["min"][1] + env["IndFromEdge"] + env["IndW"]
    good = ind_top_y + env["Clear"] <= panel["min"][1] + 1e-6
    ok &= good
    print(f"{'ok  ' if good else 'FAIL'} inductor top {ind_top_y:.2f} + clearance below the panel's bottom edge {panel['min'][1]:.2f}")
    good = ad["max"][2] <= env["ShellH"] - mask - 0.2 + 1e-6
    ok &= good
    print(f"{'ok  ' if good else 'FAIL'} inductor face {ad['max'][2]:.2f}, 0.2 or more behind the mask ({env['ShellH'] - mask:.2f})")
    fold_room = env["PanelY"] - env["LedgeTop"] - env["Clear"]   # strip's low part to the panel, less clearance
    good = fold_room >= 2.5 - 1e-6   # Erik: 2 mm was snug for the cable fold
    ok &= good
    print(f"{'ok  ' if good else 'FAIL'} room for the cable fold under the panel: {fold_room:.2f} (want 2.5 or more)")
# Super Mini (build_case.py): the board is modelled (FitMcu: board, USB-C and
# buttons), so the interference probe covers it; here its USB-C must stay inside the back face (nothing
# toward the fridge) and its buttons must leave the back wall (or the recess cut for them) at least 0.4.
if "supermini" in script.name:
    mcu = bodies.get("FitMcu")
    if mcu is None:
        ok = False
        print("FAIL Super Mini: no FitMcu body (the board must be modelled for the fit checks)")
    else:
        good = mcu["min"][2] >= -1e-6
        ok &= good
        print(f"{'ok  ' if good else 'FAIL'} Super Mini back (USB-C) at z {mcu['min'][2]:.2f}, inside the back face (want 0 or more)")
        good = -1e-6 <= mcu["min"][1] <= 0.5   # a plug still seats with the face up to 0.5 inside the edge
        ok &= good
        print(f"{'ok  ' if good else 'FAIL'} USB-C face {mcu['min'][1]:.2f} inside the bottom edge (want 0 to 0.5)")
        good = abs(env.get("UsbClear", env["Clear"]) - 0.2) < 1e-9   # Erik (2026-12-18): 0.1 narrower each side
        ok &= good
        print(f"{'ok  ' if good else 'FAIL'} USB-C notch {env.get('UsbClear', env['Clear']):.2f} each side of the receptacle (want 0.20)")
        usb_pts = [("bottom wall 0.25 beside the USB-C", "inside", [env["UsbCX"] - env["UsbW"] / 2 - 0.25, env["ChinWall"] / 2, 3.0]),
                    ("USB-C notch 0.15 beside the receptacle", "outside", [env["UsbCX"] + env["UsbW"] / 2 + 0.15, env["ChinWall"] / 2, env["McuFront"] - env["XiaoT"] / 2 - env["McuPcbT"] / 2])]
        # Erik (2026-12-26): the notch's lower corners follow the connector's rounded ones, UsbClear off them.
        usb_r = (env["XiaoT"] - env["McuPcbT"]) / 2
        usb_z = env["McuFront"] - env["McuPcbT"] - usb_r
        for side, s in (("left", -1), ("right", 1)):
            cx = env["UsbCX"] + s * (env["UsbW"] / 2 - usb_r)
            for d, want in ((0.15, "outside"), (0.25, "inside")):
                for where, py in (("in the bottom wall", 0.9), ("in the back wall", 5.0)):
                    k = (usb_r + d) * 0.5 ** 0.5
                    usb_pts.append((f"tray {d} off the connector's lower {side} corner, {where}", want, [cx + s * k, py, usb_z - k]))
        # Erik (2026-12-20): the corner piece between the USB-C notch and the side wall peels up while printing
        # (cold garage); a 0.1 skin fills the notch on the bed, tying it to the rest, and is cut away after.
        skin = bodies.get("UsbSkin")
        half = env["UsbW"] / 2 - usb_r + ((usb_r + env["UsbClear"]) ** 2 - (usb_z - 0.1) ** 2) ** 0.5   # the notch's, at the skin's top
        nx0, nx1 = env["UsbCX"] - half, env["UsbCX"] + half
        ntop = env["XiaoY"] - env["UsbOver"] + env["UsbLen"] + env["Clear"]
        good = bool(skin) and abs(skin["min"][2]) < 1e-6 and abs(skin["max"][2] - 0.1) < 1e-6
        ok &= good
        print(f"{'ok  ' if good else 'FAIL'} USB-C notch skin on the bed: " + (f"z {skin['min'][2]:.2f} to {skin['max'][2]:.2f} (want 0 to 0.10)" if skin else "no UsbSkin body"))
        good = bool(skin) and abs(skin["min"][0] - nx0) < 1e-3 and abs(skin["max"][0] - nx1) < 1e-3 and abs(skin["min"][1]) < 1e-6 and abs(skin["max"][1] - ntop) < 1e-6
        ok &= good
        print(f"{'ok  ' if good else 'FAIL'} skin fills the notch wall to wall: " + (f"x {skin['min'][0]:.2f} to {skin['max'][0]:.2f}, y {skin['min'][1]:.2f} to {skin['max'][1]:.2f} (want x {nx0:.2f} to {nx1:.2f}, y 0 to {ntop:.2f})" if skin else "no UsbSkin body"))
        # Erik (2026-12-19): the 1.0 bottom wall printed poorly by the USB-C; 1.5, the USB-C recessed to suit.
        good = env["ChinWall"] >= 1.5 - 1e-6
        ok &= good
        print(f"{'ok  ' if good else 'FAIL'} bottom wall {env['ChinWall']:.2f} (want 1.50 or more)")
        # Erik (2026-12-19): the chin strip's step runs out to the lip, so the strip alone carries the sheet in the chin
        # (no tray rim beside it) and has more area to glue; the lip still frames the sheet.
        if strip is not None:
            lip = env["SheetLip"] + env.get("StripGap", 0.1)
            good = abs(strip["min"][1] - lip) < 0.01 and abs(strip["min"][0] - lip) < 0.01
            ok &= good
            print(f"{'ok  ' if good else 'FAIL'} chin strip out to the lip: from x {strip['min'][0]:.2f}, y {strip['min'][1]:.2f} (want {lip:.2f}, the lip + fit gap)")
        zs = env["BondZ"] - env["LedgeT"] / 2
        usb_pts += [("bottom lip beside the chin strip", "inside", [20, env["SheetLip"] - 0.1, zs]),
                    ("step at the bottom, just inside the lip (no tray rim)", "outside", [20, env["SheetLip"] + 0.05, zs]),
                    ("step at the left, just inside the lip (no tray rim)", "outside", [env["SheetLip"] + 0.05, 5.0, zs]),
                    ("left lip beside the chin strip", "inside", [env["SheetLip"] - 0.1, 5.0, zs]),
                    ("bottom wall under the step", "inside", [20, env["SheetLip"] + 0.05, env["BondZ"] - env["LedgeT"] - 0.1]),
                    ("wall between the chin strip's step and the USB-C notch", "inside",
                     [env["UsbCX"] - env["UsbW"] / 2 - env["UsbClear"] - 0.5, (env["SheetLip"] + env["ChinWall"]) / 2, zs])]
        good = env["XiaoY"] >= env["ChinWall"] + env["Clear"] - 1e-6
        ok &= good
        print(f"{'ok  ' if good else 'FAIL'} board end {env['XiaoY']:.2f} from the bottom edge, clear of the {env['ChinWall']:g} wall")
        # Erik: the MPU board goes in the middle, between the two foam ribs, with Clear each side.
        strip = env["RibHiY"] - env["RibLowY"] - env["RibW"]
        need = env.get("MpuW", 15.7) + 2 * env["Clear"]
        good = strip >= need - 1e-6
        ok &= good
        print(f"{'ok  ' if good else 'FAIL'} strip between the ribs for the MPU board: {strip:.2f} (want {need:.2f} or more)")
        good = abs(env["PanelY"] - 9.1) < 1e-6   # Erik's chin: the sheet and its template stay as cut
        ok &= good
        print(f"{'ok  ' if good else 'FAIL'} panel's bottom edge at {env['PanelY']:.2f} (want 9.10, as the XIAO case)")
        # Parts on the board's underside that sit behind the panel: room left to the panel's back (model's 1.0
        # panel; the real one, PanelTMeas, leaves 0.1 more).
        if "UnderT" in env:
            behind = env["XiaoY"] + env["UnderBY1"] > env["PanelY"]
            room = env["XiaoGap"] - env["UnderT"]
            good = (not behind) or room >= 0.1 - 1e-6
            ok &= good
            print(f"{'ok  ' if good else 'FAIL'} underside parts behind the panel: {room:.2f} to its back (want 0.10 or more)"
                  if behind else "ok   underside parts all below the panel")
        else:
            ok = False
            print("FAIL Super Mini: underside parts not modelled (UnderT)")
        skin_btn = env["BackWall"] - env.get("BtnRecess", 0.0)
        good = skin_btn >= 0.4 - 1e-6
        ok &= good
        print(f"{'ok  ' if good else 'FAIL'} back wall behind the buttons: {skin_btn:.2f} (want 0.40 or more)")
good = abs(tape - 0.15) < 1e-9   # Erik's tape: 3M 9448A, 0.15 thick
ok &= good
print(f"{'ok  ' if good else 'FAIL'} tape thickness {tape:g} (3M 9448A: 0.15)")
# Foam ribs (Erik): rib tops sit FoamT - FoamSquash behind the real panel's back, so 1 mm foam is squeezed.
need = ("RibTopZ", "RibLowX0", "RibLowX1", "RibLowY", "RibHiX0", "RibHiX1", "RibHiY", "RibW")
rib_pts = list(globals().get("usb_pts", []))
if all(n in env for n in need):
    want_top = env["ShellH"] - mask - env["PanelTMeas"] - env["FoamT"] + env["FoamSquash"]
    good = abs(env["RibTopZ"] - want_top) < 1e-6 and env["FoamSquash"] > 0
    ok &= good
    print(f"{'ok  ' if good else 'FAIL'} rib top {env['RibTopZ']:.2f}: {env['FoamT']:g} foam squeezed {env['FoamSquash']:g} against the panel's back")
    disc_edge = env["DiscInset"] + (env["MagD"] + env["MagGap"]) / 2
    good = env["RibLowX0"] >= disc_edge + 0.3 and env["RibHiX0"] >= disc_edge + 0.3 and env["RibHiX1"] <= env["CaseW"] - disc_edge - 0.3
    ok &= good
    print(f"{'ok  ' if good else 'FAIL'} ribs clear of the disc pockets (x {env['RibHiX0']:.2f} to {env['RibHiX1']:.2f}; discs end at {disc_edge:.2f})")
    for n in ("Low", "Hi"):
        x, y = (env[f"Rib{n}X0"] + env[f"Rib{n}X1"]) / 2, env[f"Rib{n}Y"] + env["RibW"] / 2
        rib_pts += [(f"{n.lower()} rib: point 0.05 below its top", "inside", [x, y, env["RibTopZ"] - 0.05]),
                    (f"{n.lower()} rib: point 0.05 above its top", "outside", [x, y, env["RibTopZ"] + 0.05])]
else:
    ok = False
    print("FAIL foam ribs: parameters missing (" + ", ".join(n for n in need if n not in env) + ")")
# Super Mini: a flexing tab in the back wall (Erik: "a cutout around the button that flexes in") presses the
# reset button through a nub on its inside, in place of the pinhole. Hinge at the top; its free end is the top
# of the USB-C notch (Erik: no thin wall left between them); the nub stops 0.2 to 0.5 short of the button so the
# flush tab never presses it.
if "supermini" in script.name:
    need = ("TabW", "TabL", "SlotW", "TabFreeY", "NubW", "NubH", "BtnBackZ")
    if all(n in env for n in need):
        notch_top = env["XiaoY"] - env["UsbOver"] + env["UsbLen"] + env["Clear"]
        web = env["TabFreeY"] - env["SlotW"] - notch_top
        good = web >= 0.8 - 1e-6   # Erik (2026-12-19): no cut into the notch; 0.6 wall, then 0.8 with the 0.4 slot
        ok &= good
        print(f"{'ok  ' if good else 'FAIL'} wall {web:.2f} between the USB-C notch (top {notch_top:.2f}) and the slot under the tab's free end (want 0.80 or more)")
        hinge = env["TabFreeY"] + env["TabL"] - env["PinY"]
        good = hinge >= 7.5 - 1e-6
        ok &= good
        print(f"{'ok  ' if good else 'FAIL'} hinge {hinge:.2f} above the button (want 7.5 or more, for a light press)")
        nub_y = env.get("NubY", env["PinY"])
        plunger = 1.6   # Erik (2026-12-18): the button's plunger is 1.6 across
        over = min(nub_y + env["NubW"] / 2, env["PinY"] + plunger / 2) - max(nub_y - env["NubW"] / 2, env["PinY"] - plunger / 2)
        good = over >= 0.8 - 1e-6
        ok &= good
        print(f"{'ok  ' if good else 'FAIL'} nub overlaps the 1.6 plunger by {over:.2f} along the board (want 0.80 or more)")
        r = env["TabW"] / 2
        corner = ((env["NubW"] / 2) ** 2 + (env["TabFreeY"] + r - (nub_y - env["NubW"] / 2)) ** 2) ** 0.5
        good = corner <= r - 0.1 + 1e-6
        ok &= good
        print(f"{'ok  ' if good else 'FAIL'} nub's lower corners {r - corner:.2f} inside the tab's round end (want 0.10 or more)")
        nub = env["NubH"] if env["NubH"] >= 0.1 else 0.0   # build_case.py builds the nub only from 0.1
        gap = env["BtnBackZ"] - (env["BackWall"] - env.get("BtnRecess", 0.0)) - nub
        good = 0.2 - 1e-6 <= gap <= 0.5 + 1e-6
        ok &= good
        what = f"nub {nub:.2f} tall" if nub else "no nub (the flat tab presses)"
        print(f"{'ok  ' if good else 'FAIL'} {what}, {gap:.2f} short of the button at rest (want 0.20 to 0.50)")
        good = "ReliefD" not in env   # Erik (2026-12-18): square slot ends at the hinge, no round reliefs
        ok &= good
        print(f"{'ok  ' if good else 'FAIL'} slots end square at the hinge (no round reliefs)")
        mid = env["TabFreeY"] + env["TabL"] / 2
        rib_pts += [("flap slot", "outside", [env["PinX"] - env["TabW"] / 2 - env["SlotW"] / 2, mid, env["BackWall"] / 2]),
                    ("flap tab", "inside", [env["PinX"], mid, env["BackWall"] / 2]),
                    ("wall between the USB-C notch and the tab's slot", "inside", [env["PinX"] + 0.3, notch_top + web / 2, env["BackWall"] / 2]),
                    # Erik: a U-shaped tab (round free end); the wall stays where a square end's corner would be cut
                    ("wall beside the tab's round end", "inside",
                     [env["PinX"] + env["TabW"] / 2 - 0.2, env["TabFreeY"] - env["SlotW"] / 2, env["BackWall"] / 2]),
                    ("tab's round end, near its tip", "inside", [env["PinX"], env["TabFreeY"] + 0.3, env["BackWall"] / 2]),
                    ("slot round the tab's end, at 45 degrees", "outside",
                     [env["PinX"] + (env["TabW"] / 2 + env["SlotW"] / 2) * 0.7071, env["TabFreeY"] + env["TabW"] / 2 - (env["TabW"] / 2 + env["SlotW"] / 2) * 0.7071, env["BackWall"] / 2]),
                    ("wall just past the slot's square hinge end", "inside",
                     [env["PinX"] - env["TabW"] / 2 - env["SlotW"] / 2, env["TabFreeY"] + env["TabL"] + 0.1, env["BackWall"] / 2]),
                    ("slot just short of its hinge end", "outside",
                     [env["PinX"] - env["TabW"] / 2 - env["SlotW"] / 2, env["TabFreeY"] + env["TabL"] - 0.1, env["BackWall"] / 2])]
        # Wire grooves along both pin rows (Erik): as deep as the adapter's pocket, 0.4 or more of wall under them,
        # the wall-side one clear of the flap's hinge.
        if "GrooveD" in env:
            skin = env["BackWall"] - env["GrooveD"]
            good = skin >= 0.4 - 1e-6 and abs(env["GrooveD"] - env["AdPocket"]) < 1e-9
            ok &= good
            print(f"{'ok  ' if good else 'FAIL'} wire grooves {env['GrooveD']:.2f} deep (the adapter pocket's), {skin:.2f} of wall under them (want 0.40 or more)")
            web = env["GrooveWallY0"] - (env["TabFreeY"] + env["TabL"])
            good = web >= 0.5 - 1e-6
            ok &= good
            print(f"{'ok  ' if good else 'FAIL'} wall-side groove {web:.2f} above the flap's slot ends (want 0.50 or more)")
            zin, zfloor = env["BackWall"] - env["GrooveD"] / 2, env["BackWall"] - env["GrooveD"] - 0.05
            xin = env["XiaoX"] + env["PinRow"]
            xw = env["XiaoX"] + env["XiaoH"] - env["PinRow"]
            for n, y in (("pin 2", env["XiaoY"] + 1.2 + 3 * 2.54), ("pin 7", env["XiaoY"] + 1.2 + 8 * 2.54)):
                rib_pts += [(f"adapter-side groove at {n}", "outside", [xin, y, zin]),
                            (f"floor under the adapter-side groove at {n}", "inside", [xin, y, zfloor])]
            y8 = env["XiaoY"] + 1.2 + 8 * 2.54
            rib_pts += [("wall-side groove at pin 8", "outside", [xw, y8, zin]),
                        ("floor under the wall-side groove at pin 8", "inside", [xw, y8, zfloor]),
                        ("back wall beside the flap's hinge (no groove)", "inside",
                         [xw, env["TabFreeY"] + env["TabL"] - 2, zin])]
        else:
            ok = False
            print("FAIL Super Mini: no wire grooves (GrooveD)")
        # Erik: a raised pad under the ESP chip holds the board at its height (USB-C flush, buttons clear), and
        # posts past the board's top end stop it when a plug is pushed in.
        need = ("ChipBoardT", "ChipFromEnd", "ChipW", "PadD", "PadX", "PadY", "PadTopZ",
                "StopTopZ", "StopY0", "StopLX0", "StopLX1", "StopLL", "StopRX0", "StopRL", "AntX0", "AntX1")
        if all(n in env for n in need):
            good = abs(env["PadTopZ"] - (env["McuFront"] - env["ChipBoardT"])) < 1e-6 and env["PadTopZ"] > env["BackWall"]
            ok &= good
            print(f"{'ok  ' if good else 'FAIL'} chip pad {env['PadTopZ'] - env['BackWall']:.2f} tall, its top on the chip "
                  f"(board + chip {env['ChipBoardT']:g})")
            cx, cy = env["XiaoX"] + env["XiaoH"] / 2, env["XiaoY"] + env["ChipFromEnd"]
            reach = abs(env["PadX"] - cx) + abs(env["PadY"] - cy) + env["PadD"] / 2 * 2 ** 0.5   # chip turned 45 degrees
            margin = env["ChipW"] / 2 ** 0.5 - reach
            good = margin >= 0.5 - 1e-6   # the chip's place is measured (Erik, 2026-12-18)
            ok &= good
            print(f"{'ok  ' if good else 'FAIL'} chip pad {margin:.2f} inside the chip's outline (want 0.50 or more: the chip's place is measured)")
            sx0, sy1 = env["PinX"] - env["TabW"] / 2 - env["SlotW"], env["TabFreeY"] + env["TabL"]   # left slot, square top end
            dx = max(sx0 - env["PadX"], 0.0)
            dy = max(env["PadY"] - sy1, 0.0)
            d_slot = (dx * dx + dy * dy) ** 0.5 - env["PadD"] / 2
            good = d_slot >= 0.4 - 1e-6
            ok &= good
            print(f"{'ok  ' if good else 'FAIL'} chip pad on solid wall: {d_slot:.2f} from the flap's slot (want 0.40 or more)")
            panel_back = env["ShellH"] - mask - env["PanelT"]
            fwd_pcb_back = env["McuFront"] + env["XiaoGap"] - env["McuPcbT"]   # board pushed fully forward, onto the panel
            catch = env["StopTopZ"] - fwd_pcb_back
            good = env["StopTopZ"] <= panel_back - env["Clear"] + 1e-6 and catch >= 0.5 - 1e-6
            ok &= good
            print(f"{'ok  ' if good else 'FAIL'} stop posts: top {env['StopTopZ']:.2f}, {panel_back - env['StopTopZ']:.2f} behind the panel; "
                  f"catch the board's edge by {catch:.2f} even pushed forward (want 0.50 or more)")
            # Erik (2026-12-19): snug along its length, between the posts and the bottom: bottom stops hold the board's
            # end where the USB-C face is flush with the edge, and the posts leave StopGap (0.1) in all.
            bot = env.get("BotStopY1", env["ChinWall"])
            play = env["StopY0"] - env["XiaoW"] - bot
            good = abs(bot - env["XiaoY"]) < 1e-6 and 0.05 - 1e-6 <= play <= 0.1 + 1e-6
            ok &= good
            print(f"{'ok  ' if good else 'FAIL'} board's travel along its length: {play:.2f} (want 0.05 to 0.10), "
                  f"bottom stops at {bot:.2f} (want {env['XiaoY']:.2f}: the board's end, so the USB-C face stays where it is drawn)")
            if "BotStopY1" in env:
                notch0, notch1 = env["UsbCX"] - env["UsbW"] / 2 - env["UsbClear"], env["UsbCX"] + env["UsbW"] / 2 + env["UsbClear"]
                ym = (env["ChinWall"] + env["BotStopY1"]) / 2
                rib_pts += [("left bottom stop", "inside", [(env["XiaoX"] + notch0) / 2, ym, env["BotStopTopZ"] - 0.05]),
                            ("right bottom stop", "inside", [(notch1 + env["XiaoX"] + env["XiaoH"]) / 2, ym, env["BotStopTopZ"] - 0.05]),
                            ("above the left bottom stop", "outside", [(env["XiaoX"] + notch0) / 2, ym, env["BotStopTopZ"] + 0.05]),
                            ("USB-C notch past the bottom stops", "outside", [env["UsbCX"], ym, 2.0])]
            ant0, ant1 = env["XiaoX"] + env["AntX0"], env["XiaoX"] + env["AntX1"]
            good = env["StopLX1"] <= ant0 - 0.5 + 1e-6 and env["StopRX0"] >= ant1 + 0.5 - 1e-6
            ok &= good
            print(f"{'ok  ' if good else 'FAIL'} stop posts beside the antenna ({ant0:.2f} to {ant1:.2f}): left ends {env['StopLX1']:.2f}, right starts {env['StopRX0']:.2f}")
            dcx, dcy, dr = env["CaseW"] - env["DiscInset"], env["DiscLowYR"], (env["MagD"] + env["MagGap"]) / 2
            nx = min(max(dcx, env["StopRX0"]), env["CaseW"] - env["Wall"])
            ny = min(max(dcy, env["StopY0"]), env["StopY0"] + env["StopRL"])
            web = ((dcx - nx) ** 2 + (dcy - ny) ** 2) ** 0.5 - dr
            good = web >= 0.5 - 1e-6
            ok &= good
            print(f"{'ok  ' if good else 'FAIL'} right stop post {web:.2f} from the lower-right disc pocket (want 0.50 or more)")
            # Erik (2026-12-19): the right post ran 0.2 past the side wall's step (ChinBoxTop) as a low ledge; the
            # wall now comes down to the post's face, up to the rim.
            wx = env["CaseW"] - env["Wall"] - env["SideExtra"] / 2
            rib_pts += [("side wall down to the right post's face, near the rim", "inside", [wx, env["StopY0"] + 0.1, env["BondZ"] - 0.1]),
                        ("past the right post's face (open)", "outside", [wx, env["StopY0"] - 0.05, env["BondZ"] - 0.1])]
            zs = env["StopTopZ"]
            lx, rx2 = (env["StopLX0"] + env["StopLX1"]) / 2, (env["StopRX0"] + env["XiaoX"] + env["XiaoH"]) / 2
            rib_pts += [("chip pad, 0.05 below its top", "inside", [env["PadX"], env["PadY"], env["PadTopZ"] - 0.05]),
                        ("chip pad, 0.05 above its top", "outside", [env["PadX"], env["PadY"], env["PadTopZ"] + 0.05]),
                        ("left stop post, 0.05 below its top", "inside", [lx, env["StopY0"] + env["StopLL"] / 2, zs - 0.05]),
                        ("left stop post, 0.05 above its top", "outside", [lx, env["StopY0"] + env["StopLL"] / 2, zs + 0.05]),
                        ("right stop post, 0.05 below its top", "inside", [rx2, env["StopY0"] + env["StopRL"] / 2, zs - 0.05]),
                        ("right stop post, 0.05 above its top", "outside", [rx2, env["StopY0"] + env["StopRL"] / 2, zs + 0.05]),
                        ("wire gap between the posts, past the antenna", "outside",
                         [(ant0 + ant1) / 2, env["StopY0"] + 0.5, env["BackWall"] + 0.5])]
        else:
            ok = False
            print("FAIL Super Mini: no chip pad or stop posts (" + ", ".join(n for n in need if n not in env) + ")")
        if nub:
            rib_pts += [("nub, 0.05 below its top", "inside", [env["PinX"], env["PinY"], env["BackWall"] + nub - 0.05]),
                        ("nub, 0.05 above its top", "outside", [env["PinX"], env["PinY"], env["BackWall"] + nub + 0.05])]
    else:
        ok = False
        print("FAIL Super Mini flap: parameters missing (" + ", ".join(n for n in need if n not in env) + ")")
# Erik (2026-12-26): a bridge over the USB-C, in one piece with the tray, closes the gap to the acrylic. It follows
# the shell's round shape, 0.3 in front of it (a printed bridge sags) and 0.2 beside it.
r = (env["XiaoT"] - env["McuPcbT"]) / 2
usb_front = env["McuFront"] - env["McuPcbT"]
zc, y = usb_front - r, env["ChinWall"] / 2
if "UsbBridge" in bodies:
    ok = False
    print("FAIL USB-C bridge: still a separate part")
rib_pts += [("bridge, 0.25 in front of the USB-C", "outside", [env["UsbCX"], y, usb_front + 0.25]),
            ("bridge, 0.35 in front of the USB-C", "inside", [env["UsbCX"], y, usb_front + 0.35]),
            ("bridge, just under the rim", "inside", [env["UsbCX"], env["ChinWall"] - 0.1, env["BondZ"] - 0.1]),
            ("lip in front of the sheet's edge over the USB-C", "inside", [env["UsbCX"], env["SheetLip"] - 0.1, env["ShellH"] + 0.2]),
            ("behind the bridge the notch is open to the front", "outside", [env["UsbCX"], env["ChinWall"] + 0.1, env["BondZ"] - 0.1])]
for side, s in (("left", -1), ("right", 1)):
    cx, k = env["UsbCX"] + s * (env["UsbW"] / 2 - r), 0.5 ** 0.5
    for d, want in ((0.17, "outside"), (0.35, "inside")):
        rib_pts.append((f"bridge {d} off the connector's upper {side} corner", want, [cx + s * (r + d) * k, y, zc + (r + d) * k]))
# Erik (2026-12-29): the front is printed in place of the acrylic and its vinyl: the window is open right through,
# with a 0.6 chamfer on its front edge.
sheet_pts = []
# Erik (2026-12-29): that window 0.6 wider at the left and the right than the acrylic's mask window (50.6 x 67.47).
wx0, wy0, wx1, wy1 = env["WinX"] - 0.6, env["WinY"], env["WinX"] + env["WinW"] + 0.6, env["WinY"] + env["WinH"]
zm, zf = env["ShellH"] + 0.2, env["ShellH"] + env["SheetT"] - 0.05   # behind the chamfer; just behind the front face
for n, x, y, sx, sy in (("bottom left", wx0, wy0, 1, 1), ("top right", wx1, wy1, -1, -1)):
    sheet_pts += [(f"window open at its {n} corner", "outside", [x + 0.1 * sx, y + 0.1 * sy, zm]),
                  (f"border beside the window, {n}", "inside", [x - 0.1 * sx, y + 0.1 * sy, zm]),
                  (f"border past the window, {n}", "inside", [x + 0.1 * sx, y - 0.1 * sy, zm]),
                  (f"chamfer on the window's side, {n}", "outside", [x - 0.45 * sx, y + 5 * sy, zf]),
                  (f"border beside the chamfer, {n}", "inside", [x - 0.65 * sx, y + 5 * sy, zf]),
                  (f"chamfer on the window's end, {n}", "outside", [x + 5 * sx, y - 0.45 * sy, zf]),
                  (f"border past the chamfer, {n}", "inside", [x + 5 * sx, y - 0.65 * sy, zf])]
# Erik (2026-12-29): no recess in its back after all: full thickness over the ribbon and the board in the chin.
for n, x in (("left", inset + 5), ("middle", env["CaseW"] / 2), ("right", env["CaseW"] - inset - 5)):
    sheet_pts.append((f"full thickness in the chin, {n}", "inside", [x, env["LedgeTop"] + 5, env["ShellH"] + 0.05]))
# Erik (2026-12-26): the magnet pockets 0.2 wider (8.4 for the 8 mm discs).
for row, dy in (("lower", env["DiscLowY"]), ("middle", env["DiscMidY"]), ("top", env["DiscTopY"])):
    for side, dx, s in (("left", env["DiscInset"], 1), ("right", env["CaseW"] - env["DiscInset"], -1)):
        yy = env["DiscLowYR"] if (row, side) == ("lower", "right") else dy
        for rad, want in ((4.15, "outside"), (4.25, "inside")):
            rib_pts.append((f"{row} {side} magnet pocket, {rad} from its centre", want,
                            [dx + s * rad * 0.8, yy + rad * 0.6, env["BackWall"] - 0.1]))
# Erik (2026-12-26): a small chamfer (0.3) on the back face, on the reset flap's edge and on the wall's round it.
hw, sw, yf = env["TabW"] / 2, env["SlotW"], env["TabFreeY"]
good = sw >= 0.6 - 1e-9   # Erik (2026-12-26): the 0.4 slot squished closed on the printed magnet
ok &= good
print(f"{'ok  ' if good else 'FAIL'} slot round the reset flap {sw:.2f} wide (want 0.60 or more)")
ym, ye = yf + env["TabL"] * 0.6, yf + env["TabL"]
for n, px, py, dx, dy in (("flap's left edge", env["PinX"] - hw, ym, 1, 0), ("flap's right edge", env["PinX"] + hw, ym, -1, 0),
                          ("flap's free end", env["PinX"], yf, 0, 1), ("wall left of the flap", env["PinX"] - hw - sw, ym, -1, 0),
                          ("wall right of the flap", env["PinX"] + hw + sw, ym, 1, 0), ("wall below the flap", env["PinX"], yf - sw, 0, -1),
                          ("wall past the left slot's end", env["PinX"] - hw - sw / 2, ye, 0, 1),
                          ("wall past the right slot's end", env["PinX"] + hw + sw / 2, ye, 0, 1)):
    rib_pts += [(f"chamfer on the {n}", "outside", [px + 0.2 * dx, py + 0.2 * dy, 0.05]),
                (f"back face past the chamfer, {n}", "inside", [px + 0.35 * dx, py + 0.35 * dy, 0.05]),
                (f"full slot edge above the chamfer, {n}", "inside", [px + 0.05 * dx, py + 0.05 * dy, 0.4])]
# The board goes in tilted, USB-C first: lowered in, slid under the bridge, its top end tipped down past the stop
# posts. (tilt in degrees about its USB-C end's back edge, slide up the case, lift); none may touch the tray.
PATH = [(10, 1.6, 3), (10, 1.6, 1), (10, 1.6, 0.3), (10, 1.0, 0.3), (10, 0.4, 0.2), (9, 0.1, 0.2), (8, 0.05, 0.1), (7, 0.05, 0.1),
        (6, 0.05, 0.1), (5, 0.05, 0.1), (4, 0.05, 0.1), (3, 0.05, 0.1), (2, 0.05, 0.1), (1, 0.05, 0.1)]
path_cmds = cmds + [{"command": "solid.move", "params": {"bodies": ["FitMcu"], "copy": True, "body_name": f"Pose{n}", "axis": [1, 0, 0],
                     "angle": t, "origin": [0, env["XiaoY"], usb_front], "translate": [0, dy, dz]}} for n, (t, dy, dz) in enumerate(PATH)]
path_cmds.append({"command": "inspect.interference", "params": {"bodies": [f"Pose{n}" for n in range(len(PATH))], "against": ["Tray"]}})
path_dir = tempfile.TemporaryDirectory()
path_in, path_out = Path(path_dir.name) / "path.json", Path(path_dir.name) / "path_res.json"
path_in.write_text(json.dumps(path_cmds))
path_run = subprocess.Popen([cli, "run", str(path_in), "--results", "--quiet", "--json-out", str(path_out)],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)   # beside the probe run below
with tempfile.TemporaryDirectory() as tmp:
    probe, out = Path(tmp) / "probe.json", Path(tmp) / "res.json"
    extra = [{"command": "inspect.classify_points", "params": {"body": "Tray", "points": [p for _, _, p in rib_pts]}}] if rib_pts else []
    extra.insert(0, {"command": "inspect.classify_points", "params": {"body": "FrontSheet", "points": [p for _, _, p in sheet_pts]}})
    probe.write_text(json.dumps(cmds + extra + [{"command": "inspect.interference", "params": {}}]))
    subprocess.run([cli, "run", str(probe), "--results", "--quiet", "--json-out", str(out)], check=True, capture_output=True)
    res = json.loads(out.read_text())
    inter = res[-1]
if path_run.wait() != 0:
    ok = False
    print("FAIL board's way in: the poses could not be checked")
else:
    way = json.loads(path_out.read_text())[-1]
    touch = {n: h.get("volume_mm3", h.get("volume", 0)) for h in way["interferences"] for n in (h["a"], h["b"]) if n != "Tray"}
    good = not touch and not way.get("unchecked")
    ok &= good
    print(f"{'ok  ' if good else 'FAIL'} board tilts in under the bridge: {len(PATH) - len(touch)} of {len(PATH)} poses clear of the tray"
          + "".join(f"\n     tilt {PATH[int(n[4:])][0]}, slide {PATH[int(n[4:])][1]}, lift {PATH[int(n[4:])][2]}: {vol:.3f} mm3" for n, vol in touch.items()))
path_dir.cleanup()
q = res[-3] if rib_pts else res[-2]
got = [i.get("class") for i in (q.get("results", []) if isinstance(q, dict) else q)]
for (n, want, pt), g in zip(sheet_pts, got):
    good = g == want
    ok &= good
    print(f"{'ok  ' if good else 'FAIL'} {n} is {g} (want {want})")
if len(got) != len(sheet_pts):
    ok = False
    print(f"FAIL front probe returned {q}")
if rib_pts:
    got = [r.get("class") for r in res[-2].get("results", res[-2] if isinstance(res[-2], list) else [])]
    for (n, want, pt), g in zip(rib_pts, got):
        good = g == want
        ok &= good
        print(f"{'ok  ' if good else 'FAIL'} {n} is {g} (want {want})")
    if len(got) != len(rib_pts):
        ok = False
        print(f"FAIL rib probe returned {res[-2]}")
hits = inter.get("interferences", [])
# The USB-C notch's skin is printed and cut away before the board goes in: its overlap with the USB-C is expected.
hits = [h for h in hits if {h.get("a"), h.get("b")} != {"UsbSkin", "FitMcu"}]
good = not hits and not inter.get("unchecked")
ok &= good
print(f"{'ok  ' if good else 'FAIL'} interference: {len(hits)} overlaps" + "".join(f"\n     {h.get('a')} / {h.get('b')}: {h.get('volume_mm3', h.get('volume', 0)):.3f} mm3" for h in hits))
rim = env["ShellH"] - mask - tape
print(f"mask {mask:g} + tape {tape:g} between the rim ({rim:.2f}) and the sheet")
sys.exit(0 if ok and tape > 0 else 1)
