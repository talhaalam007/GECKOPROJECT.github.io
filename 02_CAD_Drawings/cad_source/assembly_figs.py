import os
"""Step-by-step assembly pictures (from the real CAD) for the assembly manual."""
import sys, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from manual_figs import *          # FRAME_T, ARM_T, mg_t, sg_elbow_t, scene, frame3d, tag, trim, tbox, tcyl, cat ...
from render import mesh, pose
from assembly import forearm_in_leg, foot_in_leg

OUTA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '04_Manufacturing', 'assembly_steps') + '/'; os.makedirs(OUTA, exist_ok=True)
OLD, NEW, SERVO_MG, SERVO_SG, HORN = '#d6d0c2', '#f08a3c', '#2b2b2b', '#2f5fb3', '#fafafa'

# ---------- extra meshes ----------
def spl_sg(): return tcyl('x', (L1, ZE), 2.4, XT, XT + 3.6, 16)
def sg_elbow_full(): return cat(sg_elbow_t(), spl_sg())
def horn_mg_local():
    z0 = HUB_BOT - 0.6
    return cat(tcyl('z', (0, 0), 5.5, z0 - 2.5, z0 + 3.0, 24), tcyl('z', (0, 0), 12.0, z0 + 0.8, z0 + 3.0, 40))   # round disc horn
def horn_sg_forearm_local():
    x0 = FA[0] - 0.4
    return cat(tcyl('x', (L1, ZE), 3.6, x0, x0 + 2.4, 20), tbox([x0, L1 - 2.4, ZE - 15], [x0 + 1.5, L1 + 2.4, ZE]), tcyl('x', (L1, ZE - 15), 2.4, x0, x0 + 1.5, 12))
def horn_sg_tail():
    hz = TAIL_HUB_BOT
    return cat(tcyl('z', (TAIL_X, 0), 3.6, hz - 0.6, hz + 1.8, 20), tbox([TAIL_X - 15, -2.4, hz - 0.6], [TAIL_X, 2.4, hz + 0.9]))
SH_STL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'STL') + '/'
def shell_t(name, zb): return read_stl(SH_STL + name + '.stl') + np.array([0, 0, zb])
FA_LOCAL = mesh('fa_local12', forearm_in_leg(12), 0.3, 6000)
FT_LOCAL = {fl: mesh(f'ft_local12_{int(fl)}', foot_in_leg(12, None, fl), 0.4, 6000) for fl in (False, True)}
def leg_parts(l, what):
    sy = LEGS[l][1]; out = []
    if 'arm' in what: out.append((f'arm{l}', leg_place(ARM_T, l, 0)))
    if 'hornmg' in what: out.append((f'hmg{l}', leg_place(horn_mg_local(), l, 0)))
    if 'sg' in what: out.append((f'sge{l}', leg_place(sg_elbow_full(), l, 0)))
    if 'fa' in what: out.append((f'fa{l}', leg_place(cat(FA_LOCAL, horn_sg_forearm_local()), l, 0)))
    if 'foot' in what: out.append((f'ft{l}', leg_place(FT_LOCAL[sy < 0], l, 0)))
    return out

def build(stage):
    """returns list of (name, tris, colour) for the robot after `stage` steps; parts added in this stage are orange"""
    it = []
    def add(name, tris, col, st): it.append((name, tris, NEW if st == stage else col))
    add('frame', FRAME_T, OLD, 0)
    for l in LEGS: add(f'mg{l}', mg_t(l), SERVO_MG, 1)
    if stage >= 2: add('tailsg', cat(sg_tail_t(), tcyl('z', (TAIL_X, 0), 2.4, DECK_TOP + 4, TAIL_HUB_BOT, 12)), SERVO_SG, 2)
    if stage >= 4:
        for l in LEGS:
            for n, t in leg_parts(l, ['arm']): add(n, t, OLD, 4)
    if stage >= 5:
        for l in LEGS:
            for n, t in leg_parts(l, ['sg']): add(n, t, SERVO_SG, 5)
    if stage >= 6:
        for l in LEGS:
            for n, t in leg_parts(l, ['fa']): add(n, t, OLD, 6)
    if stage >= 7:
        for l in LEGS:
            for n, t in leg_parts(l, ['foot']): add(n, t, OLD, 7)
    if stage >= 8: add('tail', cat(TAIL_T, horn_sg_tail()), OLD, 8)
    if stage >= 9:
        add('hcb', HCB_T, OLD, 9); add('hc', comp_tris('hc'), '#2a8c7a', 9)
    if stage >= 10:
        add('posts', POST_T, OLD, 10); add('tray', TRAY_T3, OLD, 10)
        add('batt', tbox([BATT['X0'], -21.5, SHELL_RIM], [BATT['X0'] + 93, 21.5, SHELL_RIM + 15]), '#3d3d3d', 10)
    if stage >= 11:
        add('sh_r', shell_t('10_Shell_Rear_x1', SHELL_RIM), OLD, 11)
        add('sh_f', shell_t('11_Shell_Front_x1', SHELL_RIM), OLD, 11)
        add('sh_h', shell_t('12_Shell_Head_x1', HEAD_RIM), OLD, 11)
    return it

def subdivide(t, maxlen=7.0):
    """split long triangles so matplotlib's depth sorting works (hidden parts stop showing through walls)"""
    out = []
    for _ in range(6):
        e = np.max(np.linalg.norm(t[:, [1, 2, 0]] - t, axis=2), axis=1)
        big = e > maxlen
        out.append(t[~big]); t = t[big]
        if len(t) == 0: break
        a, b, c = t[:, 0], t[:, 1], t[:, 2]; ab, bc, ca = (a + b) / 2, (b + c) / 2, (c + a) / 2
        t = np.concatenate([np.stack(x, 1) for x in ((a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca))])
    out.append(t)
    return np.concatenate(out)

def render(items, fname, view=(26, -58), zoom=1.0, tags=(), texts=(), size=(11, 7.5), alpha=1.0, lines=()):
    fig = plt.figure(figsize=size); ax = fig.add_subplot(111, projection='3d'); ax.computed_zorder = False
    v = scene(ax, [(n, subdivide(t), c, 0, 0) for n, t, c in items], alpha=alpha)
    for (p0, p1) in lines:
        ax.plot(*zip(p0, p1), ls='--', color='#888', lw=1.2, zorder=60)
    for (x, y, z, t, c) in tags: tag(ax, x, y, z, t, c, fs=10)
    for (x, y, z, t) in texts: ax.text(x, y, z, t, fontsize=10, weight='bold', zorder=101, ha='center',
                                       bbox=dict(boxstyle='round,pad=0.25', fc='white', ec='#999', lw=0.6))
    frame3d(ax, v, zoom=zoom); ax.view_init(*view)
    plt.savefig(OUTA + fname, dpi=130, bbox_inches='tight'); plt.close(fig); trim(OUTA + fname)

HEADTXT = (112, 0, DECK_TOP + 8, 'HEAD')
def corner_tags(z, labels):
    return [(LEGS[l][0] * 75, LEGS[l][1] * 40, z, labels[l], '#333') for l in LEGS]

def figs():
    S = 'FL FR RL RR'.split()
    render(build(1), 's1_shoulders.png', tags=corner_tags(DECK_TOP + 25, {l: l + '-S' for l in LEGS}), texts=[HEADTXT])
    render(build(2), 's2_tail_servo.png', tags=[(-99, 0, DECK_TOP + 25, 'TAIL', '#2f5fb3')], texts=[HEADTXT])
    # arm close-up from below with the horn pulled out
    arm_items = [('armc', ARM_T, OLD), ('hornc', horn_mg_local() + np.array([0, 0, -16]), HORN)]
    render(arm_items, 's4a_arm_horn.png', view=(-38, -125), zoom=1.15, size=(8, 6),
           texts=[(0, 10, HUB_BOT - 26, 'MG995 round disc horn'), (0, 60, HUB_BOT - 8, 'arm (upside down)')],
           lines=[((0, 0, HUB_BOT - 16), (0, 0, HUB_BOT - 1)), ((0, 21, HUB_BOT - 16), (0, 21, HUB_BOT - 1))])
    render(build(4), 's4b_arms.png', texts=[HEADTXT])
    render(build(5), 's5_elbow_servos.png', texts=[HEADTXT, (30, 80, ZE + 45, 'LEFT legs: SG90 shaft faces HEAD'), (-30, -80, ZE + 45, 'RIGHT legs: SG90 shaft faces TAIL')])
    # forearm close-up with horn pulled out
    fa_items = [('fac', FA_LOCAL, OLD), ('hsgc', horn_sg_forearm_local() + np.array([-14, 0, 0]), HORN)]
    render(fa_items, 's6a_forearm_horn.png', view=(12, -150), zoom=1.1, size=(7, 6),
           texts=[(-6, L1, ZE + 14, 'SG90 single-arm horn'), (16, L1, 2, 'forearm')],
           lines=[((-4, L1, ZE), (FA[0], L1, ZE))])
    render(build(6), 's6b_forearms.png', texts=[HEADTXT])
    # ankle close-up: forearm bottom + foot + pin pulled out
    pin = tcyl('x', (L1, PIN_Z), 0.875, -14, 8, 16)
    ank = [('fac2', FA_LOCAL, OLD), ('ftc', FT_LOCAL[False], '#c9c3b3'), ('pin', pin + np.array([-22, 0, 0]), NEW)]
    render(ank, 's7a_ankle.png', view=(18, -60), zoom=1.6, size=(8, 6),
           texts=[(-14, L1, PIN_Z + 10, '15 mm filament pin'), (25, L1 + 14, 2, 'toes -> HEAD')])
    render(build(7), 's7b_feet.png', texts=[HEADTXT], view=(30, -70))
    render(build(8), 's8_tail.png', texts=[HEADTXT])
    render(build(9), 's9_bracket.png', texts=[HEADTXT], view=(22, -35))
    render(build(10), 's10_posts_tray.png', texts=[HEADTXT])
    render(build(11), 's11_shell.png', texts=[HEADTXT])
    # leg map: which servo goes where (top view of stage 7)
    render(build(7), 's0_legmap.png', view=(90, -90), zoom=1.45, size=(10, 8),
           tags=[(LEGS[l][0] * 64.85, LEGS[l][1] * 24, 120, l + '-S', '#2b2b2b') for l in LEGS] +
                [(LEGS[l][0] * 75 + (8 if LEGS[l][1] > 0 else -8), LEGS[l][1] * (SH_Y + L1), 120, l + '-E', '#2f5fb3') for l in LEGS] +
                [(-99, 0, 120, 'TAIL', '#2f5fb3')],
           texts=[(120, 0, 120, 'HEAD ->')])

if __name__ == '__main__':
    figs(); print('done')
