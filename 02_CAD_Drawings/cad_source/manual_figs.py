"""Figures for the build manual: where every electronic part sits on the robot and how the wires run.
Component sizes are typical module sizes (mock boxes) - measure yours if one looks tight."""
import os, sys, math, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection, Line3D
from sdf import *
from parts import *
from assembly import *
from render import mesh, pose

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'renders', 'manual_figs'); os.makedirs(OUT, exist_ok=True)
DT, DB = DECK_TOP, DECK_TOP - DECK_T          # deck top / deck underside


# ---------------- clean triangle meshes (analytic boxes / cylinders, real STLs) ----------------
STL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'STL') + '/'
def tbox(lo, hi):
    x0, y0, z0 = lo; x1, y1, z1 = hi
    v = np.array([[x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0], [x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]], float)
    f = [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)]
    return v[np.array(f)]
def tcyl(axis, c, r, a0, a1, n=28):
    th = np.linspace(0, 2 * np.pi, n + 1)[:-1]; tris = []
    def P(t, a):
        u, w = c[0] + r * np.cos(t), c[1] + r * np.sin(t)
        return {'x': (a, u, w), 'y': (u, a, w), 'z': (u, w, a)}[axis]
    def C(a): return {'x': (a, c[0], c[1]), 'y': (c[0], a, c[1]), 'z': (c[0], c[1], a)}[axis]
    for i in range(n):
        t0, t1 = th[i], th[(i + 1) % n]
        tris += [(P(t0, a0), P(t1, a0), P(t1, a1)), (P(t0, a0), P(t1, a1), P(t0, a1)), (C(a0), P(t1, a0), P(t0, a0)), (C(a1), P(t0, a1), P(t1, a1))]
    return np.array(tris, float)
def cat(*t): return np.concatenate(t)
def stl_body(name, fn):
    t = read_stl(STL + name + '.stl'); x, y, z = t[..., 0], t[..., 1], t[..., 2]
    return np.stack(fn(x, y, z), -1)
def leg_place(tri, leg, psi):
    sx, sy = LEGS[leg]; th = math.radians((0 if sy > 0 else 180) + psi); c, s_ = math.cos(th), math.sin(th)
    x, y, z = tri[..., 0], tri[..., 1], tri[..., 2]
    return np.stack([x * c - y * s_ + sx * SH_X, x * s_ + y * c + sy * SH_Y, z], -1)
FRAME_T = stl_body('01_Frame_x1', lambda x, y, z: (x, -y, DECK_TOP - z))
ARM_T = stl_body('02_Upper_Arm_x4', lambda x, y, z: (x, -y, HUB_TOP - z))
TAIL_T = stl_body('07_Tail_x1', lambda x, y, z: (x, 4.5 - z, y))
HCB_T = stl_body('08_HC-SR04_Bracket_x1', lambda x, y, z: (97.5 - z, y, x))
TRAY_T3 = stl_body('13_Battery_Tray_x1', lambda x, y, z: (x, y, z + SHELL_RIM - TRAY_T))
POST_T = cat(*[stl_body('09_Shell_Post_x4', lambda x, y, z, px=px, py=py: (x + px, y + py, z - 2.8 + DECK_TOP)) for px, py in POSTS])
def mg_t(leg):
    sx, sy = LEGS[leg]; cx, cy = sx * MG_CX, sy * SH_Y
    return cat(tbox([cx - MG['L'] / 2, cy - MG['W'] / 2, SERVO_BOT], [cx + MG['L'] / 2, cy + MG['W'] / 2, SERVO_BOT + MG['H']]),
               tbox([cx - MG['EAR_SPAN'] / 2, cy - MG['W'] / 2, DECK_TOP], [cx + MG['EAR_SPAN'] / 2, cy + MG['W'] / 2, DECK_TOP + MG['EAR_T']]),
               tcyl('z', (sx * SH_X, sy * SH_Y), 3.0, SERVO_BOT + MG['H'], SERVO_BOT + MG['SPL'] - 2.0, 16))
def sg_elbow_t():
    zc = ZE + SG['SX'] - SG['L'] / 2
    return cat(tbox([XT - SG['H'], L1 - SG['W'] / 2, ZE - (SG['L'] - SG['SX'])], [XT, L1 + SG['W'] / 2, ZE + SG['SX']]),
               tbox([XT - SG['EAR_TOP'] - SG['EAR_T'], L1 - SG['W'] / 2, zc - SG['EAR_SPAN'] / 2], [XT - SG['EAR_TOP'], L1 + SG['W'] / 2, zc + SG['EAR_SPAN'] / 2]))
def sg_tail_t():
    bot = DECK_TOP - (SG['H'] - SG['EAR_TOP'] - SG['EAR_T']); tcx = TAIL_X + (SG['L'] / 2 - SG['SX'])
    return cat(tbox([tcx - SG['L'] / 2, -SG['W'] / 2, bot], [tcx + SG['L'] / 2, SG['W'] / 2, bot + SG['H']]),
               tbox([tcx - SG['EAR_SPAN'] / 2, -SG['W'] / 2, DECK_TOP], [tcx + SG['EAR_SPAN'] / 2, SG['W'] / 2, DECK_TOP + SG['EAR_T']]))

# ---------------- electronics mock-ups (body coordinates, mm) ----------------
BB_H, ESP_H = 8.5, 11.0
COMP = {   # key: (label number, name, lo, hi, colour)
 'bb':    (1, 'Breadboards', [-35, -23.5, DT], [35, 23.5, DT + BB_H], '#f4f4f0'),
 'esp':   (1, 'ESP32', [-14, -27.5, DT + BB_H], [14, 27.5, DT + BB_H + ESP_H], '#1d2f4f'),
 'mpu':   (2, 'MPU6050', [57, -10.5, DT], [73, 10.5, DT + 3.5], '#2f6fd0'),
 'hc':    (3, 'HC-SR04', [97.5, -22.5, DT + 4], [99.2, 22.5, DT + 24], '#2a8c7a'),
 'ina':   (6, 'INA219', [17, -27, DB - 7], [39, -2, DB], '#7b3fa0'),
 'buck':  (7, 'Buck (XL4015)', [-39, -27, DB - 18], [15, -1, DB], '#c0392b'),
 'relay': (8, 'Relay', [-39, 1, DB - 19], [11, 27, DB], '#2554c7'),
 'l7805': (9, 'L7805', [22, 7, DB - 4.5], [37, 17, DB], '#444444'),
}
def comp_shape(k):
    n, name, lo, hi, col = COMP[k]
    s = box(lo, hi, r=0.6)
    if k == 'hc':     # two transducers facing forward
        s = union(s, cyl('x', (13, DT + 14), 8, 99, 111), cyl('x', (-13, DT + 14), 8, 99, 111))
    if k == 'buck':   # heatsink + trim pot
        s = union(s, box([-20, -22, DB - 26], [-4, -6, DB - 18]), cyl('z', (8, -6), 2.5, DB - 24, DB - 18))
    if k == 'l7805':  # tab hole + legs
        s = union(s, box([12.5, 9, DB - 3], [22, 15, DB - 2]))
    return s

def comp_tris(k):
    n, name, lo, hi, col = COMP[k]; t = [tbox(lo, hi)]
    if k == 'hc': t += [tcyl('x', (13, DT + 14), 8, 99.2, 111), tcyl('x', (-13, DT + 14), 8, 99.2, 111)]
    if k == 'buck': t += [tbox([-20, -22, DB - 24], [-4, -6, DB - 18]), tcyl('z', (8, -6), 2.5, DB - 24, DB - 18, 12)]
    if k == 'l7805': t += [tbox([12.5, 9, DB - 3], [22, 15, DB - 2])]
    if k == 'esp': t += [tbox([-4.5, 27.5, DT + BB_H + 1], [4.5, 31, DT + BB_H + 4.5])]     # USB-C plug end
    return cat(*t)
def comp_items(keys):
    return [(f'c_{k}', comp_tris(k), COMP[k][4], 0, 0) for k in keys]

DECK_KEYS = ['bb', 'esp', 'mpu', 'hc']
BELLY_KEYS = ['ina', 'buck', 'relay', 'l7805']

# ---------------- wires (3D polylines, body coords) ----------------
R, K, O, Y, P = '#e53935', '#111111', '#fb8c00', '#2e7d32', '#8e24aa'
z_b = DB - 21.5                       # wire level in the belly
WIRES_POWER = [   # (colour, width, points, label)
 (R, 4.5, [(-20, 30, SHELL_RIM + 1), (32, 26, SHELL_RIM + 1), (32, 26, DT + 1), (25, 31, DT), (25, 31, DB - 2), (28, 0, DB - 9)], 'pack + -> plug -> INA219 VIN+'),
 (R, 4.5, [(30, -14, DB - 9), (24, -20, z_b), (16, -20, z_b)], 'INA219 VIN- -> buck IN+'),
 (R, 4.5, [(30, -6, DB - 9), (30, 12, DB - 3)], 'INA219 VIN- -> L7805 IN'),
 (R, 4.5, [(-39, -10, z_b + 4), (-41, -2, z_b + 4), (-41, 4, z_b + 4), (-39, 12, z_b + 4)], 'buck OUT+ -> relay COM'),
 (R, 6.0, [(-20, 0.5, z_b), (36, 0.5, z_b)], 'relay NO -> servo + bus'),
 (K, 6.0, [(-20, -0.9, z_b - 1.2), (36, -0.9, z_b - 1.2)], 'servo GND bus'),
 (O, 3.0, [(36, 12, DB - 3), (37, 26, DB - 3), (25, 31, DB), (25, 31, DT + 2), (8, 22, DT + BB_H + 1)], 'L7805 OUT -> ESP32 VIN'),
]
# servo leads from the bus to every servo (branches)
for leg, (sx, sy) in LEGS.items():
    mx = sx * MG_CX
    WIRES_POWER.append(('#bb3333', 1.4, [(sx * 30, 0, z_b), (sx * 41.8, sy * 18, 36), (mx, sy * 24, 30)], ''))
SIGNAL_WIRES = [
 (Y, 2.0, [(0, 22, DT + BB_H + 1), (0, 31, DT), (0, 31, DB - 6), (-30, 24, DB - 6)], 'D4 -> relay IN'),
 ('#1e88e5', 2.0, [(5, -20, DT + BB_H + 1), (25, -31, DT), (25, -31, DB - 3), (28, -20, DB - 3)], 'I2C -> INA219'),
 ('#1e88e5', 2.0, [(10, -6, DT + BB_H + 1), (40, -4, DT + 0.5), (57, -4, DT + 2)], 'I2C -> MPU6050'),
 ('#00acc1', 2.0, [(12, 6, DT + BB_H + 1), (40, 10, DT + 0.5), (95, 10, DT + 0.5), (97.5, 10, DT + 8)], 'HC-SR04 trig/echo'),
]
for leg, (sx, sy) in LEGS.items():       # shoulder signal leads
    SIGNAL_WIRES.append((O, 1.6, [(sx * 13, sy * 20, DT + BB_H + 1), (sx * 25, sy * 31, DT), (sx * 25, sy * 31, DB - 4), (sx * 41.8, sy * 18, 36), (sx * MG_CX, sy * 24, 32)], ''))
    # elbow leads run along the arm, drop at the side window into the deck slot
    SIGNAL_WIRES.append((O, 1.6, [(sx * 13, sy * 22, DT + BB_H + 1), (sx * 25, sy * 31, DT + 1), (sx * 60, sy * 37.5, DT + 2), (sx * SH_X, sy * 50, HUB_TOP + 1), (sx * SH_X, sy * (SH_Y + L1), HUB_TOP)], ''))
SIGNAL_WIRES.append((O, 1.6, [(-10, 0, DT + BB_H + 1), (-60, 0, DT + 1), (-90, 0, DT + 2)], 'tail servo'))

def draw_wires(ax, wires, zo=50):
    for c, w, pts, lab in wires:
        p = np.array(pts, float)
        ax.plot(p[:, 0], p[:, 1], p[:, 2], color=c, lw=w, solid_capstyle='round', zorder=zo)

def scene(ax, items, light=(0.4, -0.5, 0.8), alpha=1.0, zo=1):
    """all triangles in ONE collection so matplotlib depth-sorts them together"""
    L = np.array(light, float); L /= np.linalg.norm(L); allv, T, F = [], [], []
    for name, shape, col, h, tgt in items:
        tri = shape if isinstance(shape, np.ndarray) else mesh(name, shape, h, tgt)
        n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        shade = 0.5 + 0.5 * np.abs(n @ L)
        fc = np.clip(np.array(matplotlib.colors.to_rgb(col))[None] * shade[:, None], 0, 1)
        T.append(tri); F.append(np.c_[fc, np.full(len(fc), alpha)]); allv.append(tri.reshape(-1, 3))
    ax.add_collection3d(Poly3DCollection(np.concatenate(T), facecolors=np.concatenate(F), edgecolors='none', linewidths=0, zorder=zo))
    return np.vstack(allv)

def trim(path, pad=12):
    from PIL import Image, ImageChops
    im = Image.open(path).convert('RGB'); bg = Image.new('RGB', im.size, (255, 255, 255))
    bb = ImageChops.difference(im, bg).point(lambda v: 255 if v > 8 else 0).getbbox()
    if bb: im.crop((max(0, bb[0] - pad), max(0, bb[1] - pad), min(im.width, bb[2] + pad), min(im.height, bb[3] + pad))).save(path)

def frame3d(ax, v, zoom=1.2, zmin=None):
    c = (v.max(0) + v.min(0)) / 2; r = (v.max(0) - v.min(0)).max() / 2
    z0 = v[:, 2].min() if zmin is None else zmin; zt = v[:, 2].max() + 2
    ax.set_xlim(c[0] - r, c[0] + r); ax.set_ylim(c[1] - r, c[1] + r); ax.set_zlim(z0, zt)
    ax.set_box_aspect((2 * r, 2 * r, zt - z0), zoom=zoom); ax.axis('off')

def tag(ax, x, y, z, txt, c='#000', fs=11):
    ax.text(x, y, z, txt, color='white', fontsize=fs, weight='bold', ha='center', va='center', zorder=100,
            bbox=dict(boxstyle='circle,pad=0.25', fc=c, ec='white', lw=1.2))

def base_items(legs=True):
    it = [('frame', FRAME_T, '#9fb4c2', 0, 0), ('hcb', HCB_T, '#9fb4c2', 0, 0), ('tailsg', sg_tail_t(), '#2f5fb3', 0, 0),
          ('tail', TAIL_T, '#e8e2d0', 0, 0), ('posts', POST_T, '#e8e2d0', 0, 0)]
    for l in LEGS:
        it.append((f'mg{l}', mg_t(l), '#2b2b2b', 0, 0))
        if legs:
            it.append((f'arm{l}', leg_place(ARM_T, l, 0), '#e8e2d0', 0, 0))
            it.append((f'sge{l}', leg_place(sg_elbow_t(), l, 0), '#2f5fb3', 0, 0))
    if legs:
        it += [i for i in pose([0, 0, 0, 0], [12, 12, 12, 12]) if i[0][:3] in ('fa_', 'ftv', 'pad')]
    return it

# ======== FIG 1: exploded overview (tray lifted) ========
def fig_overview():
    fig = plt.figure(figsize=(13, 8.5)); ax = fig.add_subplot(111, projection='3d'); ax.computed_zorder = False
    lift = 55
    items = base_items() + comp_items(DECK_KEYS)
    items += [('tray_up', TRAY_T3 + np.array([0, 0, lift]), '#e8e2d0', 0, 0),
              ('batt_up', tbox([BATT['X0'], -21.5, SHELL_RIM + lift], [BATT['X0'] + 93, 21.5, SHELL_RIM + 6 + lift]), '#3d3d3d', 0, 0),
              ('cell1', tcyl('x', (-10.5, SHELL_RIM + lift + 9), 9, BATT['X0'] + 4, BATT['X0'] + 69), '#2a7fd4', 0, 0),
              ('cell2', tcyl('x', (10.5, SHELL_RIM + lift + 9), 9, BATT['X0'] + 4, BATT['X0'] + 69), '#2a7fd4', 0, 0)]
    v = scene(ax, items)
    for (px, py) in POSTS:
        ax.plot([px, px], [py, py], [SHELL_RIM + 6, SHELL_RIM + lift - 2], ls='--', color='#777', lw=1, zorder=60)
    tag(ax, 0, 0, DT + BB_H + ESP_H + 6, '1', '#1d2f4f'); tag(ax, 65, 0, DT + 9, '2', '#2f6fd0'); tag(ax, 108, 0, DT + 32, '3', '#2a8c7a')
    tag(ax, -18, 0, SHELL_RIM + lift + 26, '4', '#2a7fd4'); tag(ax, -99, 0, DT + 14, '13', '#2f5fb3')
    tag(ax, -65, 40, DT + 4, '11', '#2b2b2b'); tag(ax, 75, 82, ZE + 18, '12', '#2f5fb3')
    ax.text(30, -95, SHELL_RIM + lift + 5, 'battery tray lifts off\n(shown raised)', fontsize=9, zorder=100)
    frame3d(ax, v, zoom=1.3); ax.view_init(24, -58)
    plt.savefig(f'{OUT}/fig_overview.png', dpi=150, bbox_inches='tight'); plt.close(fig); trim(f'{OUT}/fig_overview.png')

# ======== FIG 2: deck top view with signal wires ========
def fig_top():
    fig = plt.figure(figsize=(13, 9)); ax = fig.add_subplot(111, projection='3d'); ax.computed_zorder = False
    ax.set_proj_type('ortho')
    items = [i for i in base_items(legs=True) if not i[0].startswith('posts')] + comp_items(DECK_KEYS)
    v = scene(ax, items, light=(0.2, -0.3, 1))
    draw_wires(ax, [w for w in SIGNAL_WIRES])
    draw_wires(ax, [(R, 4.5, [(33, 22, DT + 1), (33, 33, DT + 1), (25, 31, DT + 1)], ''), (K, 4.5, [(33, -18, DT + 1), (33, -30, DT + 1), (25, -31, DT + 1)], ''),
                    (O, 2.5, [(0, 31, DT + 1), (3, 24, DT + BB_H + 1)], '')])
    tag(ax, 36, 36, 99, '5', '#e53935', fs=9)
    ax.text(18, 47, 99, 'battery leads come down\nfrom the tray (5 = power plug)', fontsize=8, color='#b71c1c', ha='left', zorder=99)
    for (sx, sy, txt) in [(25, 31, 'slot'), (0, 31, 'slot'), (-25, 31, 'slot'), (25, -31, 'slot'), (0, -31, 'slot'), (-25, -31, 'slot')]:
        ax.text(sx, sy, DT + 30, txt, fontsize=7, color='#555', ha='center', zorder=99)
    tag(ax, -22, 0, 99, '1', '#1d2f4f'); tag(ax, 65, 0, 99, '2', '#2f6fd0'); tag(ax, 88, 32, 99, '3', '#2a8c7a')
    for (x, y, t) in [(-48, 30, 'USB-C out\nthis side')]:
        ax.text(x, y + 20, 99, t, fontsize=9, color='#1d2f4f', ha='center', zorder=99)
    ax.text(55, -58, 99, 'HEAD  -->', fontsize=12, weight='bold', ha='center', zorder=99)
    frame3d(ax, v, zoom=1.45); ax.view_init(90, -90)
    plt.savefig(f'{OUT}/fig_top.png', dpi=150, bbox_inches='tight'); plt.close(fig); trim(f'{OUT}/fig_top.png')

# ======== FIG 3: belly (robot turned upside down) with power wires ========
ZW = 21.0                                   # wires drawn just under the modules (closest to the viewer)
BELLY_WIRES = [
 (R, 5, [(25, 31), (25, 22), (19, -6)], '1'),                         # pack + (from the plug, down the slot) -> INA VIN+
 (R, 5, [(17, -20), (15, -20)], '2'),                                  # INA VIN- -> buck IN+
 (R, 3, [(17, -20), (14, -22), (8, -8), (8, 4), (12.5, 9)], '3'),     # INA VIN- -> L7805 IN
 (K, 5, [(25, -31), (20, -26), (15, -24)], '4'),                         # pack - (down slot) -> buck IN-
 (R, 5, [(-39, -8), (-44, -6), (-44, 14), (-39, 14)], '5'),            # buck OUT+ -> relay COM
 (R, 6, [(-39, 20), (-46, 20), (-46, 2.2), (44, 2.2)], '6'),           # relay NO -> servo + bus
 (K, 6, [(-39, -20), (-47, -20), (-47, -2.2), (44, -2.2)], '7'),       # buck OUT- -> servo GND bus
 (K, 3, [(12.5, 12), (5, 12), (5, -16), (-2, -24)], '8'),              # L7805 GND -> GND
 (O, 3, [(12.5, 15), (4, 22), (0, 31)], '9'),                          # L7805 OUT -> slot -> ESP32 VIN
 (Y, 2, [(11, 8), (-6, 31)], '10'),                                    # relay VCC/GND/IN -> slot -> ESP32
 ('#1e88e5', 2, [(39, -10), (36, -25), (25, -31)], '11'),              # INA219 header -> slot -> ESP32
]
TERMS = [((19, -7), 'VIN+'), ((19, -19), 'VIN-'), ((14, -22.5), 'IN'), ((-37.5, -12), 'OUT'), ((-37, 16), 'COM / NO'),
         ((10, 21), 'VCC GND IN'), ((14.5, 16), 'I G O'), ((38, -6), 'pins')]
def fig_belly():
    fig = plt.figure(figsize=(13, 9)); ax = fig.add_subplot(111, projection='3d'); ax.computed_zorder = False
    ax.set_proj_type('ortho')
    items = [('frame', FRAME_T, '#9fb4c2', 0, 0)] + [(f'mg{l}', mg_t(l), '#2b2b2b', 0, 0) for l in LEGS] \
            + [('tailsg', sg_tail_t(), '#2f5fb3', 0, 0)] + comp_items(BELLY_KEYS)
    v = scene(ax, items, light=(0.2, -0.3, -1))
    for c, w, pts, lab in BELLY_WIRES:
        p = np.array(pts, float); ax.plot(p[:, 0], p[:, 1], np.full(len(p), ZW), color=c, lw=w, solid_capstyle='round', zorder=50)
    for (sx, sy) in LEGS.values():         # servo leads leave the bus through the rib holes
        for sign, c in ((1, R), (-1, K)):
            ax.plot([sx * 44, sx * 52, sx * MG_CX], [sign * 2.2, sy * 10, sy * 18], [ZW] * 3, color=c, lw=1.4, zorder=49)
    for c, w, pts, lab in BELLY_WIRES:
        a, b = np.array(pts[0], float), np.array(pts[1], float); m = (a + b) / 2
        ax.text(m[0], m[1], ZW - 1, lab, fontsize=8, color='white', weight='bold', ha='center', va='center', zorder=95,
                bbox=dict(boxstyle='round,pad=0.15', fc=c if c != Y else '#2e7d32', ec='none'))
    for (x, y), t in TERMS:
        ax.text(x, y, ZW - 2, t, fontsize=7.5, color='#111', ha='center', va='center', zorder=96, bbox=dict(boxstyle='round,pad=0.1', fc='#ffffffcc', ec='none'))
    for k in BELLY_KEYS:
        n, name, lo, hi, col = COMP[k]
        tag(ax, (lo[0] + hi[0]) / 2 - (8 if k in ('buck', 'relay') else 0), (lo[1] + hi[1]) / 2, ZW - 3, str(n), col, fs=13)
    tag(ax, 30, 0, ZW - 3, '10', '#e53935', fs=11)
    ax.text(70, -44, ZW, 'HEAD  -->', fontsize=12, weight='bold', ha='center', zorder=99)
    ax.text(-75, -44, ZW, 'TAIL', fontsize=12, weight='bold', ha='center', zorder=99)
    frame3d(ax, v, zoom=1.45); ax.view_init(-90, -90)
    plt.savefig(f'{OUT}/fig_belly.png', dpi=150, bbox_inches='tight'); plt.close(fig); trim(f'{OUT}/fig_belly.png')

# ======== FIG 4: 3D x-ray wiring view ========
def fig_xray():
    fig = plt.figure(figsize=(13, 8.5)); ax = fig.add_subplot(111, projection='3d'); ax.computed_zorder = False
    items = [(n, s, c, h, t) for (n, s, c, h, t) in base_items(legs=True)] + comp_items(DECK_KEYS + BELLY_KEYS)
    items += [('tray', TRAY_T3, '#e8e2d0', 0, 0),
              ('battery', tbox([BATT['X0'], -21.5, SHELL_RIM], [BATT['X0'] + 93, 21.5, SHELL_RIM + 15]), '#3d3d3d', 0, 0)]
    v = scene(ax, items, alpha=0.28)
    draw_wires(ax, WIRES_POWER); draw_wires(ax, SIGNAL_WIRES)
    frame3d(ax, v, zoom=1.3); ax.view_init(28, -62)
    plt.savefig(f'{OUT}/fig_xray.png', dpi=150, bbox_inches='tight'); plt.close(fig); trim(f'{OUT}/fig_xray.png')

def check():
    """mock parts must not hit the frame, the servos, the moving arms or the tray"""
    frame = make_frame(); tray = make_battery_tray(); res = {}
    for k in BELLY_KEYS + DECK_KEYS:
        s = comp_shape(k)
        res[k + ' vs frame'] = overlap(s, frame, 0.5)
        for l in LEGS:
            res[f'{k} vs mg_{l}'] = overlap(s, mg_dummy(LEGS[l][0] > 0, LEGS[l][1] > 0), 0.5)
            if k in DECK_KEYS:
                for psi in (-40, 0, 40):
                    res[f'{k} vs arm_{l}{psi}'] = overlap(s, place_leg_part(make_arm_local(), l, psi), 0.5)
        res[k + ' vs tray'] = overlap(s, tray, 0.5)
        res[k + ' below belly floor'] = max(0.0, 24.0 - COMP[k][2][2])
    bad = {k: v for k, v in res.items() if v > 0}
    print('component checks', len(res), 'problems', bad)
    return bad

if __name__ == '__main__':
    what = sys.argv[1:] or ['check', 'overview', 'top', 'belly', 'xray']
    if 'check' in what: check()
    if 'overview' in what: fig_overview()
    if 'top' in what: fig_top()
    if 'belly' in what: fig_belly()
    if 'xray' in what: fig_xray()
    print('done')
