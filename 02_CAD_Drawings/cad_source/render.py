import os, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from sdf import *
from parts import *
from assembly import *

TMP = '/tmp/asm'; os.makedirs(TMP, exist_ok=True)
def mesh(name, shape, h=0.6, tgt=5000):
    p = f'{TMP}/{name}.stl'
    if not os.path.exists(p): export(shape, p, h=h, target=tgt, err=0.05)
    return read_stl(p)

def pose(psis, alphas, tail=0):
    items = [('frame', make_frame(), '#9fb4c2', 0.6, 9000), ('hc', make_hc_bracket(), '#9fb4c2', 0.4, 2000)]
    for i, leg in enumerate(['FL', 'FR', 'RL', 'RR']):
        sx, sy = LEGS[leg]
        items.append((f'mg_{leg}', mg_dummy(sx > 0, sy > 0), '#2b2b2b', 0.6, 1500))
        items.append((f'arm_{leg}_{psis[i]}', place_leg_part(make_arm_local(), leg, psis[i]), '#e8e2d0', 0.5, 5000))
        items.append((f'sg_{leg}_{psis[i]}', place_leg_part(sg_elbow_local(), leg, psis[i]), '#2f5fb3', 0.5, 1500))
        items.append((f'fa_{leg}_{psis[i]}_{alphas[i]}', place_leg_part(forearm_in_leg(alphas[i]), leg, psis[i]), '#e8e2d0', 0.4, 3000))
        items.append((f'ftv2_{leg}_{psis[i]}_{alphas[i]}', place_leg_part(foot_in_leg(alphas[i], None, sy < 0), leg, psis[i]), '#e8e2d0', 0.4, 4000))
        rl = -max(-ROLL_STOP, min(ROLL_STOP, alphas[i]))
        fp = translate(foot_prism(-PAD_T, 0), (0, 0, -FOOT_PIN_Z))
        if sy < 0: fp = rotz(fp, 180)
        padp = translate(rotx(fp, rl), (FA_XC, L1, PIN_Z))
        items.append((f'padv2_{leg}_{psis[i]}_{alphas[i]}', place_leg_part(translate(rotx(translate(padp, (0, -L1, -ZE)), alphas[i]), (0, L1, ZE)), leg, psis[i]), '#d35a3a', 0.4, 4000))
    items.append(('tailsg', sg_tail(), '#2f5fb3', 0.5, 800))
    items.append((f'tail_{tail}', tail_at(tail), '#e8e2d0', 0.5, 3000))
    items.append(('tray', make_battery_tray(), '#e8e2d0', 0.4, 4000))
    items.append(('battery', box([BATT['X0'], -21.5, SHELL_RIM], [BATT['X0'] + 93, 21.5, SHELL_RIM + 15], r=2), '#2b2b2b', 0.6, 1000))
    items.append(('posts', union(*[translate(make_post(), (px, py, DECK_TOP)) for px, py in POSTS]), '#e8e2d0', 0.5, 2000))
    return items

def render(items, path, elev=24, azim=-58, shell=False, title=''):
    fig = plt.figure(figsize=(12, 7)); ax = fig.add_subplot(111, projection='3d')
    light = np.array([0.4, -0.5, 0.8]); light /= np.linalg.norm(light)
    allv = []
    if shell:
        for r in ('rear', 'front', 'head'): items = items + [(f'shell_{r}', shell_solid(r), '#5d8f4e', 0.6, 9000)]
    for name, shape, col, h, tgt in items:
        tri = mesh(name, shape, h, tgt)
        n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        shade = 0.45 + 0.55 * np.clip(n @ light, 0, 1)
        base = np.array(matplotlib.colors.to_rgb(col))
        fc = np.clip(base[None, :] * shade[:, None], 0, 1)
        pc = Poly3DCollection(tri, facecolors=fc, edgecolors='none', linewidths=0)
        ax.add_collection3d(pc); allv.append(tri.reshape(-1, 3))
    v = np.vstack(allv); c = (v.max(0) + v.min(0)) / 2; r = (v.max(0) - v.min(0)).max() / 2
    zt = v[:, 2].max() + 5
    ax.set_xlim(c[0] - r, c[0] + r); ax.set_ylim(c[1] - r, c[1] + r); ax.set_zlim(0, zt)
    ax.set_box_aspect((2 * r, 2 * r, zt), zoom=1.25); ax.view_init(elev, azim); ax.axis('off')
    if title: ax.set_title(title, fontsize=14)
    plt.savefig(path, dpi=130, bbox_inches='tight'); plt.close(fig)

if __name__ == '__main__':
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'renders'); os.makedirs(out, exist_ok=True)
    stand = pose([0, 0, 0, 0], [12, 12, 12, 12])
    render(stand, f'{out}/A_assembly_no_shell.png', title='GeckoBot v2 - mechanism (shell off)')
    render(stand, f'{out}/B_assembly_with_shell.png', shell=True, title='GeckoBot v2 - with gecko shell')
    walk = pose([-25, 25, 25, -25], [12, 45, 45, 12], tail=15)
    render(walk, f'{out}/C_walking_pose.png', elev=18, azim=-35, title='mid-step: FL+RR pushing, FR+RL lifted (trot)')
    render(stand, f'{out}/D_front_view.png', elev=5, azim=0, title='front view')
    print('done')
