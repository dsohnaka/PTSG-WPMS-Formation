# OUTSIDE WPMS: host lab, B2 (2026-12-23) — diagnostic, written after the WAV was read. Usage: python3 THIS.py REC.wav ../analysis/analysis.json
import sys, json, math
import numpy as np
L = __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "../../../../03_Sample_Implementations/hw/tools/host/lab")
sys.path.insert(0, L); sys.dont_write_bytecode = True
import analyze_lab_recording as A, lab_render as R
EV = __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "../")
doc = R.Timeline.load(EV + "wpms_gui_20261222_221042_with_origin.json"); tl = R.Timeline.from_log(doc)
res = json.load(open(sys.argv[2])); al = res["alignment"]; a, b = al["a"], al["b"]
XL, XR, fs, bits = A.read_wav(sys.argv[1]); X = XL.astype(float) / 2**23
FS = R.FS; n1 = tl.landings[0].n
m0 = int(round(a + b * n1)) - FS; cnt = 14 * FS
P, _ = R.render_float(tl, (m0 - a) / b, 1 / b, cnt)
x = X[m0:m0 + cnt]
print("local lag of the recording against the replay (samples), 0.25 s windows, full band:")
for t in (-0.5, 0.0, 0.1, 0.25, 0.5, 1, 2, 3, 5, 8, 11):
    k0 = int((t + 1) * FS); W = FS // 4
    if k0 - 200 < 0: continue
    lag, rho, sg = A.xcorr_lag(x[k0 - 200:k0 + W + 200], P[k0:k0 + W], 200)
    print(f"  T1 {t:+5.2f} s: lag {lag:+8.3f}, rho {rho:.4f}, sign {sg:+.0f}")
zx = A.analytic_band(x, 995.5, 1000.4, 0.6); zp = A.analytic_band(P, 995.5, 1000.4, 0.6)
q = zx * np.conj(zp)
print("phase of rec x conj(replay), band 995.5-1000.4 Hz:")
for t in (0.0, 0.05, 0.1, 0.2, 0.3, 0.5, 0.75, 1, 1.5, 2, 3, 4, 6, 8, 10, 12):
    k = int((t + 1) * FS); s = slice(k, k + 480)
    v = np.sum(q[s])
    print(f"  T1 {t:+5.2f} s: arg {math.degrees(np.angle(v)):+8.2f} deg, |zx| {A.db(np.sqrt(np.mean(np.abs(zx[s])**2))):6.1f}, |zp| {A.db(np.sqrt(np.mean(np.abs(zp[s])**2))):6.1f} dBFS")
