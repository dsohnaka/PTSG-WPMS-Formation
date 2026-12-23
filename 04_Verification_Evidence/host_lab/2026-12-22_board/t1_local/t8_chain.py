# OUTSIDE WPMS: host lab, B2 (2026-12-23) — diagnostic, written after the WAV was read. Usage: python3 THIS.py REC.wav ../analysis/analysis.json
# T8: the chain's transfer function (recording against the replay, Welch cross-spectrum, 2^15-point frames) and the
# envelope correlation of the committed analysis's model in 30 s windows. Nothing here changes a verdict.
import sys, json, math, os
import numpy as np
L = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../../03_Sample_Implementations/hw/tools/host/lab")
sys.path.insert(0, L); sys.dont_write_bytecode = True
import analyze_lab_recording as A, lab_render as R
EV = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../")
doc = R.Timeline.load(EV + "wpms_gui_20261222_221042_with_origin.json"); tl = R.Timeline.from_log(doc)
res = json.load(open(sys.argv[2])); al = res["alignment"]; a, b = al["a"], al["b"]; T = res["takes"]
XL, XR, fs, bits = A.read_wav(sys.argv[1]); X = XL.astype(float) / 2**23
FS = R.FS; n1 = T["T1"]
m0 = int(math.ceil(a + b * T["T8"])); m1 = len(X)
P, _ = R.render_float(tl, (m0 - a) / b, 1 / b, m1 - m0)
x = X[m0:m1]
g = 10 ** (al["gain_db"] / 20); F2 = (10 ** (res["T0"]["rms_dbfs"] / 20)) ** 2
print(f"T8 {(T['T8'] - n1) / FS:.1f} s ... the end of the recording, {(m1 - m0) / FS:.1f} s")
print("envelope correlation of the analysis's model (gain {:+.2f} dB, floor {:.1f} dBFS) in 30 s windows:".format(al["gain_db"], res["T0"]["rms_dbfs"]))
for t0 in range(0, int((m1 - m0) / FS), 30):
    s = slice(t0 * FS, min((t0 + 30) * FS, m1 - m0))
    ex, ep = A.frames_rms(x[s]), A.frames_rms(P[s])
    if len(ex) < 10: continue
    r = float(np.corrcoef(ex, np.sqrt(g * g * ep * ep + F2))[0, 1])
    print(f"  {(T['T8'] - n1) / FS + t0:6.1f} s: r {r:.4f}; rec peak 10 ms RMS {A.db(ex.max()):6.1f} dBFS")
Nf = 1 << 15; w = np.hanning(Nf); Sxp = 0; Spp = 0; Sxx = 0
for k in range(0, len(x) - Nf, Nf // 2):
    Zx, Zp = np.fft.rfft(x[k:k + Nf] * w), np.fft.rfft(P[k:k + Nf] * w)
    Sxp = Sxp + Zx * np.conj(Zp); Spp = Spp + np.abs(Zp) ** 2; Sxx = Sxx + np.abs(Zx) ** 2
f = np.arange(Nf // 2 + 1) * FS / Nf * b
H = Sxp / np.maximum(Spp, 1e-30); coh = np.abs(Sxp) ** 2 / np.maximum(Spp * Sxx, 1e-30)
print("the chain against the replay over T8 (bands of the cross-spectrum where the replay has energy, coherence > 0.9):")
for lo, hi in ((20, 60), (60, 200), (200, 1000), (1000, 3000), (3000, 6000), (6000, 10000), (10000, 15000), (15000, 18000), (18000, 20000), (20000, 22000), (22000, 23500)):
    m = (f >= lo) & (f < hi) & (coh > 0.9) & (Spp > 1e-6 * Spp.max())
    if m.sum() < 3:
        print(f"  {lo:5d} ... {hi:5d} Hz: (no bins)"); continue
    Hm = np.sum(Sxp[m]) / np.sum(Spp[m])
    ph = np.unwrap(np.angle(H[m])); d = -np.polyfit(f[m], ph, 1)[0] / (2 * np.pi) * 1e3 if m.sum() > 5 else float("nan")
    print(f"  {lo:5d} ... {hi:5d} Hz: |H| {A.db(abs(Hm)):+7.2f} dB, phase {math.degrees(np.angle(Hm)):+7.1f} deg, "
          f"group delay {d:+.4f} ms, {int(m.sum())} bins, median coherence {np.median(coh[m]):.4f}")
