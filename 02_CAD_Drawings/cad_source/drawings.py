"""Dimensioned 3-view drawings (third-angle projection) straight from the SDF CAD in parts.py."""
import sys, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parts import *
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'drawings') + '/'
AX = {'x': 0, 'y': 1, 'z': 2}

def depth_view(vol, org, h, look, sign):
    """look = axis index looked along; sign=+1 viewer on + side. returns shade image (axes in remaining order) and mask"""
    ins = vol < 0
    if sign > 0: ins = np.flip(ins, look)
    hit = ins.any(look); first = np.argmax(ins, axis=look).astype(float)
    n = ins.shape[look]; shade = np.where(hit, 0.45 + 0.5 * (1 - first / n) ** 1.5, 1.0)
    return shade, hit

def draw_view(ax, vol, org, h, look, sign, hor, ver, flip_h=False):
    shade, hit = depth_view(vol, org, h, AX[look], sign)
    rem = [i for i in range(3) if i != AX[look]]
    # shade axes are in order rem[0], rem[1]
    img = shade if (rem[0] == AX[hor]) else shade.T
    m = hit if (rem[0] == AX[hor]) else hit.T
    nh, nv = img.shape
    h0 = org[AX[hor]]; v0 = org[AX[ver]]
    ext = [h0, h0 + nh * h, v0, v0 + nv * h]
    if flip_h: img = img[::-1]; m = m[::-1]; ext = [-(h0 + nh * h), -h0, v0, v0 + nv * h]
    ax.imshow(img.T, origin='lower', extent=ext, cmap='Greys_r', vmin=0, vmax=1, interpolation='bilinear')
    xs = np.linspace(ext[0], ext[1], nh); ys = np.linspace(ext[2], ext[3], nv)
    ax.contour(xs, ys, m.T.astype(float), levels=[0.5], colors='k', linewidths=0.9)
    ax.set_aspect('equal'); ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values(): s.set_visible(False)

C = '#c62828'
def dim(ax, a, b, off, txt, vertical=False, fs=8):
    """linear dimension between points a and b (in view coords), dimension line offset by off (mm)"""
    (x1, y1), (x2, y2) = a, b
    if not vertical:
        y = off; ax.plot([x1, x1], [y1, y], color=C, lw=0.5); ax.plot([x2, x2], [y2, y], color=C, lw=0.5)
        ax.annotate('', (x1, y), (x2, y), arrowprops=dict(arrowstyle='<->', color=C, lw=0.8, shrinkA=0, shrinkB=0))
        ax.text((x1 + x2) / 2, y + 0.8, txt, color=C, fontsize=fs, ha='center', va='bottom', bbox=dict(fc='white', ec='none', pad=0.3))
    else:
        x = off; ax.plot([x1, x], [y1, y1], color=C, lw=0.5); ax.plot([x2, x], [y2, y2], color=C, lw=0.5)
        ax.annotate('', (x, y1), (x, y2), arrowprops=dict(arrowstyle='<->', color=C, lw=0.8, shrinkA=0, shrinkB=0))
        ax.text(x - 0.8, (y1 + y2) / 2, txt, color=C, fontsize=fs, ha='right', va='center', rotation=90, bbox=dict(fc='white', ec='none', pad=0.3))
def lead(ax, p, q, txt, fs=8):
    ax.annotate(txt, p, q, color=C, fontsize=fs, arrowprops=dict(arrowstyle='->', color=C, lw=0.7), bbox=dict(fc='white', ec=C, lw=0.5, pad=1.5))
def cline(ax, a, b):
    ax.plot([a[0], b[0]], [a[1], b[1]], color='#1565c0', lw=0.6, ls=(0, (8, 2, 2, 2)))

def sheet(title, part_no, qty, mat, notes):
    fig = plt.figure(figsize=(16.5, 11.7))
    fig.text(0.03, 0.965, title, fontsize=17, weight='bold')
    fig.text(0.03, 0.94, 'Orthographic reference views. Dimensions in mm; NTS. Nominal CAD, not measured print inspection.', fontsize=10, color='#444')
    tb = fig.add_axes([0.62, 0.02, 0.36, 0.14]); tb.axis('off'); tb.set_xlim(0, 1); tb.set_ylim(0, 1)
    tb.add_patch(plt.Rectangle((0, 0), 1, 1, fill=False, lw=1.5))
    rows = [('Project', 'MEC482 GeckoBot v2 - gecko-inspired climbing robot'), ('Part', f'{part_no}   qty {qty}'), ('Material / process', mat),
            ('Target tolerance', 'Target +/-0.2 mm; check printed fits'), ('Scale', 'NTS - use the dimensions'), ('Sheet', 'GeckoBot-DRW')]
    for i, (k, v) in enumerate(rows):
        y = 1 - (i + 1) / len(rows); tb.plot([0, 1], [y, y], color='k', lw=0.5)
        tb.text(0.02, y + 0.5 / len(rows), k, fontsize=8.5, va='center', weight='bold'); tb.text(0.33, y + 0.5 / len(rows), v, fontsize=8.5, va='center')
    tb.plot([0.31, 0.31], [0, 1], color='k', lw=0.5)
    fig.text(0.03, 0.025, 'Notes:\n' + '\n'.join(f'{i + 1}. {n}' for i, n in enumerate(notes)), fontsize=9, va='bottom')
    return fig

pdf = PdfPages(OUT + 'GeckoBot_Dimensioned_Drawings.pdf')
COMMON = [f'Pocket/window clearance CLR = {CLR} mm per side (servo case dimension + 2 x {CLR}).',
          f'Hinge pin holes {PIN_HOLE} mm for 1.75 mm PLA filament pins (0.25 mm diametral clearance).']

# ---------------- FRAME ----------------
fr = make_frame(); h = 0.35; vol, org = sample(fr, h)
fig = sheet('Drawing 1 - Frame (chassis)', '01 Frame', 1, 'PLA, 3 walls, 12% gyroid, deck-down',
            COMMON + [f'MG995 pockets {MG["L"] + 2 * CLR:.1f} x {MG["W"] + 2 * CLR:.1f}, pilot holes {PILOT_MG} mm for the MG995 screws.',
                      'Shoulder axes are the datum: all four at (+/-75, +/-24) from the frame centre.'])
a1 = fig.add_axes([0.03, 0.47, 0.6, 0.44]); draw_view(a1, vol, org, h, 'z', 1, 'x', 'y'); a1.set_title('TOP VIEW', fontsize=10, loc='left')
for sx in (1, -1):
    for sy in (1, -1): a1.plot(sx * SH_X, sy * SH_Y, '+', color='#1565c0', ms=12, mew=1.2)
cline(a1, (-115, 0), (100, 0))
dim(a1, (FRAME_X[0], FRAME_Y), (FRAME_X[1], FRAME_Y), 47, f'{FRAME_X[1] - FRAME_X[0]:.0f}')
dim(a1, (-110, -12), (FRAME_X[1], -FRAME_Y), -50, f'{FRAME_X[1] + 110:.0f} overall (incl. tail tab)')
dim(a1, (-SH_X, SH_Y), (SH_X, SH_Y), 41, f'{2 * SH_X:.0f} (shoulder axes)')
dim(a1, (FRAME_X[1], -FRAME_Y), (FRAME_X[1], FRAME_Y), 104, f'{2 * FRAME_Y:.0f}', vertical=True)
dim(a1, (SH_X, -SH_Y), (SH_X, SH_Y), 98, f'{2 * SH_Y:.0f}', vertical=True)
dim(a1, (-110, -12), (-110, 12), -114, '24 tab', vertical=True)
lead(a1, (MG_CX - 10, SH_Y), (20, 10), f'4x MG995 pocket {MG["L"] + 2 * CLR:.1f} x {MG["W"] + 2 * CLR:.1f}')
a1.set_xlim(-125, 115); a1.set_ylim(-60, 58)
a2 = fig.add_axes([0.03, 0.2, 0.6, 0.24]); draw_view(a2, vol, org, h, 'y', -1, 'x', 'z'); a2.set_title('FRONT (SIDE) VIEW', fontsize=10, loc='left')
dim(a2, (FRAME_X[1], WALL_BOT), (FRAME_X[1], DECK_TOP), 103, f'{DECK_TOP - WALL_BOT:.1f}', vertical=True)
dim(a2, (-60, DECK_BOT), (-60, DECK_TOP), -50, f'deck {DECK_T:.1f}', vertical=True)
a2.set_xlim(-125, 115); a2.set_ylim(15, 62)
a3 = fig.add_axes([0.66, 0.47, 0.3, 0.44]); draw_view(a3, vol, org, h, 'x', 1, 'y', 'z', flip_h=True); a3.set_title('RIGHT VIEW (from the front)', fontsize=10, loc='left')
dim(a3, (-FRAME_Y, WALL_BOT), (FRAME_Y, WALL_BOT), 16, f'{2 * FRAME_Y:.0f}')
dim(a3, (-FRAME_Y, WALL_BOT), (-FRAME_Y + WALL_T, WALL_BOT), 58, f'wall {WALL_T}')
a3.set_xlim(-50, 50); a3.set_ylim(10, 65)
pdf.savefig(fig); fig.savefig(OUT + 'DRW_01_Frame.png', dpi=110); plt.close(fig); print('frame')

# ---------------- UPPER ARM ----------------
ar = make_arm_local(); h = 0.25; vol, org = sample(ar, h)
fig = sheet('Drawing 2 - Upper arm (shoulder -> elbow)', '02 Upper arm', 4, 'PLA, 3 walls, 20% infill, supplied orientation',
            COMMON + [f'Hub pocket fits the round MG995 disc horn: diameter {2 * 12.75:.1f}, depth 4.4.',
                      f'Link length L1 = {L1:.0f} mm (shoulder axis -> elbow axis) is the kinematic datum used in the firmware.'])
a1 = fig.add_axes([0.03, 0.47, 0.45, 0.44]); draw_view(a1, vol, org, h, 'z', 1, 'y', 'x'); a1.set_title('TOP VIEW', fontsize=10, loc='left')
cline(a1, (-18, 0), (78, 0)); a1.plot([0, L1], [0, 0], '+', color='#1565c0', ms=14)
dim(a1, (0, 0), (L1, 0), 22, f'L1 = {L1:.0f}')
dim(a1, (-14.5, -8), (72, -8), -20, f'{72 + 14.5:.1f} overall')
dim(a1, (72, -8), (72, 4), 80, '12 beam', vertical=True)
lead(a1, (-10, 10), (-18, 24), 'hub dia 29, bore dia 7.5')
a1.set_xlim(-25, 90); a1.set_ylim(-28, 32)
a2 = fig.add_axes([0.03, 0.17, 0.45, 0.28]); draw_view(a2, vol, org, h, 'x', -1, 'y', 'z'); a2.set_title('SIDE VIEW', fontsize=10, loc='left')
dim(a2, (-14.5, HUB_BOT), (-14.5, HUB_TOP), -18, f'{HUB_TOP - HUB_BOT:.0f} hub', vertical=True)
dim(a2, (72, 22), (72, HUB_TOP), 80, f'{HUB_TOP - 22:.1f}', vertical=True)
dim(a2, (L1 - SG['W'] / 2 - CLR, 22), (L1 + SG['W'] / 2 + CLR, 22), 17, f'SG90 window {SG["W"] + 2 * CLR:.1f}')
a2.set_xlim(-25, 90); a2.set_ylim(12, 78)
a3 = fig.add_axes([0.52, 0.47, 0.44, 0.44]); draw_view(a3, vol, org, h, 'y', 1, 'x', 'z'); a3.set_title('END VIEW (from the elbow)', fontsize=10, loc='left')
dim(a3, (FIN[0], 22), (FIN[1], 22), 17, f'fin {FIN[1] - FIN[0]:.1f}')
dim(a3, (-14.5, HUB_TOP), (14.5, HUB_TOP), 76, 'dia 29')
a3.set_xlim(-22, 22); a3.set_ylim(12, 82)
pdf.savefig(fig); fig.savefig(OUT + 'DRW_02_Upper_Arm.png', dpi=110); plt.close(fig); print('arm')

# ---------------- FOREARM ----------------
fa = make_forearm_local(); h = 0.15; vol, org = sample(fa, h)
fig = sheet('Drawing 3 - Forearm (elbow -> wrist pin)', '03 Forearm', 4, 'PLA, 3 walls, 30% infill, printed flat',
            COMMON + [f'Elbow-to-pin length L2 = {ZE - PIN_Z:.0f} mm is the kinematic datum used in the firmware.',
                      'SG90 horn pocket dia 8.5 x 2.8 deep, horn arm slot 6.4 wide.'])
a1 = fig.add_axes([0.05, 0.2, 0.42, 0.7]); draw_view(a1, vol, org, h, 'x', 1, 'y', 'z'); a1.set_title('FRONT VIEW', fontsize=10, loc='left')
yc = L1; cline(a1, (yc, 0), (yc, 56))
dim(a1, (yc + 9, PIN_Z), (yc + 9, ZE), yc + 16, f'L2 = {ZE - PIN_Z:.0f}', vertical=True)
dim(a1, (yc - 9, ZE), (yc + 9, ZE), 58, 'R9 boss (dia 18)')
dim(a1, (yc - 3.5, PIN_Z - 3.5), (yc + 3.5, PIN_Z - 3.5), 1.5, '7.0')
dim(a1, (yc - 5, 26), (yc + 5, 26), 33, '10.0')
lead(a1, (yc, PIN_Z), (yc - 18, 16), f'pin hole dia {PIN_HOLE}')
lead(a1, (yc, ZE), (yc - 22, 50), 'screw hole dia 5.0')
a1.set_xlim(yc - 28, yc + 22); a1.set_ylim(-2, 64)
a2 = fig.add_axes([0.55, 0.2, 0.2, 0.7]); draw_view(a2, vol, org, h, 'y', -1, 'x', 'z'); a2.set_title('SIDE VIEW', fontsize=10, loc='left')
dim(a2, (FA[0], PIN_Z), (FA[1], PIN_Z), 2, f'{FA[1] - FA[0]:.1f}')
a2.set_xlim(FA[0] - 8, FA[1] + 8); a2.set_ylim(-2, 64)
a3 = fig.add_axes([0.80, 0.51, 0.16, 0.20]); draw_view(a3, vol, org, h, 'z', 1, 'x', 'y'); a3.set_title('TOP VIEW', fontsize=10)
pdf.savefig(fig); fig.savefig(OUT + 'DRW_03_Forearm.png', dpi=110); plt.close(fig); print('forearm')

# ---------------- FOOT ----------------
ft = make_foot(); h = 0.2; vol, org = sample(ft, h)
fig = sheet('Drawing 4 - Foot plate (cast silicone pad beneath plate)', '04 Foot plate', 4, 'PLA, 3 walls, 30% infill, plate-down',
            COMMON + [f'Clevis gap {2 * CLEV_IN:.1f} = forearm {FA_T:.1f} + 2 x 0.3; roll stop +/-{ROLL_STOP:.0f} deg.',
                      f'Pad: Cast silicone, {PAD_T} mm, cast in mould 05; 1.6 mm diameter holes key the silicone into the plate.'])
a1 = fig.add_axes([0.03, 0.4, 0.5, 0.52]); draw_view(a1, vol, org, h, 'z', 1, 'y', 'x'); a1.set_title('TOP VIEW (toes point +x)', fontsize=10, loc='left')
verts, _, _, _ = marching_cubes(vol, 0.0, spacing=(h, h, h))
verts += np.array(org)
P = verts.min(0), verts.max(0)
dim(a1, (P[0][1], P[1][0]), (P[1][1], P[1][0]), P[1][0] + 6, f'approx {P[1][1] - P[0][1]:.1f} toe span')
dim(a1, (P[1][1], P[0][0]), (P[1][1], P[1][0]), P[1][1] + 8, f'{P[1][0] - P[0][0]:.1f}', vertical=True)
dim(a1, (-11.5, -CLEV_OUT), (11.5, -CLEV_OUT), P[0][0] - 4, '23.0 clevis')
a1.set_xlim(P[0][1] - 14, P[1][1] + 12); a1.set_ylim(P[0][0] - 9, P[1][0] + 12)
a2 = fig.add_axes([0.56, 0.4, 0.4, 0.52]); draw_view(a2, vol, org, h, 'y', 1, 'x', 'z'); a2.set_title('SIDE VIEW (pin axis = x)', fontsize=10, loc='left')
dim(a2, (-CLEV_IN, P[1][2]), (CLEV_IN, P[1][2]), P[1][2] + 3, f'gap {2 * CLEV_IN:.1f}', fs=7)
dim(a2, (-CLEV_OUT, P[1][2]), (CLEV_OUT, P[1][2]), P[1][2] + 7, f'{2 * CLEV_OUT:.1f}', fs=7)
dim(a2, (P[1][0], 0), (P[1][0], PLATE_T), P[1][0] + 3, f'{PLATE_T}', vertical=True)
dim(a2, (P[1][0], 0), (P[1][0], FOOT_PIN_Z), P[1][0] + 8, f'pin {FOOT_PIN_Z:.1f}', vertical=True)
dim(a2, (P[1][0], 0), (P[1][0], P[1][2]), P[1][0] + 13, f'{P[1][2]:.1f}', vertical=True)
a2.set_xlim(P[0][0] - 3, P[1][0] + 16); a2.set_ylim(-3, P[1][2] + 11)
a3 = fig.add_axes([0.40, 0.18, 0.20, 0.19]); draw_view(a3, vol, org, h, 'x', 1, 'y', 'z'); a3.set_title('END VIEW (along pin)', fontsize=10)
pdf.savefig(fig); fig.savefig(OUT + 'DRW_04_Foot.png', dpi=110); plt.close(fig); print('foot')
pdf.close()
