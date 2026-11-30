"""Tiny signed-distance-field CAD kernel used to build the GeckoBot v2 parts.

Every solid is a function f(x, y, z) -> signed distance in mm (negative inside),
evaluated on broadcast numpy arrays, plus an axis-aligned bounding box.
Parts are meshed with marching cubes and simplified with a quadric decimator.
Sampling and simplification approximate the geometry. Mesh closure and critical
dimensions must be checked on each exported file; no global accuracy is certified.
"""
import numpy as np, struct, subprocess, os, math
from skimage.measure import marching_cubes

INF = 1e9

class S:
    def __init__(self, f, lo, hi):
        self.f = f; self.lo = np.array(lo, float); self.hi = np.array(hi, float)
    def __or__(self, o):  return union(self, o)
    def __and__(self, o): return intersect(self, o)
    def __sub__(self, o): return subtract(self, o)
    def __call__(self, x, y, z): return self.f(x, y, z)

def union(*ss):
    ss = [s for s in ss if s is not None]
    def f(x, y, z):
        d = ss[0].f(x, y, z)
        for s in ss[1:]: d = np.minimum(d, s.f(x, y, z))
        return d
    return S(f, np.min([s.lo for s in ss], 0), np.max([s.hi for s in ss], 0))

def intersect(a, b):
    return S(lambda x, y, z: np.maximum(a.f(x, y, z), b.f(x, y, z)), np.maximum(a.lo, b.lo), np.minimum(a.hi, b.hi))

def subtract(a, *bs):
    def f(x, y, z):
        d = a.f(x, y, z)
        for b in bs: d = np.maximum(d, -b.f(x, y, z))
        return d
    return S(f, a.lo, a.hi)

def smooth_union(a, b, k):
    def f(x, y, z):
        da, db = a.f(x, y, z), b.f(x, y, z)
        h = np.clip(0.5 + 0.5 * (db - da) / k, 0, 1)
        return db * (1 - h) + da * h - k * h * (1 - h)
    return S(f, np.minimum(a.lo, b.lo) - k, np.maximum(a.hi, b.hi) + k)

def shell(a, t):
    """hollow: keep a band of thickness t inside the surface of a"""
    return S(lambda x, y, z: np.maximum(a.f(x, y, z), -(a.f(x, y, z) + t)), a.lo, a.hi)

def offset(a, r):
    return S(lambda x, y, z: a.f(x, y, z) - r, a.lo - r, a.hi + r)

# ---------- primitives ----------
def box(lo, hi, r=0.0):
    lo = np.array(lo, float); hi = np.array(hi, float); c = (lo + hi) / 2; h = (hi - lo) / 2 - r
    def f(x, y, z):
        qx = np.abs(x - c[0]) - h[0]; qy = np.abs(y - c[1]) - h[1]; qz = np.abs(z - c[2]) - h[2]
        out = np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2 + np.maximum(qz, 0) ** 2)
        inn = np.minimum(np.maximum(np.maximum(qx, qy), qz), 0)
        return out + inn - r
    return S(f, lo, hi)

def _axes(axis):
    return {'x': (1, 2, 0), 'y': (0, 2, 1), 'z': (0, 1, 2)}[axis]

def cyl(axis, c, r, w0, w1):
    """cylinder of radius r around axis line through 2D point c (in the other two axes), from w0 to w1"""
    ia, ib, iw = _axes(axis)
    def f(x, y, z):
        p = (x, y, z)
        d2 = np.sqrt((p[ia] - c[0]) ** 2 + (p[ib] - c[1]) ** 2) - r
        dw = np.maximum(w0 - p[iw], p[iw] - w1)
        return np.sqrt(np.maximum(d2, 0) ** 2 + np.maximum(dw, 0) ** 2) + np.minimum(np.maximum(d2, dw), 0)
    lo = [0, 0, 0]; hi = [0, 0, 0]
    lo[ia], hi[ia] = c[0] - r, c[0] + r; lo[ib], hi[ib] = c[1] - r, c[1] + r; lo[iw], hi[iw] = w0, w1
    return S(f, lo, hi)

def poly2d_sdf(pa, pb, V):
    V = np.asarray(V, float); n = len(V)
    d = (pa - V[0, 0]) ** 2 + (pb - V[0, 1]) ** 2
    s = np.ones(np.broadcast(pa, pb).shape)
    j = n - 1
    for i in range(n):
        ex, ey = V[j, 0] - V[i, 0], V[j, 1] - V[i, 1]
        wx, wy = pa - V[i, 0], pb - V[i, 1]
        t = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey), 0, 1)
        bx, by = wx - ex * t, wy - ey * t
        d = np.minimum(d, bx * bx + by * by)
        c1 = pb >= V[i, 1]; c2 = pb < V[j, 1]; c3 = ex * wy > ey * wx
        flip = (c1 & c2 & c3) | (~c1 & ~c2 & ~c3)
        s = np.where(flip, -s, s)
        j = i
    return s * np.sqrt(d)

def extrude(axis, V, w0, w1, r=0.0):
    """prism: 2D polygon V given in the plane of the two other axes (x-y for 'z', x-z for 'y', y-z for 'x')"""
    ia, ib, iw = _axes(axis); V = np.asarray(V, float)
    def f(x, y, z):
        p = (x, y, z)
        d2 = poly2d_sdf(p[ia], p[ib], V) + r
        dw = np.maximum(w0 - p[iw], p[iw] - w1)
        return np.sqrt(np.maximum(d2, 0) ** 2 + np.maximum(dw, 0) ** 2) + np.minimum(np.maximum(d2, dw), 0)
    lo = [0, 0, 0]; hi = [0, 0, 0]
    lo[ia], hi[ia] = V[:, 0].min() - r, V[:, 0].max() + r; lo[ib], hi[ib] = V[:, 1].min() - r, V[:, 1].max() + r
    lo[iw], hi[iw] = w0, w1
    return S(f, lo, hi)

def extrude_fn(axis, f2, lo2, hi2, w0, w1):
    """prism from an arbitrary 2D sdf function f2(a, b)"""
    ia, ib, iw = _axes(axis)
    def f(x, y, z):
        p = (x, y, z)
        d2 = f2(p[ia], p[ib]); dw = np.maximum(w0 - p[iw], p[iw] - w1)
        return np.sqrt(np.maximum(d2, 0) ** 2 + np.maximum(dw, 0) ** 2) + np.minimum(np.maximum(d2, dw), 0)
    lo = [0, 0, 0]; hi = [0, 0, 0]
    lo[ia], hi[ia] = lo2[0], hi2[0]; lo[ib], hi[ib] = lo2[1], hi2[1]; lo[iw], hi[iw] = w0, w1
    return S(f, lo, hi)

def ellipsoid(c, r):
    c = np.array(c, float); r = np.array(r, float)
    def f(x, y, z):
        px, py, pz = (x - c[0]) / r[0], (y - c[1]) / r[1], (z - c[2]) / r[2]
        k0 = np.sqrt(px * px + py * py + pz * pz)
        k1 = np.sqrt((px / r[0]) ** 2 + (py / r[1]) ** 2 + (pz / r[2]) ** 2)
        return k0 * (k0 - 1.0) / np.maximum(k1, 1e-9)
    return S(f, c - r, c + r)

def sphere(c, r):
    c = np.array(c, float)
    return S(lambda x, y, z: np.sqrt((x - c[0]) ** 2 + (y - c[1]) ** 2 + (z - c[2]) ** 2) - r, c - r, c + r)

def round_cone(a, b, r1, r2):
    """capsule with different end radii between points a and b"""
    a = np.array(a, float); b = np.array(b, float)
    ba = b - a; l2 = ba @ ba; rr = r1 - r2; a2 = l2 - rr * rr; il2 = 1.0 / l2
    def f(x, y, z):
        pax, pay, paz = x - a[0], y - a[1], z - a[2]
        yv = pax * ba[0] + pay * ba[1] + paz * ba[2]
        zv = yv - l2
        cx = pax * l2 - ba[0] * yv; cy = pay * l2 - ba[1] * yv; cz = paz * l2 - ba[2] * yv
        x2 = cx * cx + cy * cy + cz * cz
        y2 = yv * yv * l2; z2 = zv * zv * l2
        k = np.sign(rr) * rr * rr * x2
        res = np.where(np.sign(zv) * a2 * z2 > k, np.sqrt(x2 + z2) * il2 - r2,
              np.where(np.sign(yv) * a2 * y2 < k, np.sqrt(x2 + y2) * il2 - r1,
                       (np.sqrt(x2 * a2 * il2) + yv * rr) * il2 - r1))
        return res
    lo = np.minimum(a - r1, b - r2); hi = np.maximum(a + r1, b + r2)
    return S(f, lo, hi)

def transform(a, fn_inv, lo, hi):
    """generic remap: fn_inv maps new coords -> old coords"""
    def f(x, y, z):
        X, Y, Z = fn_inv(x, y, z); return a.f(X, Y, Z)
    return S(f, lo, hi)

def flip_upside_down(a, ztop):
    """rotate 180 deg about the x axis so the plane z=ztop lands on z=0 (print orientation)"""
    lo, hi = a.lo, a.hi
    return transform(a, lambda x, y, z: (x, -y, ztop - z), [lo[0], -hi[1], ztop - hi[2]], [hi[0], -lo[1], ztop - lo[2]])

def translate(a, d):
    d = np.array(d, float)
    return transform(a, lambda x, y, z: (x - d[0], y - d[1], z - d[2]), a.lo + d, a.hi + d)

def rotz(a, deg):
    t = math.radians(deg); c, s = math.cos(t), math.sin(t)
    corners = np.array([[a.lo[0], a.lo[1]], [a.lo[0], a.hi[1]], [a.hi[0], a.lo[1]], [a.hi[0], a.hi[1]]])
    rc = np.c_[corners[:, 0] * c - corners[:, 1] * s, corners[:, 0] * s + corners[:, 1] * c]
    return transform(a, lambda x, y, z: (x * c + y * s, -x * s + y * c, z),
                     [rc[:, 0].min(), rc[:, 1].min(), a.lo[2]], [rc[:, 0].max(), rc[:, 1].max(), a.hi[2]])

def rotx(a, deg):
    t = math.radians(deg); c, s = math.cos(t), math.sin(t)
    corners = np.array([[a.lo[1], a.lo[2]], [a.lo[1], a.hi[2]], [a.hi[1], a.lo[2]], [a.hi[1], a.hi[2]]])
    rc = np.c_[corners[:, 0] * c - corners[:, 1] * s, corners[:, 0] * s + corners[:, 1] * c]
    return transform(a, lambda x, y, z: (x, y * c + z * s, -y * s + z * c),
                     [a.lo[0], rc[:, 0].min(), rc[:, 1].min()], [a.hi[0], rc[:, 0].max(), rc[:, 1].max()])

def roty(a, deg):
    t = math.radians(deg); c, s = math.cos(t), math.sin(t)
    corners = np.array([[a.lo[2], a.lo[0]], [a.lo[2], a.hi[0]], [a.hi[2], a.lo[0]], [a.hi[2], a.hi[0]]])
    rc = np.c_[corners[:, 0] * c - corners[:, 1] * s, corners[:, 0] * s + corners[:, 1] * c]
    return transform(a, lambda x, y, z: (z * s + x * c, y, z * c - x * s),
                     [rc[:, 1].min(), a.lo[1], rc[:, 0].min()], [rc[:, 1].max(), a.hi[1], rc[:, 0].max()])

def mirror_y(a):
    return transform(a, lambda x, y, z: (x, -y, z), [a.lo[0], -a.hi[1], a.lo[2]], [a.hi[0], -a.lo[1], a.hi[2]])

def mirror_x(a):
    return transform(a, lambda x, y, z: (-x, y, z), [-a.hi[0], a.lo[1], a.lo[2]], [-a.lo[0], a.hi[1], a.hi[2]])

# ---------- meshing ----------
def sample(a, h, pad=1.0, lo=None, hi=None):
    lo = (a.lo if lo is None else np.array(lo)) - pad - 0.371 * h; hi = (a.hi if hi is None else np.array(hi)) + pad
    xs = np.arange(lo[0], hi[0] + h, h, dtype=np.float32)
    ys = np.arange(lo[1], hi[1] + h, h, dtype=np.float32)
    zs = np.arange(lo[2], hi[2] + h, h, dtype=np.float32)
    vol = np.empty((len(xs), len(ys), len(zs)), np.float32)
    Y = ys[None, :, None]; Z = zs[None, None, :]
    step = max(1, int(4e6 // (len(ys) * len(zs))))
    for i in range(0, len(xs), step):
        X = xs[i:i + step, None, None]
        vol[i:i + step] = np.broadcast_to(a.f(X, Y, Z), (len(xs[i:i + step]), len(ys), len(zs)))
    vol[0, :, :] = vol[-1, :, :] = 1; vol[:, 0, :] = vol[:, -1, :] = 1; vol[:, :, 0] = vol[:, :, -1] = 1
    return vol, (xs[0], ys[0], zs[0])

def write_stl(path, verts, faces):
    tri = verts[faces]
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    ln = np.linalg.norm(n, axis=1, keepdims=True); n = n / np.maximum(ln, 1e-12)
    data = np.zeros(len(faces), dtype=[('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')])
    data['n'] = n; data['v'] = tri
    with open(path, 'wb') as fh:
        fh.write(b'GeckoBot v2'.ljust(80, b' ')); fh.write(struct.pack('<I', len(faces))); fh.write(data.tobytes())

def read_stl(path):
    raw = open(path, 'rb').read(); n = struct.unpack_from('<I', raw, 80)[0]
    d = np.frombuffer(raw, dtype=[('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')], count=n, offset=84)
    return d['v'].astype(np.float64)

def check_mesh(tri):
    v = tri.reshape(-1, 3)
    uniq, inv = np.unique(np.round(v, 5), axis=0, return_inverse=True)
    F = inv.reshape(-1, 3)
    e = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), axis=1)
    _, cnt = np.unique(e, axis=0, return_counts=True)
    vol = np.einsum('ij,ij->i', tri[:, 0], np.cross(tri[:, 1], tri[:, 2])).sum() / 6
    return dict(triangles=len(tri), watertight=bool((cnt == 2).all()), bad_edges=int((cnt != 2).sum()),
                volume_cm3=round(vol / 1000, 2), size_mm=[round(float(s), 2) for s in v.max(0) - v.min(0)],
                min_mm=[round(float(s), 2) for s in v.min(0)])

SIMPLIFY = os.path.join(os.path.dirname(__file__), '..', 'tools', 'simplify')

def export(a, path, h=0.25, target=120000, err=0.02, lo=None, hi=None):
    vol, org = sample(a, h, lo=lo, hi=hi)
    verts, faces, _, _ = marching_cubes(vol, 0.0, spacing=(h, h, h))
    verts = verts + np.array(org)
    tri = verts[faces]
    vol6 = np.einsum('ij,ij->i', tri[:, 0], np.cross(tri[:, 1], tri[:, 2])).sum()
    if vol6 < 0: faces = faces[:, ::-1]
    raw = path + '.raw.stl'
    write_stl(raw, verts, faces)
    if os.path.isfile(SIMPLIFY) and os.access(SIMPLIFY, os.X_OK):
        subprocess.run([SIMPLIFY, raw, path, str(target), str(err)], check=True, capture_output=True, text=True)
    else:
        # Portable alternative to the absent original native simplifier.
        # This decimator targets face count, not a certified maximum error.
        if len(faces) > target:
            from fast_simplification import simplify
            verts, faces = simplify(verts, faces, target_count=int(target))
        write_stl(path, verts, faces)
    os.remove(raw)
    info = check_mesh(read_stl(path)); info['file'] = os.path.basename(path); info['raw_tris'] = len(faces)
    return info
