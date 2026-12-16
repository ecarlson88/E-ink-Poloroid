"""The acrylic-front case re-laid around the real DESPI-E01 adapter (2D layout of the 3D model).

The adapter (20.5 x 35 x 1.6 board, 5.3 thick at its 5 x 5 inductor; header removed) lies flat
along the bottom, parts facing the front, connector toward the XIAO. Its inductor sits wholly
below the panel's bottom edge, in the chin, where there is no panel in front of it; the board
sits in a shallow pocket in the back wall. So the case stays 7.15 thick. The ribbon folds back
behind the panel and curls round into the connector, in the gap between the adapter and the
XIAO (Erik's test fit). The case is 1.5 wider each side (Erik: a wider acrylic sheet, for
balance and wiring room; the cavity is wider only in the chin) and the chin 1.5 taller (Erik).
The picture is unchanged. The battery is at the top and Seeed's stock antenna behind the middle, on foam.
The chin strip stops the panel's bottom edge left of the cable fold, and has a hole for the inductor.

No edge button (Erik): setup is the reset double press through the rear pinhole, which sits
over the XIAO's reset button (mounting A, as before). The 3D model (solidcraft/build_case.py
acrylic) follows this layout; its checks are in solidcraft/check_acrylic_stack.py.

    python3 case/layout_acrylic_chin.py     -> case/layout_acrylic_chin.png

Units mm; x right, y up from the case's bottom edge (front view); z from the front face.
Measured by Erik: adapter board, inductor size and its 1.7 from the long edge, connector
height (3.6 with the board), ribbon caps ~1, XIAO 2.8 / 4.4. Estimated (marked EST).
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle

# Parts
PANEL_W, PANEL_H, PANEL_T = 58.0, 85.64, 1.0
AA_W, AA_LEFT, AA_TOP = 51.6, 3.2, 2.55
FPC_EXIT_W = 20.256
AD_W, AD_H, BOARD_T = 35.0, 20.5, 1.6        # adapter board (x along its length), Erik
IND, IND_T = 5.0, 3.7                        # inductor 5 x 5, 5.3 - 1.6 tall, Erik
IND_FROM_EDGE = 1.7                          # from the board's long (bottom) edge, Erik
IND_FROM_END = 7.5                           # from the header end of the board, Erik
CONN_T = 2.0                                 # connector above the board (3.6 - 1.6), Erik
CONN_W = 6.0                                 # EST: connector depth along the board, at the XIAO end
BATT_W, BATT_H, BATT_T = 51.5, 34.0, 3.3        # Erik measured (2.8, 3.3 at the protection board)
XIAO_W, XIAO_L, XIAO_BODY_T, XIAO_T = 17.8, 21.0, 2.8, 4.4
USB_OVERHANG, USB_W = 1.5, 8.9
ANT_W, ANT_H, ANT_T = 37.4, 17.5, 0.2        # Seeed stock FPC antenna (ledger)
FOAM_T = 2.0                                 # foam tape under the antenna (to be set by the RSSI test)
# Case (as layout_acrylic.py unless noted)
SHEET_T, MASK_T, TAPE_T, LEDGE_T = 1.0, 0.1, 0.15, 0.8   # tape: 3M 9448A (Erik)
RIM_W, SHEET_GAP, SHEET_LIP = 1.2, 0.15, 0.8
WALL = RIM_W + SHEET_GAP + SHEET_LIP
BACK_WALL, CLEAR, FOLD, MASK = 1.0, 0.3, 2.5, 0.5   # FOLD: Erik, 2 was snug
CHIN_WALL, CORNER_R = 1.0, 0.8
MAG_D, MAG_T = 8.0, 0.6
XIAO_GAP = 0.65
T = 7.15
SIDE_EXTRA = 1.5                             # extra width each side (Erik): wider sheet, wider chin cavity
CHIN_EXTRA = 1.5                             # chin made taller (Erik)
USB_LEN = 7.3                                # USB-C receptacle incl. overhang
IND_FRONT_CLEAR = 0.2                        # inductor to the back of the sheet's mask
PIC_RATIO = 4 / 3

z_panel_back = SHEET_T + MASK_T + PANEL_T
z_back_in = T - BACK_WALL
# Board: parts toward the front; the inductor's face IND_FRONT_CLEAR behind the mask.
z_ind_front = SHEET_T + MASK_T + IND_FRONT_CLEAR
z_board_front = z_ind_front + IND_T
z_board_back = z_board_front + BOARD_T
POCKET = z_board_back - z_back_in            # board pocket in the back wall
skin = BACK_WALL - POCKET

CASE_W = PANEL_W + 2 * (CLEAR + SIDE_EXTRA + WALL)
panel_x = WALL + CLEAR + SIDE_EXTRA
ad = (WALL + CLEAR, CHIN_WALL + CLEAR, AD_W, AD_H)
ind = (ad[0] + IND_FROM_END, ad[1] + IND_FROM_EDGE, IND, IND)
conn = (ad[0] + AD_W - CONN_W, ad[1] + 1.0, CONN_W, AD_H - 2.0)
panel_y = max(USB_LEN + CLEAR, CHIN_WALL + FOLD + CLEAR) + CHIN_EXTRA   # 7.6 before, + CHIN_EXTRA
CASE_H = panel_y + PANEL_H + CLEAR + WALL
inner_top = CASE_H - WALL

xiao_x1 = CASE_W - WALL - CLEAR
xiao = (xiao_x1 - XIAO_W, USB_OVERHANG, XIAO_W, XIAO_L)
usb = (xiao[0] + (XIAO_W - USB_W) / 2, 0.0, USB_W, 7.3)
pin = (xiao_x1 - 3.0, xiao[1] + 1.6)                   # rear reset pinhole (mounting A, as layout_acrylic.py)
gap = (ad[0] + AD_W, ad[1], xiao[0] - (ad[0] + AD_W), AD_H)     # ribbon curl and wires
fold = (panel_x + (PANEL_W - FPC_EXIT_W) / 2, panel_y - FOLD, FPC_EXIT_W, FOLD)

batt = ((CASE_W - BATT_W) / 2, inner_top - CLEAR - BATT_H, BATT_W, BATT_H)
ant_y = (ad[1] + AD_H + batt[1]) / 2 - ANT_H / 2
ant = ((CASE_W - ANT_W) / 2, ant_y, ANT_W, ANT_H)
z_ant_front = z_back_in - FOAM_T - ANT_T

# Picture window, centred on the panel's active area as before
win_w = AA_W - 2 * MASK
win_h = win_w * PIC_RATIO
win_top = panel_y + PANEL_H - AA_TOP - MASK
win = (panel_x + AA_LEFT + MASK, win_top - win_h, win_w, win_h)

# Chin strip under the sheet's bottom border (separate part, as now), cut round the inductor
ledge_top = panel_y - FOLD - CLEAR           # under the cable fold and the XIAO
stop_y = panel_y - CLEAR                     # left of the fold: stops the panel's bottom edge
stop_end = fold[0] - CLEAR
notch = (ind[0] - CLEAR, ind[1] - CLEAR, IND + 2 * CLEAR, IND + 2 * CLEAR)   # hole for the inductor

# Magnet discs: six, flush in the back wall, clear of the board pocket, the XIAO and the antenna
inset = WALL + SIDE_EXTRA + 1.0 + MAG_D / 2
chin_box_top = max(ad[1] + AD_H, xiao[1] + XIAO_L) + CLEAR   # top of the wider chin cavity
low_y = chin_box_top + 1.0 + MAG_D / 2
top_y = CASE_H - 9.0
discs = [(x, y) for y in (low_y, (low_y + top_y) / 2, top_y) for x in (inset, CASE_W - inset)]

# Foam ribs (as the CAD): 3 wide, topped with 1 mm foam that presses the panel onto the sheet
RIB_W, RIB_FOAM_T, FOAM_SQUASH, PANEL_T_MEAS = 3.0, 1.0, 0.3, 0.9
rib_x0 = inset + (MAG_D + 0.2) / 2 + 0.5
rib_low = (rib_x0, chin_box_top, ad[0] + AD_W - rib_x0, RIB_W)
rib_hi = (rib_x0, ant[1] + ANT_H + 1.0, CASE_W - 2 * rib_x0, RIB_W)


def overlap(a, b, m=0.0):
    return a[0] < b[0] + b[2] + m and b[0] < a[0] + a[2] + m and a[1] < b[1] + b[3] + m and b[1] < a[1] + a[3] + m


# Checks
assert 0 < POCKET < BACK_WALL - 0.4, f"board pocket {POCKET:.2f} leaves under 0.4 of back wall"
assert ind[1] + IND + CLEAR <= panel_y + 1e-9, "inductor under the panel"
assert notch[1] + notch[3] <= stop_y and notch[0] + notch[2] <= stop_end, "inductor hole outside the strip's high part"
assert ad[1] + AD_H <= chin_box_top and ad[0] >= WALL, "adapter outside the chin cavity"
assert z_board_front - CONN_T >= z_panel_back + 0.5, "connector too close to the panel's back"
assert not overlap(ad, xiao, CLEAR), "adapter hits the XIAO"
assert z_ant_front >= z_panel_back + 0.5, "antenna on foam too close to the panel"
assert not overlap(ant, ad, CLEAR) and not overlap(ant, batt, CLEAR), "antenna hits the adapter or battery"
assert batt[1] >= ad[1] + AD_H + CLEAR, "battery hits the adapter"
for x, y in discs:
    d = (x - MAG_D / 2, y - MAG_D / 2, MAG_D, MAG_D)
    for name, part in (("adapter pocket", ad), ("XIAO", xiao), ("antenna", ant)):
        assert not overlap(d, part, CLEAR), f"disc at ({x:.1f}, {y:.1f}) under the {name}"
    assert d[1] + MAG_D <= inner_top, "disc outside the cavity"
for r in (rib_low, rib_hi):
    assert not overlap(r, ant, 0.5) and not overlap(r, batt, 0.5) and not overlap(r, ad, 0.0), "rib hits a part"
    for x, y in discs:
        assert not overlap(r, (x - MAG_D / 2, y - MAG_D / 2, MAG_D, MAG_D), 0.3), "rib over a disc"
assert gap[2] >= 4.0, "less than 4 mm for the ribbon curl beside the connector"

# Drawing
INK, MUTED = "#15171A", "#5C636E"
RED, BLUE, GREEN, ORANGE, PURPLE = "#B3261E", "#2457C5", "#2F8A4E", "#B26B00", "#7B3FA0"
fig, axs = plt.subplots(1, 2, figsize=(13, 11), gridspec_kw={"width_ratios": [3, 1.3]})


def box(a, r, label=None, color=INK, ls="-", fill=None, fs=7, alpha=1.0, hatch=None):
    a.add_patch(Rectangle((r[0], r[1]), r[2], r[3], fill=fill is not None or hatch is not None, facecolor=fill or "none",
                          edgecolor=color, linestyle=ls, lw=1.1, alpha=alpha, hatch=hatch))
    if label:
        a.text(r[0] + r[2] / 2, r[1] + r[3] / 2, label, ha="center", va="center", fontsize=fs, color=color)


ax = axs[0]
ax.add_patch(FancyBboxPatch((0, 0), CASE_W, CASE_H, boxstyle=f"round,pad=0,rounding_size={CORNER_R}", fc="#FBFAF7", ec=INK, lw=2))
from matplotlib.patches import Polygon
ax.add_patch(Polygon([(WALL, CHIN_WALL), (CASE_W - WALL, CHIN_WALL), (CASE_W - WALL, chin_box_top),
                      (CASE_W - WALL - SIDE_EXTRA, chin_box_top), (CASE_W - WALL - SIDE_EXTRA, inner_top),
                      (WALL + SIDE_EXTRA, inner_top), (WALL + SIDE_EXTRA, chin_box_top), (WALL, chin_box_top)],
                     fill=False, ec=MUTED, ls=":", lw=1.1))
box(ax, win, None, fill="#5E8C9A", alpha=0.18)
ax.text(win[0] + win[2] / 2, win[1] + win[3] - 3, f"picture {win_w:.1f} x {win_h:.1f} (3:4)", ha="center", va="top", fontsize=9, color=INK)
box(ax, (panel_x, panel_y, PANEL_W, PANEL_H), color=MUTED, ls="--")
box(ax, batt, f"battery {BATT_W:g} x {BATT_H:g}", color=RED, ls="--")
for r in (rib_low, rib_hi):
    box(ax, r, None, color=ORANGE, fill="#F3D9B1")
ax.text(rib_hi[0] + rib_hi[2] / 2, rib_hi[1] + RIB_W / 2, "foam rib", ha="center", va="center", fontsize=6, color=ORANGE)
ax.text(rib_low[0] + rib_low[2] / 2, rib_low[1] + RIB_W / 2, "foam rib (wires run above)", ha="center", va="center", fontsize=6, color=ORANGE)
box(ax, ant, f"stock antenna {ANT_W:g} x {ANT_H:g}\non {FOAM_T:g} mm foam", color=PURPLE, ls="--")
box(ax, ad, None, color=BLUE, fill="#DCE4F6", alpha=0.8)
ax.text(ad[0] + 22, ad[1] + 15, "adapter 35 x 20.5\nparts face the front\n(board in a back-wall pocket)", ha="center", fontsize=7, color=BLUE)
sx0, sy0 = WALL - 0.4, CHIN_WALL - 0.4
ax.add_patch(Polygon([(sx0, sy0), (usb[0] - CLEAR, sy0), (usb[0] - CLEAR, ledge_top), (stop_end, ledge_top),
                      (stop_end, stop_y), (sx0, stop_y)], fc="#EADCF3", ec=PURPLE, ls=":", alpha=0.35))
box(ax, notch, None, color=PURPLE, fill="white")
ax.text(WALL + 0.5, CHIN_WALL + 0.3, "chin strip (stops the panel; hole for the inductor)", fontsize=6, color=PURPLE)
box(ax, ind, "L", color="white", fill="#3A3F46", fs=8)
ax.annotate(f"inductor 5 x 5, in the chin\n({IND_FROM_END:g} from the header end)", (ind[0] + IND / 2, ind[1]),
            (ind[0] - 4, -9), fontsize=7, color=INK, arrowprops=dict(arrowstyle="-", color=INK, lw=0.7))
box(ax, conn, "conn", color=BLUE, fill="#FFFFFF", fs=6)
box(ax, gap, None, color=ORANGE, ls=":", fill="#F6E3B4", alpha=0.6)
ax.text(gap[0] + gap[2] / 2, gap[1] + gap[3] / 2, f"ribbon\ncurl\n+ wires\n{gap[2]:.1f}", ha="center", va="center", fontsize=6, color=ORANGE)
box(ax, fold, None, color=ORANGE, ls=":", fill="#F6E3B4", alpha=0.8)
box(ax, xiao, "XIAO\n(mounting A)", color=GREEN, fill="#D6EEDD", alpha=0.85)
box(ax, usb, None, color=GREEN, fill="#7FBF94")
ax.add_patch(Circle(pin, 0.6, fc="white", ec=INK))
ax.annotate("rear reset pinhole\n(press twice: setup)", pin, (CASE_W - 14, -9), fontsize=7, color=INK,
            arrowprops=dict(arrowstyle="-", color=INK, lw=0.7))
for x, y in discs:
    ax.add_patch(Circle((x, y), MAG_D / 2, fc="none", ec=MUTED, ls=":"))
ax.annotate("", (0, -13), (CASE_W, -13), arrowprops=dict(arrowstyle="<->", color=INK))
ax.text(CASE_W / 2, -14, f"{CASE_W:.1f}", ha="center", va="top", fontsize=10)
ax.annotate("", (-5, 0), (-5, CASE_H), arrowprops=dict(arrowstyle="<->", color=INK))
ax.text(-6, CASE_H / 2, f"{CASE_H:.1f}", rotation=90, ha="right", va="center", fontsize=10)
ax.set_title("Front view through the sheet", fontsize=11)
ax.set_xlim(-12, CASE_W + 6); ax.set_ylim(-18, CASE_H + 4); ax.set_aspect("equal"); ax.axis("off")

# Section through the inductor (front on the left), bottom part of the case
a = axs[1]
H = 30.0
a.add_patch(Rectangle((0, 0), T, H, fc="#FFFFFF", ec=INK, lw=2))
box(a, (0, 0, SHEET_T, H), None, color=BLUE, fill="#E4EEF9")
box(a, (SHEET_T, 0, MASK_T, H), None, color=MUTED, fill="#FFFFFF")
box(a, (SHEET_T + MASK_T, panel_y, PANEL_T, H - panel_y), color=MUTED, fill="#DCE6F2")
box(a, (z_board_front, ad[1], BOARD_T, AD_H), color=BLUE, fill="#DCE4F6")
box(a, (z_ind_front, ind[1], IND_T, IND), color=INK, fill="#3A3F46")
box(a, (z_back_in, ad[1] - 0.3, POCKET, AD_H + 0.6), None, color=BLUE, fill="white")
a.text(T + 0.4, ind[1] + 1, f"pocket {POCKET:.2f}\nskin {skin:.2f}", fontsize=7, color=BLUE)
a.text(z_ind_front + IND_T / 2, ind[1] + IND / 2, "L", ha="center", va="center", fontsize=8, color="white")
a.axhline(panel_y, color=MUTED, lw=0.6, ls=":")
a.text(-0.3, panel_y, "panel's\nbottom edge", ha="right", va="center", fontsize=7, color=MUTED)
a.annotate("", (0, -2), (T, -2), arrowprops=dict(arrowstyle="<->", color=INK))
a.text(T / 2, -3, f"{T:.2f}", ha="center", va="top", fontsize=10)
a.set_xlim(-6, T + 6); a.set_ylim(-6, H + 2); a.set_aspect("equal"); a.axis("off")
a.set_title("Section through the inductor\n(front left, bottom of the case)", fontsize=10)

fig.suptitle(f"Acrylic case, adapter in the chin: {CASE_W:.1f} x {CASE_H:.1f} x {T:.2f} mm "
             f"(today: 62.9 x 95.7 x 7.15)", fontsize=12)
fig.tight_layout(rect=[0, 0, 1, 0.96])
out = Path(__file__).with_name("layout_acrylic_chin.png")
fig.savefig(out, dpi=110)

print(f"case {CASE_W:.1f} x {CASE_H:.2f} x {T:.2f}; picture {win_w:.1f} x {win_h:.1f}; "
      f"chin (bottom edge to picture) {win[1]:.1f}; side border {win[0]:.1f}")
print(f"panel bottom at y {panel_y:.2f} (was 7.6); inductor y {ind[1]:.1f}..{ind[1] + IND:.1f}, x {ind[0]:.1f}..{ind[0] + IND:.1f}")
print(f"board z {z_board_front:.2f}..{z_board_back:.2f}: pocket {POCKET:.2f}, skin {skin:.2f}; "
      f"connector to panel back {z_board_front - CONN_T - z_panel_back:.2f}")
print(f"gap adapter to XIAO {gap[2]:.2f} (x {gap[0]:.2f}..{xiao[0]:.2f})")
print(f"antenna y {ant[1]:.1f}..{ant[1] + ANT_H:.1f}, front {z_ant_front:.2f}, {z_ant_front - z_panel_back:.2f} behind the panel")
print("discs at " + ", ".join(f"({x:.1f}, {y:.1f})" for x, y in discs))
print(f"wrote {out}")
