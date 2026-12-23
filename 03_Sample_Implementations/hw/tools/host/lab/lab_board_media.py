#!/usr/bin/env python3
# ============================================================================
# lab_board_media.py — OUTSIDE WPMS: the figures of a Lab board session for its
# report and video (LAB_BOARD_PLAN_2026-12-16 §5 B2 item 4; LAB_B2_BRIEF_2026-12-22 §6).
#
#   * spectrogram strips of T1 ... T8 from the recording (left channel), each
#     in its take's band; T8 over the whole audio band, with the given moments
#     marked (e.g. the chirp overflows);
#   * "predicted against recorded" envelopes (10 ms RMS) of T2, T5 and T8: the
#     replay of the log at the recorder's instants, through the alignment,
#     gain and floor that analyze_lab_recording.py measured (its analysis.json);
#   * the first CLIP: the replay's samples around it (render_exact, bit for bit),
#     with the board's CLIP reads before and after it marked;
#   * T8's stereo part: rho(t), the correlation of left and right, recording and
#     replay in one figure (from analysis.json alone; LAB_B2_ADDENDUM_T8_STEREO
#     _2026-12-22 §3.3).
# Figures only: every number is the analysis's or the replay's.
#
#   python3 lab_board_media.py LOG.json REC.wav ANALYSIS.json --out DIR [--mark T8:686,707,771,854]
#   python3 lab_board_media.py --stereo-only ANALYSIS.json --out DIR
# License: MIT (Layer 3 tooling; not part of the WPMS design).
# ----------------------------------------------------------------------------
# REVISION HISTORY(RH)
# 001 2026-12-23       Claude Code   Add : First version (LAB_B2_BRIEF_2026-12-22 §6, the media).
# 002 2026-12-23       Claude Code   Add : the stereo part's rho(t) figure, --stereo-only.
# ============================================================================
import argparse, json, math, os, sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt          # noqa: E402

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import analyze_lab_recording as A        # noqa: E402
import lab_render as R                   # noqa: E402
FS = R.FS

BANDS = {"T1": (975, 1020), "T2": (100, 1100), "T3": (350, 450), "T4": (180, 920), "T5": (230, 580),
         "T6": (350, 450), "T7": (100, 1100), "T8": (0, 24000)}
INK, GRID, PRED, REC = "#1b1b1b", "#d9d9d9", "#d1495b", "#2e86ab"


def stft_db(x, nper, hop):
    w = np.hanning(nper)
    k = (len(x) - nper) // hop + 1
    if k < 1:
        return None, None, None
    idx = np.arange(nper)[None, :] + hop * np.arange(k)[:, None]
    S = np.abs(np.fft.rfft(x[idx] * w, axis=1)) ** 2
    S = 10 * np.log10(S / (np.sum(w) ** 2 / 4) + 1e-20)
    return S.T, (np.arange(k) * hop + nper / 2) / FS, np.arange(nper // 2 + 1) * FS / nper


def stereo_figures(res, out):
    """rho(t) of each pass of T8's stereo part, recording and replay (analysis.json's "stereo")."""
    made = []
    for i, d in enumerate(res.get("stereo") or []):
        t, rec, rep = (np.array(d[k], float) for k in ("t", "rho_rec", "rho_replay"))
        fig, ax = plt.subplots(figsize=(12, 4.2), dpi=130)
        ax.fill_between(t, rep - d["tol"], rep + d["tol"], color=PRED, alpha=0.12, lw=0,
                        label=f"tolerance, ±{d['tol']:g}")
        ax.plot(t, rep, color=PRED, lw=2.0, label="predicted (replay of the log)")
        ax.plot(t, rec, color=REC, lw=1.2, label="recorded")
        ax.axvline(0, color=INK, lw=0.8, ls="--")
        ax.text(0, -0.36, f" step 5: right chirp {d['lsb']:+d} LSB", color=INK, fontsize=9)
        if d.get("next_move") is not None and d["next_move"] < t[-1]:
            ax.axvline(d["next_move"], color=INK, lw=0.6, ls=":")
            ax.text(d["next_move"], -0.36, " next move", color=INK, fontsize=9)
        ax.set_ylim(-0.42, 1.08)
        ax.set_xlim(t[0], t[-1])
        ax.grid(color=GRID, lw=0.5)
        ax.set_xlabel("s after step 5 (board time)")
        ax.set_ylabel("correlation of left and right, ρ")
        ax.set_title("T8: the stereo image opens — ρ = 1 is mono, ρ = 0 is fully decorrelated (0.2 s windows)",
                     fontsize=10, loc="left")
        ax.legend(loc="upper right", fontsize=9, frameon=False)
        fig.tight_layout()
        p = os.path.join(out, f"stereo_rho{'' if len(res['stereo']) == 1 else f'_{i + 1}'}.png")
        fig.savefig(p)
        plt.close(fig)
        made.append(p)
    return made


def main():
    if "--stereo-only" in sys.argv:
        ap = argparse.ArgumentParser()
        ap.add_argument("--stereo-only", required=True, metavar="ANALYSIS.json")
        ap.add_argument("--out", required=True)
        a = ap.parse_args()
        os.makedirs(a.out, exist_ok=True)
        print("\n".join(stereo_figures(json.load(open(a.stereo_only)), a.out)) or "no stereo part in the analysis")
        return
    ap = argparse.ArgumentParser()
    ap.add_argument("log")
    ap.add_argument("wav")
    ap.add_argument("analysis")
    ap.add_argument("--out", required=True)
    ap.add_argument("--mark", action="append", default=[], help="TAKE:s,s,... seconds after T1 to mark")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    res = json.load(open(a.analysis))
    al = res["alignment"]
    aa, bb, pol = al["a"], al["b"], al["polarity"]
    gL, gR = 10 ** (al["gain_db"] / 20), 10 ** (al.get("gain_right_db", al["gain_db"]) / 20)
    floor = 10 ** (res["T0"]["rms_dbfs"] / 20) if res.get("T0") else 0.0
    T = {k: int(v) for k, v in res["takes"].items()}
    marks = {}
    for m in a.mark:
        k, v = m.split(":")
        marks[k] = [float(x) for x in v.split(",")]
    doc = R.Timeline.load(a.log)
    tl = R.Timeline.from_log(doc)
    fit = tl.info["fit"]
    n_end = int(fit[0] * doc["t_us"][-1] + fit[1])
    XL, XR, fs, bits = A.read_wav(a.wav)
    X = pol * XL.astype(np.float64) / 2 ** (bits - 1)
    Xr = pol * XR.astype(np.float64) / 2 ** (bits - 1)
    n1 = T["T1"]
    m_of = lambda n: aa + bb * n
    order = [k for k in ("T1", "T2", "T3", "T4", "T5", "T6", "T7", "T8") if k in T]
    span = {k: (T[k], T[order[i + 1]] if i + 1 < len(order) else n_end) for i, k in enumerate(order)}
    made = []

    # ---- spectrogram strips -----------------------------------------------------------------------------
    for k in order:
        n0, n1_ = span[k]
        m0, m1 = int(m_of(n0)), min(int(m_of(n1_)), len(X))
        lo, hi = BANDS[k]
        nper = 65536 if k == "T1" else (8192 if hi - lo < 1500 else 2048)
        hop = nper // 8
        S, t, f = stft_db(X[m0:m1], nper, hop)
        if S is None:
            continue
        sel = (f >= lo) & (f <= hi)
        fig, ax = plt.subplots(figsize=(12, 2.6), dpi=130)
        top = float(np.max(S[sel]))
        ax.imshow(S[sel], origin="lower", aspect="auto", cmap="magma", vmin=top - 70, vmax=top,
                  extent=[(n0 - n1) / FS + t[0], (n0 - n1) / FS + t[-1], f[sel][0], f[sel][-1]])
        for s in marks.get(k, []):
            ax.axvline(s, color="#7fdbff", lw=1.0, ls="--")
            ax.text(s, f[sel][-1], f" {s:g} s", color="#7fdbff", va="top", fontsize=8)
        ax.set_xlabel("s after T1 (board time)")
        ax.set_ylabel("Hz")
        ax.set_title(f"{k}: recording, left channel ({nper / FS * 1e3:.0f} ms Hann frames)", fontsize=10)
        fig.tight_layout()
        p = os.path.join(a.out, f"spectrogram_{k}.png")
        fig.savefig(p)
        plt.close(fig)
        made.append(p)

    # ---- predicted against recorded envelopes -------------------------------------------------------------
    for k in ("T2", "T5", "T8"):
        if k not in span:
            continue
        n0, n1_ = span[k]
        m0, m1 = int(math.ceil(m_of(n0))), min(int(math.floor(m_of(n1_))), len(X))   # as the analysis: to the end of the recording
        PL, PR = R.render_float(tl, (m0 - aa) / bb, 1.0 / bb, m1 - m0, dtype=np.float32)
        fig, axs = plt.subplots(2, 1, figsize=(12, 4.4), dpi=130, sharex=True)
        for ax, x, p, g, name in ((axs[0], X[m0:m1], PL, gL, "left"), (axs[1], Xr[m0:m1], PR, gR, "right")):
            ex, ep = A.frames_rms(x), A.frames_rms(p)
            model = np.sqrt(g * g * ep * ep + floor ** 2)
            r = float(np.corrcoef(ex, model)[0, 1])
            tt = (n0 - n1) / FS + (np.arange(len(ex)) + 0.5) * A.FRAME / FS / bb
            ax.plot(tt, 20 * np.log10(np.maximum(model, 1e-7)), color=PRED, lw=1.0, label="predicted (replay of the log)")
            ax.plot(tt, 20 * np.log10(np.maximum(ex, 1e-7)), color=REC, lw=0.7, alpha=0.85, label="recorded")
            ax.set_ylabel(f"{name}, dBFS")
            ax.grid(color=GRID, lw=0.5)
            ax.set_title(f"{k} {name}: 10 ms RMS, correlation {r:.4f}", fontsize=9, loc="left")
        axs[0].legend(loc="lower right", fontsize=8, frameon=False)
        axs[1].set_xlabel("s after T1 (board time)")
        fig.tight_layout()
        p = os.path.join(a.out, f"envelope_{k}.png")
        fig.savefig(p)
        plt.close(fig)
        made.append(p)

    # ---- the first CLIP ---------------------------------------------------------------------------------------
    clips = A.log_reads(doc, fit, A.A_CLIP)
    n_a = n1 + int(540 * FS)
    PL, PR = R.render_float(tl, n_a, 1.0, int(60 * FS), dtype=np.float32)
    first = A.first_clip(tl, PL, PR, n_a)
    if first[0] is not None:
        nf = first[0]
        w0, w1 = nf - int(0.35 * FS), nf + int(0.35 * FS)
        eL, eR, cl, cr = R.render_exact(tl, w0, w1)
        t = (np.arange(w0, w1) - n1) / FS
        fig, axs = plt.subplots(1, 2, figsize=(12, 3.6), dpi=130, gridspec_kw=dict(width_ratios=[2.2, 1]))
        ax = axs[0]
        ax.plot(t, eL / 2 ** 23, color=INK, lw=0.4)
        ax.axhline(1, color=PRED, lw=0.6, ls=":")
        ax.axhline(-1, color=PRED, lw=0.6, ls=":")
        for n, v in clips:
            if w0 <= n <= w1:
                ax.axvline((n - n1) / FS, color=REC if (v & 3) == 0 else PRED, lw=1.2)
                ax.text((n - n1) / FS, 1.05, f"CLIP {v & 3}", color=REC if (v & 3) == 0 else PRED, ha="center", fontsize=8)
        ax.axvline((nf - n1) / FS, color=PRED, lw=0.8, ls="--")
        ax.set_ylim(-1.15, 1.15)
        ax.set_xlabel("s after T1 (board time)")
        ax.set_ylabel("left, full scale")
        ax.set_title(f"T7, G = 8: the replay (render_exact) and the board's CLIP reads; first clip "
                     f"{(nf - n1) / FS:.6f} s", fontsize=9, loc="left")
        ax2 = axs[1]
        z0, z1 = (nf - n1) / FS - 0.0015, (nf - n1) / FS + 0.0035
        sel = (t >= z0) & (t <= z1)
        ax2.plot(t[sel] * 1e3, eL[sel] / 2 ** 23, ".-", color=INK, lw=0.6, ms=3)
        hit = sel & (np.abs(eL) >= 2 ** 23 - 1)
        ax2.plot(t[hit] * 1e3, eL[hit] / 2 ** 23, "o", color=PRED, ms=4, label=f"at full scale (left: {int(np.sum(np.abs(eL) >= 2 ** 23 - 1))} in the 0.7 s shown; CLIP flags L "
                 f"{int(np.sum(cl))}, R {int(np.sum(cr))})")
        ax2.axhline(1, color=PRED, lw=0.6, ls=":")
        ax2.axhline(-1, color=PRED, lw=0.6, ls=":")
        ax2.set_xlabel("ms after T1")
        ax2.ticklabel_format(axis="x", useOffset=False, style="plain")
        ax2.legend(fontsize=7, frameon=False, loc="upper right")
        ax2.set_title("the samples around it", fontsize=9, loc="left")
        fig.tight_layout()
        p = os.path.join(a.out, "first_clip.png")
        fig.savefig(p)
        plt.close(fig)
        made.append(p)
    made += stereo_figures(json.load(open(a.analysis)), a.out)
    print("\n".join(made))


if __name__ == "__main__":
    main()
