#!/usr/bin/env python3
# ============================================================================
# lab_expected.py — OUTSIDE WPMS: the expected values of the Lab's board session
# (LAB_BOARD_PLAN_2026-12-16 §3, §5 B0 item 1), written before the session.
#
# Every value comes from the integers the switch will hold (the presets'
# slots, the ROM's test origin), not from the knobs' nominal values (plan §1.3):
#   T1  test origin: carrier, envelope null spacing, main-lobe period
#   T2  Dirichlet scale: each block's lobe period, its band
#   T3  lab_t3_single: crest factor and RMS with zero and Schroeder phases
#       (rendered over one whole period by lab_render.render_float)
#   T4  lab_t4_pair: the realized lobe offset tau_B - tau_A
#   T5  Chirp bloom: each block's band and the drift of its spacing
#   T6  the window holds of T3's block: spectral centroid sum f A^2 / sum A^2
#   T7  the headroom indicator of Dirichlet scale for G = 8 .. 2
# The timing-dependent values (envelopes, the start of each block, GO times)
# come from the session's own log after it (B2: lab_render, the replay).
#
#   python3 lab_expected.py [--presets] [--out DIR] [--date YYYY-MM-DD]
#     --presets  (re)write presets/lab_t3_single.json and lab_t4_pair.json
# License: MIT (Layer 3 tooling; not part of the WPMS design).
# ----------------------------------------------------------------------------
# REVISION HISTORY(RH)
# 001 2026-12-18       Claude Code   Add : First version (LAB_BOARD_PLAN_2026-12-16 §5 B0).
# ============================================================================
import argparse, json, math, os, sys

import numpy as np

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lab_shapes as LS                  # noqa: E402
import lab_render as R                   # noqa: E402
C = LS.C
ROM = R.ROM
FS = R.FS
M32 = R.M32
EVID = os.path.normpath(os.path.join(HERE, "..", "..", "..", "..", "..", "04_Verification_Evidence", "host_lab"))
PRESETS = os.path.join(HERE, "presets")

# ---- the two new presets (plan §3 T3, T4) ------------------------------------------------------------
T3_BLOCK = dict(f=400.0, df=0.25, level=0.0, glide=60.0, gamma=1e-4, N=240, route=3,
                chirp=0.0, ph0=0.0, phd1=0.0, phd2=0.0, phase_preset="Zero",
                win_mode="gauss", win_pos=0.5, win_peak_db=0.0, win_start_db=0.0, win_slope_db=0.0, win_curv_db=0.0)
# G of T3, T4 (and T6): 9, as T2's preset. The Lab writes the master knobs before the blocks' GOs, so a
# preset with a lower G than the one playing would first play the old blocks louder: T2's blocks at G 7
# clip, and CLIP is sticky (the Lab cannot clear it), which would spoil T7. Level 0 dB makes up for it:
# zero-phase peak -10 dBFS, Schroeder RMS -36 dBFS.
T3_G = 9
T4_A = dict(T3_BLOCK, f=220.0, df=0.0625)                     # block 1, tau = 0
T4_B = dict(T3_BLOCK, f=880.0, df=0.0625)                     # block 2, two octaves up, tau = 4 s
T4_TAU_B = 4.0
T4_G = 9
T2_G = 9                                  # T2 and T7 start: the eight lobes peak about -6 dBFS (G 8: 0 dBFS, clipped)
# T6: the holds of T3's block (plan: p = 0, 0.5, 1, then Raw with a positive curvature)
T6_HOLDS = [("p = 0", dict(win_pos=0.0)), ("p = 0.5", dict(win_pos=0.5)), ("p = 1", dict(win_pos=1.0)),
            ("Raw: start 0 dB, slope -0.4 dB/bin, curvature +0.0035 dB/bin²",
             dict(win_mode="raw", win_start_db=0.0, win_slope_db=-0.4, win_curv_db=0.0035))]
# tolerances (plan §3), option B / option A
TOL = {"T1 carrier Hz": (0.02, 0.02), "T1 null spacing ms": (0.5, 0.5), "T2 period ms": (5.0, 5.0),
       "T2 envelope corr": (0.95, 0.99), "T3 RMS dB": (0.5, 0.5), "T3 crest dB": (1.0, 0.2),
       "T4 offset ms": (10.0, 1.0), "T5 envelope corr": (0.90, 0.99), "T6 centroid %": (2.0, 0.5),
       "T8 envelope corr": (0.95, 0.99)}


def starter(name):
    return json.load(open(os.path.join(PRESETS, name + ".json")))


def preset_doc(name, note, blocks, sweep, g):
    """A preset in the starters' format: all eight blocks (the given ones, the rest from Dirichlet scale)."""
    base = {b["b"]: b["knobs"] for b in starter("dirichlet_scale")["blocks"]}
    out = []
    for b in range(8):
        k = dict(LS.LAB_DEFAULTS)
        k.update(blocks.get(b, base[b]))
        slots = [C.s32(x) for x in LS.lab_slots(k)[0]]
        out.append(dict(b=b, knobs=k, slots=slots, rtout=int(k["route"]) & 3))
    return {"version": 1, "name": name, "note": note, "nmax": 1008,
            "master": {"mg_target": 0, "mg_rate": 13933, "g_ctrl": 0x10 | g}, "sweep": list(sweep), "blocks": out}


def t4_blocks():
    dfq = LS.lab_slots(T4_B)[0][0xB] * FS / M32                 # df as the switch holds it (set_tau)
    b = dict(T4_B, phd1=LS.phd1_of_tau(T4_TAU_B, dfq), phase_preset="Custom")
    return {1: dict(T4_A), 2: b}


def make_presets():
    t3 = preset_doc("Lab T3 single", "Plan T3 and T6: one block, N = 240 at 1/4 Hz around 400 Hz, Gaussian "
                    "window (gamma 1e-4), zero phases, G = 9 (level 0 dB). The 4 s pulses; Phases -> Schroeder -> Seed "
                    "makes a steady tone with the same RMS (Parseval) and a peak about 20 dB lower.",
                    {0: T3_BLOCK}, [0], T3_G)
    t4 = preset_doc("Lab T4 pair", "Plan T4: two blocks two octaves apart (220 Hz and 880 Hz), N = 240 at 1/16 Hz, "
                    "lobe offset tau = 0 and 4 s, G = 9 (level 0 dB). Each 16 s, A's pulse, then B's 4 s later.",
                    t4_blocks(), [1, 2], T4_G)
    t2 = json.loads(json.dumps(starter("dirichlet_scale")))
    t2["name"] = "Lab T2 scale G9"
    t2["note"] = ("Plan T2 and T7: Dirichlet scale's eight blocks, unchanged, at G = 9. At its own G = 8 the eight "
                  "lobes, starting within a few ms of each other, reach 0 dBFS and clip (lab_expected.py), and "
                  "CLIP, sticky, would then read 1 before T7.")
    t2["master"]["g_ctrl"] = 0x10 | T2_G
    return {"lab_t2_scale_g9": t2, "lab_t3_single": t3, "lab_t4_pair": t4}


# ---- helpers ---------------------------------------------------------------------------------------
def st_of(slots):
    return [R.s32(x) for x in slots]


def amps(st, mg=0):
    N = st[0] & 0xFFF
    return R.exp2_q131(R.window_log2_q30(st, N) + (st[R.S_LP] << 4) + (mg << 4)).astype(float) / 2 ** 31


def freqs(st):
    N = st[0] & 0xFFF
    _, fw = R.bin_words(st, N)
    fw = np.where(fw >= M32 // 2, fw - M32, fw)
    return fw.astype(float) * FS / M32


def period_s(st):
    return M32 / (st[R.S_OMD1] * FS)


def one_block_timeline(slots, g, n0=1000):
    L = [R.Landing(n0, {0: (R.FULL, st_of(slots), 3)}, 1, seq=1, note="block")]
    return R.Timeline(L, [], g_dip=g, g_ctrl0=0x10 | g)


def crest_rms(slots, g):
    """Sample peak and RMS (dBFS) over one whole period, rendered (float, 48 kHz), from 1 s after the block
    lands (its level glide has settled, as in the take: the analysis skips the glide too)."""
    tl = one_block_timeline(slots, g)
    P = period_s(st_of(slots)) * FS
    cnt = int(math.floor(P))
    L, _ = R.render_float(tl, tl.n_start + FS, 1.0, cnt)
    pk = float(np.max(np.abs(L)))
    rms = float(np.sqrt(np.mean(L ** 2)))
    return 20 * math.log10(pk), 20 * math.log10(rms)


def centroid(st):
    a = amps(st)
    f = freqs(st)
    return float((f * a * a).sum() / (a * a).sum())


def tau_of(st):
    """The first lobe after the block starts playing: n with PHD1 + n OMD1 = 0 (mod 2^32), in seconds."""
    n = ((-st[R.S_PHD1]) % M32) / st[R.S_OMD1]
    n = n % (M32 / st[R.S_OMD1])
    return n / FS


# ---- the expected values ------------------------------------------------------------------------------
def compute():
    E = {"plan": "LAB_BOARD_PLAN_2026-12-16.md", "nmax": 1008, "fs": FS, "tolerances_B_A": TOL, "takes": {}}
    T = E["takes"]
    presets = make_presets()
    # T1: the ROM's test origin
    v = ROM.origin_block(1008)
    st = st_of(v)
    N = st[0]
    fc = (st[R.S_OM0] + (N - 1) / 2 * st[R.S_OMD1]) * FS / M32
    df = st[R.S_OMD1] * FS / M32
    T["T1"] = dict(what="test origin (ROM)", N=N, OM0=st[R.S_OM0], OMD1=st[R.S_OMD1],
                   carrier_hz=fc, bin0_hz=st[R.S_OM0] * FS / M32, df_hz=df,
                   null_spacing_ms=1e3 / (N * df), lobe_period_s=1 / df, slots=st)
    # T2: Dirichlet scale
    d = starter("dirichlet_scale")
    d9 = presets["lab_t2_scale_g9"]
    assert [b["slots"] for b in d9["blocks"]] == [b["slots"] for b in d["blocks"]]
    blocks = []
    for b in d["blocks"]:
        s = st_of(b["slots"])
        f = freqs(s)
        blocks.append(dict(b=b["b"], f_knob=b["knobs"]["f"], N=s[0], OMD1=s[R.S_OMD1],
                           df_hz=s[R.S_OMD1] * FS / M32, period_s=period_s(s),
                           band_hz=[float(f.min()), float(f.max())], slots=s))
    T["T2"] = dict(what="Dirichlet scale (lab_t2_scale_g9: the same blocks at G = 9)", sweep=d["sweep"],
                   g_ctrl=d9["master"]["g_ctrl"], blocks=blocks,
                   sum_N=sum(x["N"] for x in blocks if x["b"] in d["sweep"]))
    # T3: lab_t3_single
    p3 = presets["lab_t3_single"]
    s0 = st_of(p3["blocks"][0]["slots"])
    k = dict(T3_BLOCK, phase_preset="Schroeder")
    d1, d2 = LS.phase_preset("Schroeder", 240)
    k.update(phd1=float(d1), phd2=float(d2))
    s1 = st_of(LS.lab_slots(k)[0])
    pz, rz = crest_rms(s0, T3_G)
    ps, rs = crest_rms(s1, T3_G)
    f3 = freqs(s0)
    T["T3"] = dict(what="lab_t3_single: zero phases, then Schroeder (Seed)", period_s=period_s(s0),
                   band_hz=[float(f3.min()), float(f3.max())], G=T3_G,
                   zero=dict(peak_dbfs=pz, rms_dbfs=rz, crest_db=pz - rz),
                   schroeder=dict(peak_dbfs=ps, rms_dbfs=rs, crest_db=ps - rs, PHD1=s1[R.S_PHD1], PHD2=s1[R.S_PHD2]),
                   rms_change_db=rs - rz, crest_change_db=(ps - rs) - (pz - rz),
                   flat_window_reference=dict(crest_zero_db=26.81, crest_schroeder_db=5.60, source="V-L1, N = 240"),
                   slots_zero=s0, slots_schroeder=s1)
    # T4: lab_t4_pair
    p4 = presets["lab_t4_pair"]
    sa, sb = st_of(p4["blocks"][1]["slots"]), st_of(p4["blocks"][2]["slots"])
    ta, tb = tau_of(sa), tau_of(sb)
    T["T4"] = dict(what="lab_t4_pair: block 1 (A, tau 0), block 2 (B, tau 4 s)", G=T4_G,
                   tau_a_s=ta, tau_b_s=tb, offset_s=tb - ta, period_s=period_s(sa),
                   band_a_hz=[float(freqs(sa).min()), float(freqs(sa).max())],
                   band_b_hz=[float(freqs(sb).min()), float(freqs(sb).max())],
                   plus="the difference of the two blocks' first sweeps, from the session log (B2)",
                   slots_a=sa, slots_b=sb)
    # T5: chirp bloom
    c = starter("chirp_bloom")
    T["T5"] = dict(what="Chirp bloom", sweep=c["sweep"], blocks=[
        dict(b=b["b"], c_hz=LS.omd2_hz(st_of(b["slots"])[R.S_OMD2] & 0xFFFFFFFF),
             drift_hz=(st_of(b["slots"])[0] - 2) * LS.omd2_hz(st_of(b["slots"])[R.S_OMD2] & 0xFFFFFFFF),
             band_hz=[float(freqs(st_of(b["slots"])).min()), float(freqs(st_of(b["slots"])).max())],
             slots=st_of(b["slots"]))
        for b in c["blocks"] if b["b"] in c["sweep"]], envelope="from the replay (B2)")
    # T6: centroid of each hold
    holds = []
    for name, kw in T6_HOLDS:
        kk = dict(T3_BLOCK)
        kk.update(kw)
        s = st_of(LS.lab_slots(kk)[0])
        pk, rms = crest_rms(s, T3_G)
        holds.append(dict(hold=name, knobs=kw, centroid_hz=centroid(s), peak_dbfs=pk, rms_dbfs=rms,
                          LS0=s[R.S_LS0], LAD1=s[R.S_LAD1], LAD2=s[R.S_LAD2], slots=s))
    T["T6"] = dict(what="lab_t3_single's block 0, window holds of 20 s", holds=holds, G=T3_G)
    # T7: the headroom indicator of Dirichlet scale
    dblocks = [(b["slots"], b["rtout"]) for b in d["blocks"] if b["b"] in d["sweep"]]
    ind = [dict(G=g, indicator_dbfs=max(LS.peak_dbfs(dblocks, g, 0))) for g in range(9, 4, -1)]
    T["T7"] = dict(what="lab_t2_scale_g9, then G = 8, 7, 6 (8 s each)", steps_G=[9, 8, 7, 6], indicator=ind,
                   rule="CLIP stays 0 while the indicator is below 0 dBFS (it is an upper bound, lab_v1.md D3)")
    T["T8"] = dict(what="free performance", reject0=0, envelope="from the replay (B2)")
    return E, presets


def fmt_md(E, date, commit_note):
    T = E["takes"]
    t1, t2, t3, t4, t5, t6, t7 = (T[k] for k in ("T1", "T2", "T3", "T4", "T5", "T6", "T7"))
    L = []
    L.append(f"# Expected values of the Lab board session / Lab 実機収録の期待値 ({date})")
    L.append("")
    L.append(f"*CC0 · written by `hw/tools/host/lab/lab_expected.py` before the session, per "
             f"`LAB_BOARD_PLAN_2026-12-16.md` §5 B0. Every value is computed from the integers the switch will hold "
             f"(plan §1.3). {commit_note}*")
    L.append("")
    L.append("*セッション前に `lab_expected.py` が書いた期待値。値はすべて、スイッチが実際に持つ整数から計算した。*")
    L.append("")
    L.append("| Take | Feature | Expected | Tolerance (B / A) |")
    L.append("|---|---|---|---|")
    L.append(f"| T1 | carrier (centre of the band) | **{t1['carrier_hz']:.4f} Hz** "
             f"(OM0 {t1['OM0']:,}, OMD1 {t1['OMD1']}, N {t1['N']}) | ±0.02 Hz after the clock correction |")
    L.append(f"| T1 | envelope null spacing | **{t1['null_spacing_ms']:.4f} ms** = 1/(N Δf), Δf = {t1['df_hz'] * 1e3:.6f} mHz "
             f"| ±0.5 ms |")
    L.append(f"| T1 | main-lobe period | {t1['lobe_period_s']:.3f} s (shown, not measured in 60 s) | — |")
    per = sorted(set(round(b["period_s"], 6) for b in t2["blocks"]))
    L.append(f"| T2 | lobe period of each block (band-filtered) | **{per[0]:.5f} s** for all eight "
             f"(OMD1 {t2['blocks'][0]['OMD1']} → Δf {t2['blocks'][0]['df_hz']:.8f} Hz) | ±5 ms |")
    L.append("| T2 | overall envelope | from the replay (B2) | correlation ≥ 0.95 / ≥ 0.99 |")
    L.append(f"| T3 | RMS, zero → Schroeder | **{t3['rms_change_db']:+.3f} dB** (zero {t3['zero']['rms_dbfs']:.2f}, "
             f"Schroeder {t3['schroeder']['rms_dbfs']:.2f} dBFS at G = {t3['G']}) | ±0.5 dB |")
    L.append(f"| T3 | crest factor | **CF_zero {t3['zero']['crest_db']:.2f} dB → CF_schr {t3['schroeder']['crest_db']:.2f} dB** "
             f"(peak {t3['zero']['peak_dbfs']:.2f} → {t3['schroeder']['peak_dbfs']:.2f} dBFS) | ±1.0 dB / ±0.2 dB |")
    L.append(f"| T4 | B's pulse after A's | **{t4['offset_s'] * 1e3:.3f} ms** (τ_A {t4['tau_a_s'] * 1e3:.3f} ms, "
             f"τ_B {t4['tau_b_s'] * 1e3:.3f} ms, realized) + the difference of the blocks' first sweeps, from the log "
             f"| ±10 ms / ±1 ms |")
    L.append("| T5 | envelope | from the replay (B2) | correlation ≥ 0.90 / ≥ 0.99 |")
    for h in t6["holds"]:
        L.append(f"| T6 | centroid, {h['hold']} | **{h['centroid_hz']:.3f} Hz** | ±2 % / ±0.5 % |")
    first = next((x for x in t7["indicator"] if x["indicator_dbfs"] >= 0), None)
    L.append("| T7 | CLIP against the indicator | CLIP 0 while the indicator < 0 dBFS; indicator "
             + ", ".join(f"G {x['G']}: {x['indicator_dbfs']:+.2f}" for x in t7["indicator"])
             + f" dBFS (first ≥ 0 at G = {first['G'] if first else '—'}). G steps 9 → 8 → 7 → 6, 8 s each. "
             "Every CLIP read of the log equals the sticky clip of the replay (B2: exact render) | "
             "exact (counter read) |")
    L.append("| T8 | REJECT[0]; envelope | 0; from the replay (B2) | correlation ≥ 0.95 / ≥ 0.99; E-BIT with A |")
    L.append("")
    L.append("## Details / 詳細")
    L.append("")
    L.append(f"- **T1** bin 0 at {t1['bin0_hz']:.6f} Hz, Δf {t1['df_hz']:.9f} Hz, N {t1['N']}: the band "
             f"{t1['bin0_hz']:.4f} … {t1['bin0_hz'] + (t1['N'] - 1) * t1['df_hz']:.4f} Hz.")
    L.append("- **T2** blocks (b, nominal f, realized band):")
    for b in t2["blocks"]:
        L.append(f"  - {b['b']}: {b['f_knob']} Hz, N {b['N']}, band {b['band_hz'][0]:.3f} … {b['band_hz'][1]:.3f} Hz, "
                 f"period {b['period_s']:.6f} s")
    L.append(f"- **T3** period {t3['period_s']:.6f} s, band {t3['band_hz'][0]:.3f} … {t3['band_hz'][1]:.3f} Hz. "
             f"Schroeder words PHD1 {t3['schroeder']['PHD1']}, PHD2 {t3['schroeder']['PHD2']}. "
             f"For a flat window (V-L1) the crest went 26.81 → 5.60 dB; this block's Gaussian window gives the values above.")
    L.append(f"- **T4** period {t4['period_s']:.6f} s; band A {t4['band_a_hz'][0]:.3f} … {t4['band_a_hz'][1]:.3f} Hz, "
             f"band B {t4['band_b_hz'][0]:.3f} … {t4['band_b_hz'][1]:.3f} Hz (two octaves apart).")
    L.append("- **T5** blocks: " + "; ".join(f"{b['b']}: c {b['c_hz']:+.6f} Hz/bin, drift {b['drift_hz']:+.4f} Hz, "
                                              f"band {b['band_hz'][0]:.2f} … {b['band_hz'][1]:.2f} Hz" for b in t5["blocks"]))
    L.append("- **T6** holds (LS0, LAD1, LAD2; peak and RMS at G = 9 with zero phases):")
    for h in t6["holds"]:
        L.append(f"  - {h['hold']}: {h['LS0']}, {h['LAD1']}, {h['LAD2']}; peak {h['peak_dbfs']:.2f}, RMS {h['rms_dbfs']:.2f} dBFS")
    L.append("")
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser(description="lab_expected: the expected values of the Lab board session")
    ap.add_argument("--presets", action="store_true", help="write presets/lab_t3_single.json and lab_t4_pair.json")
    ap.add_argument("--out", default=EVID)
    ap.add_argument("--date", default="2026-12-18")
    ap.add_argument("--note", default="")
    a = ap.parse_args()
    E, presets = compute()
    if a.presets:
        for n, doc in presets.items():
            p = os.path.join(PRESETS, n + ".json")
            json.dump(doc, open(p, "w"), indent=1)
            print(f"lab_expected: preset -> {p}")
    # the presets on disk must be the ones the expected values were computed from
    for n, doc in presets.items():
        p = os.path.join(PRESETS, n + ".json")
        if not os.path.exists(p) or json.load(open(p)) != json.loads(json.dumps(doc)):
            raise SystemExit(f"lab_expected: {p} differs from what lab_expected.py computes (run with --presets)")
    os.makedirs(a.out, exist_ok=True)
    jp = os.path.join(a.out, f"expected_{a.date}.json")
    mp = os.path.join(a.out, f"expected_{a.date}.md")
    json.dump(E, open(jp, "w"), indent=1)
    open(mp, "w").write(fmt_md(E, a.date, a.note) + "\n")
    print(f"lab_expected: -> {jp}\nlab_expected: -> {mp}")
    print(fmt_md(E, a.date, a.note).split("## Details")[0])


if __name__ == "__main__":
    main()
