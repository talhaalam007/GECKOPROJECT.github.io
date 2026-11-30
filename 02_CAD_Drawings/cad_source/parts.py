"""GeckoBot v2 - all printable parts (Ender 3 V2, PLA, 0.4 mm nozzle).

Body coordinates: x forward, y left, z up, ground at z = 0.  Units: mm.
Each make_*() returns the part in BODY coordinates (for the assembly check);
print_*() returns it laid flat in its print orientation with its lowest point at z = 0.
"""
import math, numpy as np
from sdf import *

# ---------------- servo reference dimensions (measure yours; change here) ----------------
MG = dict(L=40.7, W=19.7, E=27.0, H=37.0, SPL=42.9, SX=10.2, EAR_SPAN=54.0, HOLE_L=48.5, HOLE_W=10.0, EAR_T=2.5)
SG = dict(L=22.8, W=12.2, H=22.7, SX=5.9, EAR_TOP=4.3, EAR_T=2.5, EAR_SPAN=32.3, HOLE=27.8)
CLR = 0.3            # clearance per side for pockets/windows
PILOT_MG = 2.5       # pilot hole for MG995 self-tapping screws
PILOT_SG = 1.7       # pilot hole for SG90 self-tapping screws
PIN_HOLE = 2.0       # hinge pin = 1.75 mm filament

# ---------------- layout ----------------
DECK_TOP, DECK_T = 51.4, 3.0
DECK_BOT = DECK_TOP - DECK_T
WALL_BOT, WALL_T = 24.0, 2.4
FRAME_X = (-95.0, 95.0); FRAME_Y = 37.0
SH_X, SH_Y = 75.0, 24.0                  # shoulder axes at (+-75, +-24)
MG_CX = SH_X - (MG['L'] / 2 - MG['SX'])   # case centre x of front shoulder servo
SERVO_BOT = DECK_TOP - MG['E']            # bottom of MG995 case
HUB_BOT = SERVO_BOT + MG['SPL'] - 1.5     # underside of shoulder hub (sits on horn)
HUB_TOP = HUB_BOT + 6.0
L1, ZE = 58.0, 44.0                       # elbow axis: 58 mm out from shoulder axis, 44 mm above ground
L2 = ZE                                   # elbow axis to sole (forearm vertical)
XT = 6.0                                  # SG90 top face (horn side) x position in leg frame
FIN = (XT - SG['EAR_TOP'] - SG['EAR_T'] - 4.0, XT - SG['EAR_TOP'] - SG['EAR_T'])   # fin slab in leg x
FA = (XT + 3.8, XT + 3.8 + 4.5)           # forearm plate slab in leg x
FA_XC = (FA[0] + FA[1]) / 2
PAD_T, PLATE_T = 2.5, 2.0
PIN_Z = 10.0                              # wrist pin height above ground
TAIL_X = -99.0                            # tail servo shaft
POSTS = [(36, 30), (36, -30), (-36, 30), (-36, -30)]
SHELL_RIM = HUB_TOP + 2.2 + 9.0           # shell + battery tray sit above everything that moves and above the breadboard wiring
HEAD_X0, HEAD_RIM = 92.5, 55.0

# ============================ FRAME ============================
def rrect(x0, x1, y0, y1, r, n=8):
    pts = []
    for cx, cy, a0 in [(x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270)]:
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n); pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts

def mg_pocket(front, left):
    sx = 1 if front else -1; sy = 1 if left else -1
    cx, cy = sx * MG_CX, sy * SH_Y
    cut = box([cx - MG['L'] / 2 - CLR, cy - MG['W'] / 2 - CLR, WALL_BOT - 5], [cx + MG['L'] / 2 + CLR, cy + MG['W'] / 2 + CLR, DECK_TOP + 5])
    for dx in (-MG['HOLE_L'] / 2, MG['HOLE_L'] / 2):
        for dy in (-MG['HOLE_W'] / 2, MG['HOLE_W'] / 2):
            cut = cut | box([cx + dx - 0.9 - PILOT_MG / 2, cy + dy - PILOT_MG / 2, DECK_BOT - 8], [cx + dx + 0.9 + PILOT_MG / 2, cy + dy + PILOT_MG / 2, DECK_TOP + 1], r=PILOT_MG / 2 - 0.01)
    return cut

def make_frame():
    outline = rrect(FRAME_X[0], FRAME_X[1], -FRAME_Y, FRAME_Y, 8)
    deck = extrude('z', outline, DECK_BOT, DECK_TOP)
    tab = box([-110, -12, DECK_BOT], [-90, 12, DECK_TOP], r=0.5)
    inner = rrect(FRAME_X[0] + WALL_T, FRAME_X[1] - WALL_T, -FRAME_Y + WALL_T, FRAME_Y - WALL_T, 8 - WALL_T)
    walls = extrude('z', outline, WALL_BOT, DECK_BOT + 0.5) - extrude('z', inner, WALL_BOT - 1, DECK_BOT + 1)
    ribs = union(box([40.6, -FRAME_Y + 1, WALL_BOT], [43.0, FRAME_Y - 1, DECK_BOT + 0.5]),
                 box([-43.0, -FRAME_Y + 1, WALL_BOT], [-40.6, FRAME_Y - 1, DECK_BOT + 0.5]),
                 box([43.0, -1.2, WALL_BOT], [FRAME_X[1] - 1, 1.2, DECK_BOT + 0.5]),
                 box([-81.0, -1.2, WALL_BOT], [-43.0, 1.2, DECK_BOT + 0.5]))
    tabwalls = union(box([-110, 9.6, 38], [-93, 12, DECK_BOT + 0.5]), box([-110, -12, 38], [-93, -9.6, DECK_BOT + 0.5]),
                     box([-110, -12, 38], [-107.6, 12, DECK_BOT + 0.5]))
    body = union(deck, tab, walls, ribs, tabwalls)
    cuts = [mg_pocket(f, l) for f in (True, False) for l in (True, False)]
    # tail SG90 (vertical, shaft up, shaft toward the rear)
    tcx = TAIL_X + (SG['L'] / 2 - SG['SX'])
    cuts.append(box([tcx - SG['L'] / 2 - CLR, -SG['W'] / 2 - CLR, 30], [tcx + SG['L'] / 2 + CLR, SG['W'] / 2 + CLR, DECK_TOP + 5]))
    for dx in (-SG['HOLE'] / 2, SG['HOLE'] / 2):
        cuts.append(cyl('z', (tcx + dx, 0), PILOT_SG / 2, DECK_BOT - 8, DECK_TOP + 1))
    cuts.append(box([-98, -7.5, 33], [-90, 7.5, DECK_BOT - 0.01]))           # rear wall window for tail servo body
    # side-wall windows (lighter, wiring access)
    for sy in (1, -1):
        for (x0, x1) in ((-30, -3), (3, 30)):            # two 27 mm windows per side (short bridges)
            cuts.append(box([x0, sy * FRAME_Y - 4, 28], [x1, sy * FRAME_Y + 4, 45.5], r=2))
    cuts.append(box([86, -10, 28], [100, 10, 45.5], r=2)); cuts.append(box([-100, -10, 28], [-86, 10, 32], r=1))
    # rib wiring holes
    for sx in (41.8, -41.8):
        for yy in (-18, 0, 18):
            cuts.append(cyl('x', (yy, 36), 4.5, sx - 3, sx + 3))
    for x0 in (60, -62):
        cuts.append(cyl('y', (x0, 36), 4.0, -3, 3))
    # shell post holes, HC-SR04 bracket holes, cable slots
    for (px, py) in POSTS: cuts.append(cyl('z', (px, py), 2.6, DECK_BOT - 1, DECK_TOP + 1))
    for yy in (7, -7): cuts.append(cyl('z', (90, yy), 1.5, DECK_BOT - 1, DECK_TOP + 1))
    for (cx, cy) in [(-25, 31), (0, 31), (25, 31), (-25, -31), (0, -31), (25, -31), (0, 0)]:
        cuts.append(box([cx - 5, cy - 2.6, DECK_BOT - 1], [cx + 5, cy + 2.6, DECK_TOP + 1], r=2.5))
    return subtract(body, *cuts)

def print_frame():
    return flip_upside_down(make_frame(), DECK_TOP)

# ============================ UPPER ARM (x4, identical) ============================
def make_arm_local():
    hub = cyl('z', (0, 0), 14.5, HUB_BOT, HUB_TOP)
    beam = box([-8, 0, HUB_BOT], [4, 72, HUB_TOP], r=1.0)
    fin = extrude('x', [(24, HUB_BOT + 0.5), (72, HUB_BOT + 0.5), (72, 30), (64, 22), (46, 22), (24, 44)], FIN[0], FIN[1])
    gus = extrude('x', [(17, HUB_BOT + 0.5), (24, HUB_BOT + 0.5), (24, HUB_BOT - 3.3)], -8, 4)
    body = union(hub, beam, fin, gus)
    pocket = union(cyl('z', (0, 0), 12.75, HUB_BOT - 1, HUB_BOT + 3.4),
                   box([-5.25, 0, HUB_BOT - 1], [5.25, 26, HUB_BOT + 3.4], r=1.0))
    zc = ZE + SG['SX'] - SG['L'] / 2           # SG90 case centre height
    win = box([FIN[0] - 1, L1 - SG['W'] / 2 - CLR, ZE - (SG['L'] - SG['SX']) - CLR], [FIN[1] + 1, L1 + SG['W'] / 2 + CLR, ZE + SG['SX'] + CLR])
    cuts = [pocket, cyl('z', (0, 0), 3.75, HUB_BOT - 1, HUB_TOP + 1), win,
            cyl('x', (L1, zc - SG['HOLE'] / 2), PILOT_SG / 2, FIN[0] - 1, FIN[1] + 1),
            cyl('x', (L1, zc + SG['HOLE'] / 2), PILOT_SG / 2, FIN[0] - 1, FIN[1] + 1),
            box([-4, 36, HUB_BOT + 1.5], [2, 66, HUB_TOP - 1.5], r=1.5)]          # lightening slot in beam
    return subtract(body, *cuts)

def print_arm():
    return flip_upside_down(make_arm_local(), HUB_TOP)

# ============================ FOREARM (x4, identical) ============================
def make_forearm_local():
    """flat y-z profile, 4.5 mm thick in x; ankle pin runs along x (foot ROLLS, stays flat)"""
    yc = L1
    prof = extrude('x', [(yc - 5, ZE), (yc + 5, ZE), (yc + 5, 26), (yc + 3.5, 21), (yc + 3.5, PIN_Z), (yc - 3.5, PIN_Z), (yc - 3.5, 21), (yc - 5, 26)], FA[0], FA[1])
    body = union(prof, cyl('x', (yc, ZE), 9.0, FA[0], FA[1]), cyl('x', (yc, PIN_Z), 3.5, FA[0], FA[1]))
    pocket = union(cyl('x', (yc, ZE), 4.25, FA[0] - 1, FA[0] + 2.8),
                   box([FA[0] - 1, yc - 3.2, ZE - 20], [FA[0] + 2.2, yc + 3.2, ZE], r=0.8))
    cuts = [pocket, cyl('x', (yc, ZE), 2.5, FA[0] - 1, FA[1] + 1), cyl('x', (yc, PIN_Z), PIN_HOLE / 2, FA[0] - 1, FA[1] + 1)]
    return subtract(body, *cuts)

def print_forearm():
    a = make_forearm_local()
    return transform(a, lambda x, y, z: (FA[1] - z, y, x), [a.lo[2], a.lo[1], 0], [a.hi[2], a.hi[1], FA[1] - FA[0]])

# ============================ FOOT (gecko outline, toes forward) ============================
TOES = [(-64, 18), (-32, 21), (0, 22), (32, 21), (64, 18)]
TOE_ROOT = (2.0, 0.0)

def foot2d(px, py, grow=0.0):
    d = np.sqrt(((px + 3) / 12.0) ** 2 + (py / 11.0) ** 2) * 11.0 - 11.0       # palm (approx ellipse)
    for ang, ln in TOES:
        a = math.radians(ang); ux, uy = math.cos(a), math.sin(a)
        bx, by = TOE_ROOT[0] + 4 * ux, TOE_ROOT[1] + 4 * uy
        tx, ty = TOE_ROOT[0] + ln * ux, TOE_ROOT[1] + ln * uy
        wx, wy = px - bx, py - by; ex, ey = tx - bx, ty - by
        t = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey), 0, 1)
        cap = np.sqrt((wx - ex * t) ** 2 + (wy - ey * t) ** 2) - 2.6
        # expanded toe pad (gecko scansors) on the distal half
        cx, cy = TOE_ROOT[0] + (ln - 4.0) * ux, TOE_ROOT[1] + (ln - 4.0) * uy
        u = (px - cx) * ux + (py - cy) * uy; v = -(px - cx) * uy + (py - cy) * ux
        pad = np.sqrt((u / 6.0) ** 2 + (v / 4.2) ** 2) * 4.2 - 4.2
        d = np.minimum(d, np.minimum(cap, pad))
    return d - grow

FOOT_LO, FOOT_HI = (-16, -23), (30, 23)

def foot_prism(z0, z1, grow=0.0):
    return extrude_fn('z', lambda a, b: foot2d(a, b, grow), (FOOT_LO[0] - grow, FOOT_LO[1] - grow), (FOOT_HI[0] + grow, FOOT_HI[1] + grow), z0, z1)

FOOT_PIN_Z = PIN_Z - PAD_T           # pin height in foot coordinates (plate bottom = 0)
FA_T = FA[1] - FA[0]                 # forearm thickness (4.5)
CLEV_IN = FA_T / 2 + 0.3             # clevis inner face (x) - 0.3 mm clearance each side
CLEV_OUT = CLEV_IN + 2.5
ROLL_STOP = 40.0                     # foot hangs level by gravity; this stop only stops it flipping over

def make_foot():
    plate = foot_prism(0, PLATE_T)
    bar_z = FOOT_PIN_Z + 6.0
    slot = 3.5 + 6.0 * math.tan(math.radians(ROLL_STOP))       # forearm half-width + travel at bar height
    tabs = union(box([-CLEV_OUT, -11.5, 1.0], [-CLEV_IN, 11.5, bar_z + 2.0], r=0.8), box([CLEV_IN, -11.5, 1.0], [CLEV_OUT, 11.5, bar_z + 2.0], r=0.8))
    bar = subtract(box([-CLEV_OUT + 0.5, -11.5, bar_z], [CLEV_OUT - 0.5, 11.5, bar_z + 2.0], r=0.5), box([-CLEV_IN - 0.01, -slot, bar_z - 1], [CLEV_IN + 0.01, slot, bar_z + 3]))
    body = union(plate, tabs, bar)
    cuts = [cyl('x', (0, FOOT_PIN_Z), PIN_HOLE / 2, -CLEV_OUT - 1, CLEV_OUT + 1)]
    holes = [(-10, -6), (-10, 6), (-5, -7.5), (-5, 7.5), (-12.5, 0), (0, -12), (0, 12), (7, -6), (7, 6), (10, 0)]
    for ang, ln in TOES:
        a = math.radians(ang); holes.append((TOE_ROOT[0] + (ln - 4) * math.cos(a), TOE_ROOT[1] + (ln - 4) * math.sin(a)))
        holes.append((TOE_ROOT[0] + (ln - 11) * math.cos(a), TOE_ROOT[1] + (ln - 11) * math.sin(a)))
    for hx, hy in holes:
        if abs(hx) < CLEV_OUT + 1.2 and abs(hy) < 12.5: continue
        cuts.append(cyl('z', (hx, hy), 0.8, -1, PLATE_T + 1))
    return subtract(body, *cuts)

# ============================ SILICONE PAD MOULDS (single or four cavities; distributed mould uses one) ============================
MOLD_FLOOR, MOLD_LAM = 2.2, 1.0
MOLD_ORIGINS = [(-27, -25.5), (-27, 25.5), (23, -25.5), (23, 25.5)]

def lamellae2d_3d(x, y, z, ox, oy):
    """grooves 1.0 wide, pitch 2.0, depth MOLD_LAM, leaning 30 deg back toward the heel"""
    px, py = x - ox, y - oy
    lean = (MOLD_FLOOR - z) * math.tan(math.radians(30))
    d = np.full(np.broadcast(px, py, z).shape, 1e3, dtype=np.float32)
    for ang, ln in TOES:
        a = math.radians(ang); ux, uy = math.cos(a), math.sin(a)
        u = (px - TOE_ROOT[0]) * ux + (py - TOE_ROOT[1]) * uy + lean
        v = -(px - TOE_ROOT[0]) * uy + (py - TOE_ROOT[1]) * ux
        cx = ln - 4.0
        inpad = np.sqrt(((u - lean - cx) / 5.0) ** 2 + (v / 3.2) ** 2) - 1.0        # stay 1 mm inside the pad
        g = np.abs(np.mod(u, 2.0) - 1.0) - 0.5
        d = np.minimum(d, np.maximum(g, inpad * 3.2))
    # palm: transverse grooves
    u = px + lean
    g = np.abs(np.mod(u, 2.0) - 1.0) - 0.5
    palm = np.sqrt(((px + 3) / 10.0) ** 2 + (py / 9.0) ** 2) * 9.0 - 9.0
    d = np.minimum(d, np.maximum(g, palm))
    return np.maximum(d, np.maximum(MOLD_FLOOR - MOLD_LAM - z, z - MOLD_FLOOR - 0.01))

def make_mold(lamellae, origins=None):
    origins = origins or MOLD_ORIGINS
    if origins == [(0, 0)]:                       # single re-usable cavity: 5 mm walls round the foot outline
        lo = [FOOT_LO[0] - 5, FOOT_LO[1] - 5, 0]; hi = [FOOT_HI[0] + 5, FOOT_HI[1] + 5, MOLD_FLOOR + PAD_T + PLATE_T]
    else:
        lo = [-48, -51.5, 0]; hi = [58, 51.5, MOLD_FLOOR + PAD_T + PLATE_T]
    block = box(lo, hi, r=1.5)
    cuts = []
    for ox, oy in origins:
        cuts.append(translate(foot_prism(MOLD_FLOOR, MOLD_FLOOR + PAD_T + 0.01), (ox, oy, 0)))
        cuts.append(translate(foot_prism(MOLD_FLOOR + PAD_T, hi[2] + 1, grow=0.35), (ox, oy, 0)))
        if (lamellae is True) or (lamellae == 'mixed' and oy < 0):
            cuts.append(S((lambda ox, oy: (lambda x, y, z: lamellae2d_3d(x, y, z, ox, oy)))(ox, oy),
                          [ox + FOOT_LO[0], oy + FOOT_LO[1], MOLD_FLOOR - MOLD_LAM - 0.1], [ox + FOOT_HI[0], oy + FOOT_HI[1], MOLD_FLOOR + 0.1]))
    # finger notches to lift plates out
    for ox, oy in origins:
        cuts.append(cyl('z', (ox - 17.5, oy), 3.5, MOLD_FLOOR + PAD_T, hi[2] + 1))
    return subtract(block, *cuts)

# ============================ TAIL ============================
TAIL_HUB_BOT = DECK_TOP - (SG['H'] - SG['EAR_TOP'] - SG['EAR_T']) + SG['H'] + 3.8

def make_tail():
    hz = TAIL_HUB_BOT
    hub = cyl('z', (TAIL_X, 0), 9.5, hz, hz + 4.5)
    seg1 = round_cone((TAIL_X - 6, 0, hz + 3.5), (-135, 0, 52), 5.5, 5.0)
    seg2 = round_cone((-135, 0, 52), (-212, 0, 8.5), 5.0, 2.8)
    body = intersect(union(hub, seg1, seg2), box([-230, -4.5, 0], [-85, 4.5, 80]))
    pocket = union(cyl('z', (TAIL_X, 0), 4.25, hz - 1, hz + 2.8), box([TAIL_X - 19, -3.2, hz - 1], [TAIL_X, 3.2, hz + 2.2], r=0.8))
    return subtract(body, pocket, cyl('z', (TAIL_X, 0), 2.5, hz - 1, hz + 6))

def print_tail():
    a = make_tail()
    return transform(a, lambda x, y, z: (x, 4.5 - z, y), [a.lo[0], a.lo[2], 0], [a.hi[0], a.hi[2], 9])

# ============================ HC-SR04 BRACKET ============================
def make_hc_bracket():
    base = box([84, -20.5, DECK_TOP], [97.5, 20.5, DECK_TOP + 3], r=0.8)
    plate = box([95, -20.5, DECK_TOP], [97.5, 20.5, DECK_TOP + 25], r=0.8)
    gus = union(*[extrude('y', [(84, DECK_TOP + 2.9), (95.1, DECK_TOP + 2.9), (95.1, DECK_TOP + 14)], yy - 1.2, yy + 1.2) for yy in (-18, 18)])
    cuts = [cyl('z', (90, yy), 1.5, DECK_TOP - 1, DECK_TOP + 5) for yy in (7, -7)]
    cuts.append(box([94, -6, DECK_TOP + 3.5], [99, 6, DECK_TOP + 9], r=1))       # pin/wire pass-through
    return subtract(union(base, plate, gus), *cuts)

def print_hc_bracket():
    a = make_hc_bracket()
    return transform(a, lambda x, y, z: (97.5 - z, y, x), [a.lo[2], a.lo[1], 0], [a.hi[2], a.hi[1], 97.5 - a.lo[0]])

# ============================ SHELL POSTS (x4) ============================
TRAY_T = 2.5                              # battery tray sits on the posts, the shell sits on the tray
POST_LEN = SHELL_RIM - DECK_TOP - TRAY_T
def make_post():
    return union(cyl('z', (0, 0), 4.0, 0, POST_LEN), cyl('z', (0, 0), 2.4, -2.8, 0), cyl('z', (0, 0), 2.4, POST_LEN, POST_LEN + 5.5))

def print_post():
    return translate(make_post(), (0, 0, 2.8))

# ============================ GECKO SHELL ============================
def shell_outer():
    trunk = ellipsoid((-18, 0, SHELL_RIM), (90, 58, 30))
    head = ellipsoid((95, 0, 72), (28, 26, 20))
    eyes = union(sphere((99, 15.5, 85), 6.5), sphere((99, -15.5, 85), 6.5))
    s = smooth_union(smooth_union(trunk, head, 16), eyes, 4)
    return S(s.f, [-110, -60, 50], [125, 60, SHELL_RIM + 32])

T_SHELL = 1.2                    # 3 perimeters at 0.4 mm
def shell_solid(region):
    out = shell_outer()
    hollow = shell(out, T_SHELL)
    def allowed(x, y, z):
        trunk_ok = SHELL_RIM - z
        head_ok = np.maximum(np.maximum(HEAD_X0 - x, HEAD_RIM - z), np.abs(y) - 40)
        return np.minimum(trunk_ok, head_ok)
    clip = S(allowed, [-200, -100, 0], [200, 100, 200])
    sockets = []
    for (px, py) in POSTS:
        tube = cyl('z', (px, py), 5.5, SHELL_RIM, 110)
        sockets.append(intersect(tube, offset(out, -0.5)))
    holes = [cyl('x', (yy, 69.0), 11.0, 100, 130) for yy in (13, -13)]
    body = subtract(union(hollow, *sockets), *holes, *[cyl('z', (px, py), 2.55, SHELL_RIM - 1, SHELL_RIM + 6) for px, py in POSTS])
    body = intersect(body, clip)
    keepout = union(offset(make_hc_bracket(), 1.0),
                    box([96.5, -23.5, 58], [100.5, 23.5, 80]),                      # HC-SR04 board
                    cyl('x', (13, 69), 9.0, 98, 113), cyl('x', (-13, 69), 9.0, 98, 113), # transducers
                    box([95, -9, 44], [109, 9, 60]))                                  # pins + jumper plugs
    body = subtract(body, keepout)
    if region == 'rear':
        keep = box([-130, -100, 0], [10, 100, 200])
        lap = intersect(intersect(offset(shell_outer(), -T_SHELL), S(lambda x, y, z: -(shell_outer().f(x, y, z) + T_SHELL + 1.2), [-200] * 3, [200] * 3)), box([9, -100, SHELL_RIM], [17, 100, 200]))
        return union(intersect(body, keep), lap)
    if region == 'front':
        keep = box([10, -100, 0], [HEAD_X0, 100, 200])
        lap = intersect(intersect(offset(shell_outer(), -T_SHELL), S(lambda x, y, z: -(shell_outer().f(x, y, z) + T_SHELL + 1.2), [-200] * 3, [200] * 3)), box([HEAD_X0 - 0.01, -100, SHELL_RIM], [HEAD_X0 + 6, 100, 200]))
        return subtract(union(intersect(body, keep), lap), keepout)
    keep = box([HEAD_X0, -100, 0], [140, 100, 200])
    return intersect(body, keep)

def print_shell(region):
    s = shell_solid(region)
    zb = HEAD_RIM if region == 'head' else SHELL_RIM
    lo = list(s.lo); lo[2] = zb
    return translate(S(s.f, lo, s.hi), (0, 0, -zb))

# ============================ BATTERY TRAY (2 x 18650 holder, 93 x 43 x 15) ============================
BATT = dict(L=93.0, W=43.0, H=15.0, X0=-64.0)     # holder footprint on the tray (x from X0 to X0+L)
def make_battery_tray():
    z0 = SHELL_RIM - TRAY_T
    plate = box([-70, -34, z0], [40, 34, z0 + TRAY_T], r=1.5)
    x0, x1, w = BATT['X0'] - 0.5, BATT['X0'] + BATT['L'] + 0.5, BATT['W'] / 2 + 0.5
    rim = subtract(box([x0 - 2, -w - 2, z0], [x1 + 2, w + 2, z0 + TRAY_T + 3], r=1),
                   box([x0, -w, z0 + TRAY_T - 0.01], [x1, w, z0 + TRAY_T + 4]),
                   box([x1 - 1, -8, z0 + TRAY_T - 0.01], [x1 + 3, 8, z0 + TRAY_T + 4]))      # gap for the holder's wires
    cuts = [cyl('z', (px, py), 2.6, z0 - 1, z0 + TRAY_T + 1) for px, py in POSTS]
    for cx in (-48, -24, 0, 22):                                                            # lightening under the holder
        cuts.append(box([cx - 8, -14, z0 - 1], [cx + 8, 14, z0 + TRAY_T + 1], r=3))
    for sy in (1, -1):
        cuts.append(box([-62, sy * 28 - 3, z0 - 1], [-44, sy * 28 + 3, z0 + TRAY_T + 1], r=2.5))   # wire / strap slots
    return subtract(union(plate, rim), *cuts)

def print_battery_tray():
    return translate(make_battery_tray(), (0, 0, -(SHELL_RIM - TRAY_T)))
