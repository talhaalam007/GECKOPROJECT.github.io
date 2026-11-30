"""Regenerate one copy of each historical builder. Mesh closure is checked, not assumed.
The distributed STL/ and print plates remain the manufacturing masters.
This script does not reconstruct their four-copy plate arrangement.
The solid post builder here predates the hollow-post variant in hollow_post.py.
"""
import json, os, sys, time
from sdf import *
from parts import *

OUT = os.path.join(os.path.dirname(__file__), '..', 'out', 'STL')
os.makedirs(OUT, exist_ok=True)
JOBS = [
    # name, builder, resolution mm, target triangles, quantity
    ('01_Frame_x1', print_frame, 0.22, 160000, 1),
    ('02_Upper_Arm_x4', print_arm, 0.18, 90000, 4),
    ('03_Forearm_x4', print_forearm, 0.12, 40000, 4),
    ('04_Foot_Plate_x4', lambda: make_foot(), 0.1, 60000, 4),
    ('05_Mould_1Cavity_Lamellae_x1', lambda: make_mold(True, [(0, 0)]), 0.08, 120000, 1),
    ('05b_Mould_1Cavity_Flat_OPTIONAL_x1', lambda: make_mold(False, [(0, 0)]), 0.08, 40000, 1),
    ('07_Tail_x1', print_tail, 0.15, 50000, 1),
    ('08_HC-SR04_Bracket_x1', print_hc_bracket, 0.15, 30000, 1),
    ('09_Shell_Post_x4', print_post, 0.1, 6000, 4),
    ('10_Shell_Rear_x1', lambda: print_shell('rear'), 0.3, 120000, 1),
    ('11_Shell_Front_x1', lambda: print_shell('front'), 0.3, 120000, 1),
    ('12_Shell_Head_x1', lambda: print_shell('head'), 0.25, 80000, 1),
    ('13_Battery_Tray_x1', print_battery_tray, 0.2, 60000, 1),
]
only = sys.argv[1:]
report = {}
if os.path.exists(os.path.join(OUT, 'mesh_report.json')):
    report = json.load(open(os.path.join(OUT, 'mesh_report.json')))
for name, fn, h, tgt, qty in JOBS:
    if only and not any(o in name for o in only): continue
    t = time.time()
    shape = fn()
    export_name = name.replace('_x4', '_single')
    info = export(shape, os.path.join(OUT, export_name + '.stl'), h=h, target=tgt, err=0.02)
    info['quantity'] = qty; info['seconds'] = round(time.time() - t, 1)
    sz = info['size_mm']; info['fits_ender3v2'] = bool(max(sz[0], sz[1]) <= 215 and sz[2] <= 240)
    report[name] = info
    print(name, info, flush=True)
    json.dump(report, open(os.path.join(OUT, 'mesh_report.json'), 'w'), indent=1, default=str)
