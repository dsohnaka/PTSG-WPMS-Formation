#!/usr/bin/env python3
# OUTSIDE WPMS: host lab, B2 (2026-12-23) — a deviation found AFTER the WAV was read: lab_render.render_float (B0,
# RH001) renders silence for a segment that starts at MG mute (-2^31) when MG then rises inside it (the separable
# path's amp0 = exp2_q131(win + LP<<4 + MG(segment start)<<4) underflows to integer 0; the per-sample MG factor
# then multiplies 0). In the session of 2026-12-22: the Lab's test origin at T1 + 914.15 s, landing in the mute
# of 908.58 s. render_exact is not affected; nor are the RTL replays.
# Here, WITHOUT changing lab_render.py: (1) the bug shown; (2) the segments of the session it touches; (3) a
# patched COPY (the separable path's reference level taken without MG; nothing else) checked against render_exact
# and used for a SUPPLEMENTARY T8 envelope correlation (the committed analysis's model, gain and floor).
#   python3 render_float_mute.py REC.wav ../analysis/analysis.json [--fig OUT.png]
import inspect, json, math, os, sys
import numpy as np
LAB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../../03_Sample_Implementations/hw/tools/host/lab")
sys.path.insert(0, os.path.abspath(LAB)); sys.dont_write_bytecode = True
import analyze_lab_recording as A, lab_render as R   # noqa: E402
FS = R.FS
EV = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../")
wav, ana = sys.argv[1], sys.argv[2]
fig = sys.argv[sys.argv.index("--fig") + 1] if "--fig" in sys.argv else None
doc = R.Timeline.load(EV + "wpms_gui_20261222_221042_with_origin.json"); tl = R.Timeline.from_log(doc)
res = json.load(open(ana)); al = res["alignment"]; a, b = al["a"], al["b"]; T = res["takes"]; n1 = T["T1"]

src = inspect.getsource(R.render_float)
old = "lvl0 = (int(s[S_LP]) << 4) + (int(mg_seg[0]) << 4)"
assert src.count(old) == 1
ns = dict(vars(R))
exec(src.replace("def render_float(", "def render_float_fixed(").replace(
    old, "lvl0 = (int(s[S_LP]) << 4) + ((int(mg_seg[0]) << 4) if mg_const else 0)"), ns)
RF = ns["render_float_fixed"]
lv = lambda x: A.db(np.sqrt(np.mean(np.asarray(x, float) ** 2)))

print("(1) the level (dBFS, left) of 0.25 s at T1 + 915.5 s:")
k0, k1 = int(n1 + 915.5 * FS), int(n1 + 915.75 * FS)
eL, _, _, _ = R.render_exact(tl, k0, k1)
print(f"    render_exact                         {lv(eL / 2 ** 23):8.2f}")
for start in (880.0, 914.0, 914.2):
    n0 = n1 + int(start * FS)
    P, _ = R.render_float(tl, n0, 1.0, k1 - n0); Q, _ = RF(tl, n0, 1.0, k1 - n0)
    print(f"    render_float from T1 + {start:5.1f} s       {lv(P[k0 - n0:]):8.2f}   patched copy {lv(Q[k0 - n0:]):8.2f}"
          f"   (patched - exact: max {np.max(np.abs(Q[k0 - n0:] - eL / 2 ** 23)) * 2 ** 23:.1f} LSB)")
print("(2) segments of the session that start with MG below -2^30 (-96 dB) and rise inside them (MG every 1 ms):")
n_end = int(tl.info["fit"][0] * doc["t_us"][-1] + tl.info["fit"][1])
hit = 0
for s0, s1, play, st, rt in tl.segments(n_end):
    if not play:
        continue
    m = tl.mg_at(np.arange(s0, s1, 48))                      # MG over the segment, every ms
    if m[0] < -(1 << 30) and m.max() > m[0]:
        hit += 1
        print(f"    T1 + {(s0 - n1) / FS:8.3f} ... {(s1 - n1) / FS:8.3f} s: MG {m[0]} at the start, up to {m.max()}, "
              f"blocks {play}")
print(f"    {hit} segment(s)")
print("(3) T8 envelope correlation (the committed model: gain {:+.2f} dB, floor {:.1f} dBFS):".format(
    al["gain_db"], res["T0"]["rms_dbfs"]))
XL, XR, fs, bits = A.read_wav(wav)
g = {0: 10 ** (al["gain_db"] / 20), 1: 10 ** (al["gain_right_db"] / 20)}
F2 = (10 ** (res["T0"]["rms_dbfs"] / 20)) ** 2
m0 = max(int(math.ceil(a + b * T["T8"])), 0); m1 = len(XL)
out = {}
for name, fn in (("render_float (committed)", R.render_float), ("patched copy", RF)):
    PL, PR = fn(tl, (m0 - a) / b, 1.0 / b, m1 - m0, dtype=np.float32)
    rr = []
    for c, (x, p) in enumerate(((XL, PL), (XR, PR))):
        ex = A.frames_rms(x[m0:m1].astype(float) / 2 ** 23)
        ep = A.frames_rms(p)
        rr.append(float(np.corrcoef(ex, np.sqrt(g[c] ** 2 * ep * ep + F2))[0, 1]))
        if c == 0:
            out[name] = (ex, ep)
    print(f"    {name:26s} left {rr[0]:.4f}, right {rr[1]:.4f} (tolerance >= 0.95)")
if fig:
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    f_, axs = plt.subplots(2, 1, figsize=(12, 4.4), dpi=130, sharex=True)
    for ax, (name, (ex, ep)) in zip(axs, out.items()):
        tt = (T["T8"] - n1) / FS + (np.arange(len(ex)) + 0.5) * 0.01 / b
        ax.plot(tt, 20 * np.log10(np.maximum(np.sqrt(g[0] ** 2 * ep * ep + F2), 1e-7)), color="#d1495b", lw=1.0,
                label="predicted (replay of the log)")
        ax.plot(tt, 20 * np.log10(np.maximum(ex, 1e-7)), color="#2e86ab", lw=0.7, alpha=0.85, label="recorded")
        ax.set_xlim(880, tt[-1]); ax.set_ylabel("left, dBFS"); ax.grid(color="#d9d9d9", lw=0.5)
        ax.set_title(f"T8 end, left: predicted by {name}", fontsize=9, loc="left")
    axs[0].legend(loc="lower left", fontsize=8, frameon=False); axs[1].set_xlabel("s after T1 (board time)")
    f_.tight_layout(); f_.savefig(fig)
