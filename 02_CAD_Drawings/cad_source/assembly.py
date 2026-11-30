"""Assembly placement + interference (collision) checks for GeckoBot v2."""
import itertools, math, numpy as np, json, sys
from sdf import *
from parts import *

LEGS = {'FL': (1, 1), 'FR': (1, -1), 'RL': (-1, 1), 'RR': (-1, -1)}

def mg_dummy(front, left, with_spline=True):
    sx = 1 if front else -1; sy = 1 if left else -1
    cx, cy = sx * MG_CX, sy * SH_Y
    case = box([cx - MG['L'] / 2, cy - MG['W'] / 2, SERVO_BOT], [cx + MG['L'] / 2, cy + MG['W'] / 2, SERVO_BOT + MG['H']])
    ears = box([cx - MG['EAR_SPAN'] / 2, cy - MG['W'] / 2, DECK_TOP], [cx + MG['EAR_SPAN'] / 2, cy + MG['W'] / 2, DECK_TOP + MG['EAR_T']])
    parts = [case, ears]
    if with_spline: parts.append(cyl('z', (sx * SH_X, sy * SH_Y), 3.0, SERVO_BOT, SERVO_BOT + MG['SPL'] - 2.0))
    return union(*parts)

def sg_elbow_local():
    case = box([XT - SG['H'], L1 - SG['W'] / 2, ZE - (SG['L'] - SG['SX'])], [XT, L1 + SG['W'] / 2, ZE + SG['SX']])
    zc = ZE + SG['SX'] - SG['L'] / 2
    ears = box([XT - SG['EAR_TOP'] - SG['EAR_T'], L1 - SG['W'] / 2, zc - SG['EAR_SPAN'] / 2], [XT - SG['EAR_TOP'], L1 + SG['W'] / 2, zc + SG['EAR_SPAN'] / 2])
    spl = cyl('x', (L1, ZE), 2.4, XT, XT + 3.6)
    return union(case, ears, spl)

def sg_tail():
    bot = DECK_TOP - (SG['H'] - SG['EAR_TOP'] - SG['EAR_T'])
    tcx = TAIL_X + (SG['L'] / 2 - SG['SX'])
    case = box([tcx - SG['L'] / 2, -SG['W'] / 2, bot], [tcx + SG['L'] / 2, SG['W'] / 2, bot + SG['H']])
    ears = box([tcx - SG['EAR_SPAN'] / 2, -SG['W'] / 2, DECK_TOP], [tcx + SG['EAR_SPAN'] / 2, SG['W'] / 2, DECK_TOP + SG['EAR_T']])
    return union(case, ears)

def place_leg_part(local, leg, psi):
    sx, sy = LEGS[leg]
    th = (0 if sy > 0 else 180) + psi
    return translate(rotz(local, th), (sx * SH_X, sy * SH_Y, 0))

def forearm_in_leg(alpha):
    fa = make_forearm_local()
    return translate(rotx(translate(fa, (0, -L1, -ZE)), alpha), (0, L1, ZE))

def foot_in_leg(alpha, roll=None, flip=False):
    """foot hangs/stands flat (roll relative to forearm = -alpha) unless the roll stop is reached.
    flip=True: foot turned 180 deg on its pin (RIGHT legs, so the toes point to the head like the left legs)"""
    if roll is None: roll = -max(-ROLL_STOP, min(ROLL_STOP, alpha))
    ft = make_foot()
    f = translate(ft, (0, 0, -FOOT_PIN_Z))             # pin axis (x) at origin
    if flip: f = rotz(f, 180)
    f = rotx(f, roll)
    f = translate(f, (FA_XC, L1, PIN_Z))
    return translate(rotx(translate(f, (0, -L1, -ZE)), alpha), (0, L1, ZE))

def tail_at(theta):
    t = make_tail()
    return translate(rotz(translate(t, (-TAIL_X, 0, 0)), theta), (TAIL_X, 0, 0))

def overlap(a, b, h=0.4, tol=0.15):
    lo = np.maximum(a.lo, b.lo); hi = np.minimum(a.hi, b.hi)
    if np.any(hi - lo < 0): return 0.0
    xs = np.arange(lo[0], hi[0] + h, h); ys = np.arange(lo[1], hi[1] + h, h); zs = np.arange(lo[2], hi[2] + h, h)
    worst = 0.0
    step = max(1, int(2e6 // (len(ys) * len(zs) + 1)))
    for i in range(0, len(xs), step):
        X = xs[i:i + step, None, None]; Y = ys[None, :, None]; Z = zs[None, None, :]
        d = np.maximum(a.f(X, Y, Z), b.f(X, Y, Z))
        worst = min(worst, float(d.min()))
    return -worst if worst < -tol else 0.0

if __name__ == '__main__':
    frame = make_frame(); arm = make_arm_local(); hc = make_hc_bracket()
    shells = {r: shell_solid(r) for r in ('rear', 'front', 'head')}
    posts = union(*[translate(make_post(), (px, py, DECK_TOP)) for px, py in POSTS])
    mgs = {leg: mg_dummy(LEGS[leg][0] > 0, LEGS[leg][1] > 0) for leg in LEGS}
    mg_nospline = {leg: mg_dummy(LEGS[leg][0] > 0, LEGS[leg][1] > 0, False) for leg in LEGS}
    res = []
    def rec(name, v):
        res.append((name, round(v, 2)))
        if v > 0: print('COLLISION', name, round(v, 2)); sys.stdout.flush()
    # static parts
    for k, s in shells.items():
        rec(f'shell_{k} vs frame', overlap(s, frame, 0.5))
        rec(f'shell_{k} vs hc', overlap(s, hc, 0.5))
        for leg in LEGS: rec(f'shell_{k} vs mg_{leg}', overlap(s, mgs[leg], 0.5))
    tray = make_battery_tray(); holder = box([BATT['X0'], -21.5, SHELL_RIM], [BATT['X0'] + 93, 21.5, SHELL_RIM + 15])
    bb = box([-36, -24, DECK_TOP], [36, 24, DECK_TOP + 24.5])          # breadboards + ESP32 + jumper plugs
    for k, s in shells.items():
        rec(f'shell_{k} vs tray', overlap(s, tray, 0.5)); rec(f'shell_{k} vs battery', overlap(s, holder, 0.5))
    rec('tray vs breadboards', overlap(tray, bb)); rec('tray vs posts', overlap(tray, posts))
    rec('hc vs frame', overlap(hc, frame)); rec('posts vs frame', overlap(posts, frame))
    for leg in LEGS:
        rec(f'mg_{leg} vs frame', overlap(mg_nospline[leg], frame, 0.3))
    rec('tailservo vs frame', overlap(sg_tail(), frame, 0.3))
    # moving legs
    for leg in LEGS:
        for psi in (-40, -20, 0, 20, 40):
            A = place_leg_part(arm, leg, psi)
            rec(f'{leg} arm psi{psi} vs frame', overlap(A, frame))
            for other in LEGS:
                rec(f'{leg} arm psi{psi} vs mg_{other}', overlap(A, mg_nospline[other] if other == leg else mgs[other]))
            rec(f'{leg} arm psi{psi} vs hc', overlap(A, hc)); rec(f'{leg} arm psi{psi} vs tray', overlap(A, tray)); rec(f'{leg} arm psi{psi} vs battery', overlap(A, holder)); rec(f'{leg} arm psi{psi} vs posts', overlap(A, posts))
            for k, s in shells.items(): rec(f'{leg} arm psi{psi} vs shell_{k}', overlap(A, s, 0.5))
            E = place_leg_part(sg_elbow_local(), leg, psi)
            rec(f'{leg} elbowservo psi{psi} vs frame', overlap(E, frame))
            for k, s in shells.items(): rec(f'{leg} elbowservo psi{psi} vs shell_{k}', overlap(E, s, 0.5))
    # neighbouring front legs swinging toward each other
    for p1 in (-40, 0, 40):
        for p2 in (-40, 0, 40):
            rec(f'FL{p1} vs FR{p2}', overlap(place_leg_part(arm, 'FL', p1), place_leg_part(arm, 'FR', p2)))
            rec(f'RL{p1} vs RR{p2}', overlap(place_leg_part(arm, 'RL', p1), place_leg_part(arm, 'RR', p2)))
    # elbow/forearm/foot
    sgl = sg_elbow_local()
    for al in (-10, 0, 12, 45, 60):
        F = forearm_in_leg(al)
        rec(f'forearm a{al} vs arm', overlap(F, arm, 0.3)); rec(f'forearm a{al} vs elbowservo', overlap(F, sgl, 0.3))
        for rl in (None, -ROLL_STOP, ROLL_STOP):
          for fl in (False, True):
            Ft = foot_in_leg(al, rl, fl); tg = ' flipped' if fl else ''
            rec(f'foot{tg} roll{rl} a{al} vs forearm', overlap(Ft, F, 0.3))
            rec(f'foot{tg} roll{rl} a{al} vs arm', overlap(Ft, arm, 0.4))
            rec(f'foot{tg} roll{rl} a{al} vs elbowservo', overlap(Ft, sgl, 0.4))
    # tail
    for th in (-35, 0, 35):
        T = tail_at(th)
        rec(f'tail {th} vs frame', overlap(T, frame)); rec(f'tail {th} vs tailservo', overlap(T, sg_tail()))
        for k, s in shells.items(): rec(f'tail {th} vs shell_{k}', overlap(T, s, 0.5))
        rec(f'tail {th} vs tray', overlap(T, tray))
        for leg in ('RL', 'RR'):
            for psi in (-40, 40): rec(f'tail {th} vs {leg} arm {psi}', overlap(T, place_leg_part(arm, leg, psi)))
    bad = [r for r in res if r[1] > 0]
    json.dump(dict(checks=len(res), collisions=bad), open('interference_report.json', 'w'), indent=1)
    print('checks', len(res), 'collisions', len(bad))
