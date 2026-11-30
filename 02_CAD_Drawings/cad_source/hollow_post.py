import os
"""Shell post, hollow version: identical outside (8 mm body, 4.8 mm pegs, 37.4 mm tall), 1.2 mm walls inside.
Clean revolved mesh (no marching cubes), watertight."""
import sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sdf import write_stl, read_stl, check_mesh
from parts import POST_LEN
PEG_B, BODY_TOP = 2.8, 2.8 + POST_LEN          # 2.8 / 31.9
TOP = BODY_TOP + 5.5                           # 37.4
RO, RP, W = 4.0, 2.4, 1.2                      # body radius, peg radius, wall
RI_P, RI_B = RP - W, RO - W                    # 1.2 (bore in pegs), 2.8 (bore in body)
# closed profile (r, z), counter-clockwise in the r-z plane -> outward normals
prof = [(RI_P, 0), (RP, 0), (RP, PEG_B), (RO, PEG_B), (RO, BODY_TOP), (RP, BODY_TOP), (RP, TOP), (RI_P, TOP),
        (RI_P, BODY_TOP), (RI_B, BODY_TOP - (RI_B - RI_P)),           # 45 deg roof inside (prints without support)
        (RI_B, PEG_B + (RI_B - RI_P)), (RI_P, PEG_B)]                  # 45 deg funnel at the bottom
def revolve(prof, n=96):
    th = np.linspace(0, 2 * np.pi, n + 1)[:-1]; tris = []
    P = lambda r, z, t: (r * np.cos(t), r * np.sin(t), z)
    for i in range(len(prof)):
        (r0, z0), (r1, z1) = prof[i], prof[(i + 1) % len(prof)]
        for k in range(n):
            a, b = th[k], th[(k + 1) % n]
            p00, p01, p10, p11 = P(r0, z0, a), P(r0, z0, b), P(r1, z1, a), P(r1, z1, b)
            tris += [(p00, p10, p11), (p00, p11, p01)]
    t = np.array(tris, float)
    vol = np.einsum('ij,ij->i', t[:, 0], np.cross(t[:, 1], t[:, 2])).sum() / 6
    if vol < 0: t = t[:, [0, 2, 1]]
    return t
def save(t, path):
    v, inv = np.unique(np.round(t.reshape(-1, 3), 6), axis=0, return_inverse=True)
    write_stl(path, v, inv.reshape(-1, 3)); return check_mesh(read_stl(path))
one = revolve(prof)
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'STL') + '/'
print('single', save(one, out + '09b_Shell_Post_HOLLOW_x1.stl'))
four = np.concatenate([one + np.array([x, y, 0]) for x in (0, 14) for y in (0, 14)])
print('four', save(four, out + '09b_Shell_Post_HOLLOW_4_together.stl'))
