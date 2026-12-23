#!/usr/bin/env python3
# OUTSIDE WPMS: host lab, B2 (2026-12-23) — SUPPLEMENTARY to the committed analysis, written AFTER the WAV was read.
# Why: the recorder's clock is not a straight line against the board's. The chain's phase against the replay
# (chain_phase.log) is a pure delay that drifts from +0.213 ms at T1 to -0.02 ms at T7, so the analysis's one
# straight line (offset + one clock over 16 minutes) leaves T1 77 degrees out of phase at 998 Hz, and T1's two
# estimators (carrier by phase slope, nulls by zero crossings) need the recording and the replay in phase.
# What: ONE number is measured, the recording's delay against the replay in T1's band over T1's first 8 s
# (the phase of sum zx conj(zp) / (2 pi 998 Hz)); the part of the recording before T2 is advanced by it
# (a fractional delay by FFT); then the committed analyze_lab_recording.py (RH002, unchanged) is run on the
# whole session as before. No expected value, no tolerance, no line of the analysis is changed.
#   python3 t1_local.py LOG.json REC.wav ANALYSIS.json [--out DIR]
import json, math, os, sys
import numpy as np
LAB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../../03_Sample_Implementations/hw/tools/host/lab")
sys.path.insert(0, os.path.abspath(LAB)); sys.dont_write_bytecode = True
import analyze_lab_recording as A, lab_render as R   # noqa: E402
FS = R.FS
log, wav, ana = sys.argv[1:4]
out = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else None
full = json.load(open(ana))
a, b, T = full["alignment"]["a"], full["alignment"]["b"], full["takes"]
doc = R.Timeline.load(log)
tl = R.Timeline.from_log(doc)
XL, XR, fs, bits = A.read_wav(wav)
X = XL.astype(float) / 2 ** (bits - 1)
e1 = full and json.load(open(sorted(__import__("glob").glob(os.path.join(A.XP.EVID, "expected_*.json")))[-1]))
E = e1
lo = E["takes"]["T1"]["bin0_hz"] - 0.5
hi = E["takes"]["T1"]["bin0_hz"] + (E["takes"]["T1"]["N"] - 1) * E["takes"]["T1"]["df_hz"] + 0.5
m0 = int(round(a + b * (T["T1"] + FS // 10)))
cnt = 8 * FS
P, _ = R.render_float(tl, (m0 - a) / b, 1 / b, cnt)
zx, zp = A.analytic_band(X[m0:m0 + cnt], lo, hi, 2.0), A.analytic_band(P, lo, hi, 2.0)
phi = float(np.angle(np.sum(zx * np.conj(zp))))
fc = E["takes"]["T1"]["carrier_hz"] / b
delay = -phi / (2 * math.pi * fc) * FS                         # samples the recording lags the replay at T1
print(f"T1: phase of the recording against the replay {math.degrees(phi):+.2f} deg at {fc:.3f} Hz "
      f"-> the recording lags by {delay:+.3f} samples ({delay / FS * 1e3:+.4f} ms)")
m_T2 = int(math.floor(a + b * T["T2"]))
def advance(x, d):
    n = A.good_size(len(x) + 4096)
    Z = np.fft.rfft(x.astype(float), n)
    f = np.arange(len(Z)) / n
    return np.fft.irfft(Z * np.exp(2j * np.pi * f * d), n)[:len(x)]
XL2, XR2 = XL.copy(), XR.copy()
for src, dst in ((XL, XL2), (XR, XR2)):
    dst[:m_T2] = np.clip(np.round(advance(src[:m_T2], delay)), -2 ** 23, 2 ** 23 - 1).astype(dst.dtype)
res = A.analyze(doc, XL2, XR2, "B", E, bits=bits)
md = A.report_md(res, "SUPPLEMENTARY: the committed analysis with the recording before T2 advanced by T1's own "
                      f"delay ({delay:+.3f} samples)")
md = md.replace("\n\n|", f"\n\nT1's delay against the replay, measured in its band over T1 + 0.1 ... 8.1 s: "
                          f"{math.degrees(phi):+.2f} deg at {fc:.3f} Hz = {delay:+.3f} samples. Only the T1 rows "
                          f"are read from this run; the rest is the committed analysis's (analysis/analysis.md).\n\n|", 1)
print(md)
if out:
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, "t1_local.md"), "w").write(md)
    json.dump(dict(A.res_json(res), t1_delay_samples=delay, t1_phase_deg=math.degrees(phi)),
              open(os.path.join(out, "t1_local.json"), "w"), indent=1, default=A._js)
