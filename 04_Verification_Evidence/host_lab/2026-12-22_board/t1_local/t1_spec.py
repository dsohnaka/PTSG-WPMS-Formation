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
for t0, t1 in ((0.0, 10.0), (0.0, 64.0), (10.0, 64.0)):
    m0 = int(round(a + b * (n1 + t0 * FS))); cnt = int((t1 - t0) * FS)
    P, _ = R.render_float(tl, (m0 - a) / b, 1 / b, cnt)
    x = X[m0:m0 + cnt]
    N = 1 << 23
    Zx, Zp = np.fft.rfft(x, N), np.fft.rfft(P, N)
    f = np.arange(len(Zx)) * FS / N * b
    s = (f > 994) & (f < 1002)
    px, pp = np.abs(Zx[s])**2, np.abs(Zp[s])**2
    cx, cp = np.sum(f[s]*px)/np.sum(px), np.sum(f[s]*pp)/np.sum(pp)
    wx = math.sqrt(np.sum((f[s]-cx)**2*px)/np.sum(px)); wp = math.sqrt(np.sum((f[s]-cp)**2*pp)/np.sum(pp))
    # complex transfer between them in band
    H = Zx[s] / np.where(np.abs(Zp[s]) > 0, Zp[s], 1)
    strong = pp > 1e-3 * pp.max()
    ph = np.unwrap(np.angle(H[strong])); ff = f[s][strong]
    sl = np.polyfit(ff, ph, 1)[0]
    print(f"[{t0:.0f},{t1:.0f}] s: centroid rec {cx:.4f} Hz, replay {cp:.4f} Hz (diff {cx-cp:+.4f}); rms width rec {wx:.4f}, replay {wp:.4f}; "
          f"|H| over strong bins {A.db(np.median(np.abs(H[strong]))):.2f} dB (p10 {A.db(np.percentile(np.abs(H[strong]),10)):.2f}, p90 {A.db(np.percentile(np.abs(H[strong]),90)):.2f}); "
          f"phase slope -> delay {sl/(2*np.pi)*1e3:+.3f} ms")
    if t1 == 64.0 and t0 == 0.0:
        for fc in np.arange(995.0, 1001.01, 0.25):
            k = (f[s] >= fc - 0.125) & (f[s] < fc + 0.125)
            print(f"   {fc:7.2f} Hz: rec {10*np.log10(np.sum(px[k])+1e-30):7.1f}  replay {10*np.log10(np.sum(pp[k])+1e-30):7.1f} dB")
