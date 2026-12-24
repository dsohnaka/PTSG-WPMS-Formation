#!/usr/bin/env python3
# OUTSIDE WPMS: host lab (2026-12-24) — reports/lab_board.md D7 (O2), before and after lab_render RH002.
# (1) the self-test's new case, a landing in a mute with MG rising after it, rendered by main's lab_render.py
# (given as a file: git show <commit>:.../lab_render.py > OLD.py) and by this branch's; (2) the 2026-12-22
# session's log at T1 + 915.5 s (the segment of D7), against render_exact. No WAV is read.
#   WS=<workspace> python3 d7_check.py OLD.py
import importlib.util, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.normpath(os.path.join(HERE, "../../../03_Sample_Implementations/hw/tools/host/lab"))
EV = os.path.normpath(os.path.join(HERE, "../2026-12-22_board")) + "/"
sys.path.insert(0, LAB); sys.dont_write_bytecode = True
import numpy as np                                            # noqa: E402
import lab_render as R, analyze_lab_recording as A, lab_expected as XP   # noqa: E402
spec = importlib.util.spec_from_file_location("lab_render_old", sys.argv[1])
OLD = importlib.util.module_from_spec(spec); spec.loader.exec_module(OLD)
FS = R.FS
lv = lambda x: A.db(np.sqrt(np.mean(np.asarray(x, float) ** 2)))   # noqa: E731

print("(1) a landing in a mute (MG -2^31), MG rising after it (lab_render selftest, case 4):")
d = json.load(open(os.path.join(LAB, "presets/lab_t3_single.json")))
b0 = d["blocks"][0]
sl = [R.s32(x) for x in b0["slots"]]
sl[R.S_LP] = sl[R.S_LPT] = -3 << 26
for name, M in (("before (main)", OLD), ("this branch", R)):
    tl = M.Timeline([M.Landing(1000, {b0["b"]: (M.FULL, sl, 3)}, 1 | b0["b"] << 4, 1)],
                    [M.Master(1100, "mg_target", 0), M.Master(1100, "mg_rate", 1 << 21)],
                    g_dip=12, mg0=-(1 << 31), mg_target0=-(1 << 31), g_ctrl0=d["master"]["g_ctrl"])
    L, _, _, _ = M.render_exact(tl, 1000, 5000)
    fL, _ = M.render_float(tl, 1000, 1.0, 4000)
    print(f"    {name:14s} render_exact peak {int(np.abs(L).max())} LSB, render_float peak "
          f"{np.abs(fL).max() * 2 ** 23:.1f} LSB, max |float - exact| {np.abs(fL * 2 ** 23 - L).max():.3f} LSB")

print("(2) the 2026-12-22 session's log: the level (dBFS, left) of 0.25 s at T1 + 915.5 s:")
doc = R.Timeline.load(EV + "wpms_gui_20261222_221042_with_origin.json")
tl = R.Timeline.from_log(doc)
T, _, _ = A.find_takes(tl, XP.compute()[0])
n1 = T["T1"]
k0, k1 = int(n1 + 915.5 * FS), int(n1 + 915.75 * FS)
eL, _, _, _ = R.render_exact(tl, k0, k1)
print(f"    render_exact                      {lv(eL / 2 ** 23):8.2f}")
tl_old = OLD.Timeline.from_log(doc)
for start in (880.0, 914.0, 914.2):
    n0 = n1 + int(start * FS)
    P, _ = OLD.render_float(tl_old, n0, 1.0, k1 - n0)
    Q, _ = R.render_float(tl, n0, 1.0, k1 - n0)
    print(f"    from T1 + {start:5.1f} s: before {lv(P[k0 - n0:]):8.2f}   this branch {lv(Q[k0 - n0:]):8.2f}"
          f"   (this branch - exact: max {np.max(np.abs(Q[k0 - n0:] - eL / 2 ** 23)) * 2 ** 23:.2f} LSB)")
