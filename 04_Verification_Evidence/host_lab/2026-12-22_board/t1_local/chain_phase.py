# OUTSIDE WPMS: host lab, B2 (2026-12-23) — diagnostic, written after the WAV was read. Usage: python3 THIS.py REC.wav ../analysis/analysis.json
import sys, json, math
import numpy as np
L = __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "../../../../03_Sample_Implementations/hw/tools/host/lab")
sys.path.insert(0, L); sys.dont_write_bytecode = True
import analyze_lab_recording as A, lab_render as R
EV = __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "../")
doc = R.Timeline.load(EV + "wpms_gui_20261222_221042_with_origin.json"); tl = R.Timeline.from_log(doc)
res = json.load(open(sys.argv[2])); al = res["alignment"]; a, b = al["a"], al["b"]; T = res["takes"]
XL, XR, fs, bits = A.read_wav(sys.argv[1]); X = XL.astype(float) / 2**23
FS = R.FS; n1 = T["T1"]
# phase of rec x conj(replay) per band, per take: the chain's phase vs frequency
def ph(n0, sec, lo, hi):
    m0 = int(round(a + b * n0)); cnt = int(sec * FS)
    P, _ = R.render_float(tl, (m0 - a) / b, 1 / b, cnt); x = X[m0:m0 + cnt]
    zx, zp = A.analytic_band(x, lo, hi, 2.0), A.analytic_band(P, lo, hi, 2.0)
    v = np.sum(zx * np.conj(zp)); g = abs(v) / np.sum(np.abs(zp)**2)
    return math.degrees(np.angle(v)), A.db(g)
print("phase (deg) and gain (dB) of the recording against the replay, by band:")
rows = [("T1", n1 + FS // 10, 8, 995.5, 1000.4)]
for blk_f, (lo, hi) in ((130.8, (126.9, 134.7)), (261.6, (257.7, 265.5)), (329.6, (325.7, 333.5)), (392.0, (388.1, 395.9)),
                        (523.3, (519.3, 527.2)), (659.3, (655.3, 663.2)), (784.0, (780.1, 787.9)), (1046.5, (1042.6, 1050.4))):
    rows.append((f"T2 {blk_f}", T["T2"] + FS, 30, lo, hi))
rows += [("T3", T["T3"] + FS, 30, 370, 430), ("T4 A", T["T4"] + FS, 30, 212.5, 227.5), ("T4 B", T["T4"] + FS, 30, 872.5, 887.5),
         ("T7 130.8", T["T7"] + FS, 15, 126.9, 134.7), ("T7 1046.5", T["T7"] + FS, 15, 1042.6, 1050.4)]
out = []
for name, n0, sec, lo, hi in rows:
    p, g = ph(n0, sec, lo, hi); fc = (lo + hi) / 2
    out.append((fc, p))
    print(f"  {name:12s} {fc:8.1f} Hz at {(n0 - n1) / FS:6.1f} s: phase {p:+8.2f} deg = {-p / 360 / fc * 1e3:+.4f} ms, gain {g:+.2f} dB")
