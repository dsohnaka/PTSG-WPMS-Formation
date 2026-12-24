#!/usr/bin/env python3
# ============================================================================
# analyze_lab_recording.py — OUTSIDE WPMS: the Lab's board session, recorded,
# against the replay of its own log (LAB_BOARD_PLAN_2026-12-16 §3, §5 B0 item 3).
#
#   1. Replay: lab_render.Timeline.from_log(log) -> the board's sound at 48 kHz,
#      every GO on the sweep it landed on (APPLIED_SAMPLE, Lab RH002).
#   2. Alignment: the session's 10 ms envelopes give the coarse offset (the
#      replay starts at T1's onset, the test origin); then the waveform at
#      anchors every few seconds, a straight line m = a + b n (recorder sample m,
#      board sweep n): the offset and the clock (b - 1, in ppm). The replay is
#      then rendered again at the recorder's own instants (dt = 1/b) and the
#      line refined. Polarity and the chain's gain are measured, not assumed.
#   3. Takes: from the log's landings (the state the switch holds), in the
#      order of the session sheet: T1 the test origin; T2 the scale preset;
#      T3 lab_t3_single and its Schroeder seed; T4 lab_t4_pair; T5 Chirp bloom;
#      T6 lab_t3_single again and its four window holds; T7 the scale preset
#      again and its G steps; T8 from the next GO to the end of the log. T0 is
#      the quietest 5 s before T1 (SW[3] is not in the log). A take not found
#      is a FAIL.
#   4. Features (plan §3), in board time (recorder time x b):
#      T0 floor level and lines (recorded only; option A: exactly zero);
#      T1 carrier (the in-band product with the replay, its phase slope) and
#         null spacing (the zero crossings of the demodulated envelope against
#         the replay's, both through the same band; the chain's lines near the
#         band are measured in the residual against the replay and taken out);
#      T2 each block's lobe period (band-filtered envelope peaks); envelope;
#      T3 RMS and crest over whole periods, band-filtered, zero and Schroeder;
#      T4 B's pulse after A's (band-filtered peaks), expected from the log:
#         tau_B - tau_A plus the difference of the blocks' first played sweeps;
#      T5 envelope; T6 spectral centroid of each hold (Hann, whole periods),
#         a hold ending at the next GO on its block (RH002);
#      T7 every CLIP read of the log against the replay's sticky clip, and
#         CLIP 0 while the headroom indicator is below 0 dBFS, judged before
#         the replay's first clip only (CLIP is sticky; RH002);
#      T8 REJECT[0] since connect 0; envelope; E-BIT (option A): windows of
#         0.25 s at each take's start + 2 s, bit for bit (render_exact).
#      Envelopes: RMS in 10 ms frames; the model is sqrt(g^2 E_replay^2 + F^2)
#      with F the floor of T0; normalized (Pearson) correlation. T2, T5 and T8
#      on both channels, each with its own gain and floor; T1 gives the right
#      channel's gain and delay against the left (L = R there) (RH002).
#      T8, the stereo part (LAB_B2_ADDENDUM_T8_STEREO_2026-12-22; RH003): found in
#         the log (sweep [0, 1] with blocks 0 on L and 1 on R at the same chirp,
#         "step 4"; then block 1's OMD2, "step 5"), every pass of it; not in the
#         log = "not played", no verdict. The zero-lag correlation of L and R,
#         rho(t) = sum LR / sqrt(sum L^2 sum R^2), in 0.2 s windows every 0.1 s
#         from step 4 to 20 s after step 5, recording against replay; L = R in the
#         replay up to step 5 (E1); |rho| <= 0.1 in 2 s windows from 2 s after it
#         (E3); each channel's envelope after step 5 against its own replay (rho
#         does not change when L and R are exchanged; the envelopes do). Before
#         it, T1's right/left gain and delay are taken out and the 250 Hz comb,
#         where T0 shows its lines, is notched from both channels, and from the
#         replay alike.
#      --takes T1,T8: a session of only some takes (a separate take).
#   5. --selftest: synthetic recordings of a scripted session
#      (lab_session_sim.py): +20 ppm, a random offset, the 250 Hz comb at
#      -57 dBFS, white noise at -80 dBFS (option B), and an option A capture.
#      Every feature within a tenth of its tolerance; five mutants caught
#      (tau +50 ms, crest +2 dB, centroid +5 %, period +10 ms, a missing take);
#      two sessions more (RH002): a T6 hold followed by intermediate Raw settings,
#      and T7 returning to G = 9 after the first clip; the stereo part (RH003):
#      whole sessions in options A and B, a session of T1 and T8 only, the same
#      through a chain like the board session's, and four mutants.
#
#   python3 analyze_lab_recording.py LOG.json REC.wav [--option A|B] [--expected E.json] [--takes T1,T8] [--out DIR]
#   python3 analyze_lab_recording.py --selftest [--cases all|base|stereo] [--out DIR]
# License: MIT (Layer 3 tooling; not part of the WPMS design).
# ----------------------------------------------------------------------------
# REVISION HISTORY(RH)
# 001 2026-12-18       Claude Code   Add : First version (LAB_BOARD_PLAN_2026-12-16 §5 B0).
# 002 2026-12-23       Claude Code   Chg : LAB_B2_BRIEF_2026-12-22 §3, before the WAV: a T6 hold ends at the next
#                                          GO on its block; T7's "CLIP 0 while the indicator < 0 dBFS" judges only
#                                          the reads before the replay's first clip; T2, T5, T8 envelopes for the
#                                          right channel too, and T1's right/left gain and delay. Self-test: two
#                                          cases more (an intermediate setting after a hold; G back to 9 after a
#                                          clip). No tolerance and no expected value changed.
# 003 2026-12-23       Claude Code   Add : the stereo part of T8 (LAB_B2_ADDENDUM_T8_STEREO_2026-12-22 §3), before
#                                          its recording; --takes for a session of some takes only; self-test: the
#                                          stereo cases, --cases. The alignment repeats until it
#                                          has converged (was: two passes, enough for every session so far); with
#                                          --takes, an anchor counts by the sharpness of its lag and the fit starts
#                                          from the anchors that agree on a line; T1's
#                                          right-left delay within half a period of its tone. No older tolerance or expected value changed.
# 004 2026-12-24       Claude          Chg : T1 judged with its own delay (reports/lab_board.md D6, O1): the phase of
#                                          the in-band product over T1's first 10 s, against the session's
#                                          straight line, taken out before the carrier and the nulls (T1 only;
#                                          T1_LOCAL). Self-test (--cases drift): a session whose recorder clock
#                                          drifts beyond a straight line, judged at its tolerance, and the same
#                                          without T1's delay, which must fail T1. No tolerance or expected value
#                                          changed.
# ============================================================================
import argparse, copy, glob, json, math, os, sys, time, wave

import numpy as np

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lab_render as R                   # noqa: E402
import lab_expected as XP                # noqa: E402
FS = R.FS
M32 = R.M32
FRAME = 480                              # 10 ms
PRESETS = os.path.join(HERE, "presets")
KEYS = [i for i in range(16) if i not in (R.S_PH0, R.S_PHD1, R.S_PHD2, 13, 14)]   # the slots that stay put
A_CLIP, A_REJECT0 = 0x016, 0x030
ALL_TAKES = ("T1", "T2", "T3", "T4", "T5", "T6", "T7", "T8")
# the stereo part of T8 (addendum §2, §3.3, §3.5)
ST_W, ST_HOP, ST_TAIL = FS // 5, FS // 10, 20 * FS        # 0.2 s windows, 0.1 s hop, to 20 s after step 5
ST_FLOOR_DB = -50.0                                       # windows with a quieter replay are skipped
ST_TOL = {"B": 0.15, "A": 0.02}                           # largest |rho_rec - rho_replay|
# Which channel is which, by the envelopes from step 5. Filed before the recording (tolerance_study.log in
# 04_Verification_Evidence/host_lab/2026-12-23_t8_stereo/): a chain cut at 20 kHz gives 0.930 or more, channels
# exchanged 0.08 or less, a +18 LSB chirp 0.49 or less. T8's own envelope rows keep the plan's tolerance.
ST_ENV = {"B": 0.7, "A": 0.99}
ST_E3 = 0.1                                               # |rho| in 2 s windows, from 2 s after step 5


# ============================================================================
# Signals
# ============================================================================
def read_wav(path):
    """(L, R) as int32 at full scale 2^(bits-1), fs, bits."""
    w = wave.open(path, "rb")
    ch, sw, fs, n = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
    raw = w.readframes(n)
    w.close()
    if sw == 2:
        x = np.frombuffer(raw, "<i2").astype(np.int32)
    elif sw == 3:
        b = np.frombuffer(raw, np.uint8).reshape(-1, 3).astype(np.int32)
        x = b[:, 0] | b[:, 1] << 8 | b[:, 2] << 16
        x = np.where(x >= 1 << 23, x - (1 << 24), x)
    elif sw == 4:
        x = np.frombuffer(raw, "<i4").astype(np.int32)
    else:
        raise SystemExit(f"{path}: {8 * sw}-bit samples are not supported")
    x = x.reshape(-1, ch)
    return x[:, 0], x[:, 1 if ch > 1 else 0], fs, 8 * sw


def good_size(n):
    best = 1 << max(int(math.ceil(math.log2(max(n, 2)))), 1)
    p5 = 1
    while p5 < best:
        p35 = p5
        while p35 < best:
            p = p35
            while p < n:
                p *= 2
            best = min(best, p)
            p35 *= 3
        p5 *= 5
    return best


def analytic_band(x, lo, hi, edge=2.0):
    """The analytic signal of x band-limited to [lo, hi] Hz (raised-cosine edges of `edge` Hz outside)."""
    n = len(x)
    N = good_size(n)
    Z = np.fft.rfft(np.asarray(x, float), N)
    f = np.arange(len(Z)) * FS / N
    w = np.zeros(len(Z))
    w[(f >= lo) & (f <= hi)] = 1.0
    for a, b, up in ((lo - edge, lo, True), (hi, hi + edge, False)):
        m = (f > a) & (f < b)
        u = (f[m] - a) / (b - a)
        w[m] = 0.5 - 0.5 * np.cos(np.pi * (u if up else 1 - u))
    S = np.zeros(N, complex)
    S[:len(Z)] = 2 * Z * w
    return np.fft.ifft(S)[:n]


def frames_rms(x, F=FRAME):
    k = len(x) // F
    y = np.asarray(x[:k * F], float).reshape(k, F)
    return np.sqrt(np.mean(y * y, axis=1))


def db(x):
    return 20 * math.log10(max(float(x), 1e-12))


def xcorr_lag(seg, tmpl, max_lag):
    """Lag l (fractional) maximizing |sum seg[l + max_lag + k] tmpl[k]|; (lag, normalized peak, sign)."""
    W = len(tmpl)
    N = good_size(len(seg) + W)
    c = np.fft.irfft(np.fft.rfft(seg, N) * np.conj(np.fft.rfft(tmpl, N)), N)[:2 * max_lag + 1]
    j = int(np.argmax(np.abs(c)))
    sgn = 1.0 if c[j] >= 0 else -1.0
    frac = 0.0
    if 0 < j < len(c) - 1:
        y0, y1, y2 = sgn * c[j - 1], sgn * c[j], sgn * c[j + 1]
        den = y0 - 2 * y1 + y2
        if den < 0:
            frac = 0.5 * (y0 - y2) / den
    e_t = math.sqrt(float(np.dot(tmpl, tmpl)))
    s = seg[j:j + W]
    e_s = math.sqrt(float(np.dot(s, s))) if len(s) == W else 0.0
    rho = abs(float(c[j])) / (e_t * e_s) if e_t > 0 and e_s > 0 else 0.0
    return j - max_lag + frac, rho, sgn


def robust_line(x, y, w=None, iters=8, floor=0.5):
    """y = a + b x, trimmed least squares (drops points far from the line: cycle slips)."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    w = np.ones(len(x)) if w is None else np.asarray(w, float)
    keep = np.ones(len(x), bool)
    x0 = float(np.mean(x))
    for _ in range(iters):
        b, a = np.polyfit(x[keep] - x0, y[keep], 1, w=np.sqrt(w[keep]))
        res = y - (a + b * (x - x0))
        thr = max(5 * float(np.median(np.abs(res[keep]))), floor)
        k2 = np.abs(res) <= thr
        if k2.sum() < max(3, len(x) // 3) or np.array_equal(k2, keep):
            break
        keep = k2
    res = y - (a + b * (x - x0))
    return a - b * x0, b, keep, float(np.sqrt(np.mean(res[keep] ** 2)))


def consensus(x, y, w, tol=2.0, ppm=300.0):
    """The points on the line through two of them (slope 1 +- ppm) that has the most weight within +-tol: the
    start of the fit where many anchors may be false (few anchors, a changed recording). A mask."""
    best, mask = -1.0, np.ones(len(x), bool)
    for i in range(len(x)):
        for j in range(i + 1, len(x)):
            b = (y[j] - y[i]) / (x[j] - x[i])
            if abs(b - 1) > ppm * 1e-6:
                continue
            m = np.abs(y - y[i] - b * (x - x[i])) <= tol
            if float(np.sum(w[m])) > best:
                best, mask = float(np.sum(w[m])), m
    return mask


T1_LOCAL = True                          # T1 judged in phase with its own delay (RH004); False: as in RH003


def warp(x, kn, v, chunk=1 << 20):
    """y[m] = x(m + d(m)), d piecewise linear through (kn, v): 8-point Lagrange interpolation (RH004)."""
    y = np.empty(len(x))
    taps = np.arange(-3, 5)
    for c0 in range(0, len(x), chunk):
        m = np.arange(c0, min(c0 + chunk, len(x)))
        p = m + np.interp(m, kn, v)
        i = np.floor(p).astype(np.int64)
        f = p - i
        acc = np.zeros(len(m))
        for t in taps:
            wt = np.ones(len(m))
            for u in taps:
                if u != t:
                    wt *= (f - u) / (t - u)
            acc += wt * x[np.clip(i + t, 0, len(x) - 1)]
        y[c0:c0 + len(m)] = acc
    return y


def peak_refine(env, k_guess, search, half):
    """The peak of env near k_guess (+- search samples), refined by a parabola on log(env) (+- half)."""
    lo, hi = max(int(k_guess - search), half), min(int(k_guess + search), len(env) - half - 1)
    if hi <= lo:
        return None
    k = lo + int(np.argmax(env[lo:hi]))
    kk = np.arange(k - half, k + half + 1)
    y = np.log(np.maximum(env[kk], 1e-30))
    c2, c1, _ = np.polyfit((kk - k) / half, y, 2)
    if c2 >= 0:
        return float(k)
    return k - 0.5 * c1 / c2 * half


# ============================================================================
# The log: takes, status reads
# ============================================================================
def load_preset(name):
    return json.load(open(os.path.join(PRESETS, name + ".json")))


def preset_sig(p):
    return dict(sweep=sorted(int(x) for x in p["sweep"]),
                slots={int(b["b"]): [R.s32(int(x)) for x in b["slots"]] for b in p["blocks"]
                       if int(b["b"]) in p["sweep"]})


def _states(tl):
    """(n, play, st) after each landing: st[b] the slots as landed (not advanced)."""
    st, rt, play = [None] * 8, [3] * 8, []
    out = []
    for L in tl.landings:
        st, rt, play = R.Timeline._land(L, st, rt, play)
        out.append((L, list(play), [None if x is None else list(x) for x in st]))
    return out


def _match(play, st, sig):
    if sorted(play) != sig["sweep"]:
        return False
    return all(st[b] is not None and all(st[b][i] == sig["slots"][b][i] for i in KEYS) for b in sig["sweep"])


def find_takes(tl, E, takes=ALL_TAKES):
    """Take starts (board sweeps) from the landings, in the session sheet's order; missing ones listed.
    takes: the takes the session has (RH003); the others are not looked for."""
    S = _states(tl)
    sig2 = preset_sig(load_preset("lab_t2_scale_g9"))
    sig3 = preset_sig(load_preset("lab_t3_single"))
    sig4 = preset_sig(load_preset("lab_t4_pair"))
    sig5 = preset_sig(load_preset("chirp_bloom"))
    schr = [R.s32(x) for x in E["takes"]["T3"]["slots_schroeder"]]
    holds = [[R.s32(x) for x in h["slots"]] for h in E["takes"]["T6"]["holds"]]
    T, missing = {}, []
    if not tl.landings or "origin" not in tl.landings[0].note:
        missing.append("T1")
        return T, missing, S
    T["T1"] = tl.landings[0].n
    pos = 0

    def first(pred, frm):
        was = False
        for k in range(frm, len(S)):
            L, play, st = S[k]
            now = pred(L, play, st)
            if now and not was:
                return k
            was = now
        return None

    def take(name, sig, frm):
        if name not in takes:
            return frm - 1                    # the caller's next search starts where this one would have
        k = first(lambda L, play, st: _match(play, st, sig), frm)
        if k is None:
            missing.append(name)
            return frm
        T[name] = S[k][0].n
        return k

    pos = take("T2", sig2, 1)
    pos = take("T3", sig3, pos + 1)
    if "T3" in T:
        k = first(lambda L, play, st: 0 in L.blocks and L.blocks[0][0] == R.FULL and st[0] is not None and
                  all(st[0][i] == schr[i] for i in range(16) if i not in (13, 14)), pos)
        if k is None:
            missing.append("T3 Schroeder seed")
        else:
            T["T3_seed"] = S[k][0].n
            pos = k
    pos = take("T4", sig4, pos + 1)
    pos = take("T5", sig5, pos + 1)
    pos = take("T6", sig3, pos + 1)
    if "T6" in T:
        for h, hs in enumerate(holds):
            k = first(lambda L, play, st: st[0] is not None and all(st[0][i] == hs[i] for i in KEYS), pos + 1)
            if k is None:
                missing.append(f"T6 hold {h}")
                break
            T[f"T6_{h}"] = S[k][0].n
            pos = k
    pos = take("T7", sig2, pos + 1)
    if "T8" not in takes:
        pass
    elif "T7" in T or "T7" not in takes:
        k = next((j for j in range(pos + 1, len(S))), None)
        if k is None:
            missing.append("T8")
        else:
            T["T8"] = S[k][0].n
    else:
        missing.append("T8")
    return T, missing, S


def find_stereo(tl):
    """The passes of T8's stereo part (addendum §1): [dict(n4, n5, n_next, lsb, n1)] in board sweeps. n4: the
    sweep word becomes [0, 1] with block 0 on L only, block 1 on R only, all their slots equal (step 4); n5: the
    next landing that changes block 1's OMD2, by lsb (step 5; None if there is none before the sweep changes);
    n1: block 2 alone on both channels before it (step 1; None if absent); n_next: the next landing on block
    0, 1 or the sweep after n5."""
    st, rt, play, S = [None] * 8, [3] * 8, [], []
    for L in tl.landings:
        st, rt, play = R.Timeline._land(L, st, rt, play)
        S.append((L, list(play), [None if x is None else list(x) for x in st], list(rt)))
    out, was = [], False
    for i, (L, play, st, rt) in enumerate(S):
        now = play == [0, 1] and rt[0] == 1 and rt[1] == 2 and st[0] is not None and st[0] == st[1]
        if now and not was and L.sweep is not None:
            d = dict(n4=L.n, n5=None, n_next=None, lsb=None, n1=None)
            for L0, p0, _, r0 in reversed(S[:i]):
                if p0 != [2] or r0[2] != 3:
                    break
                d["n1"] = L0.n
            for L2, p2, s2, _ in S[i + 1:]:
                touched = L2.sweep is not None or 0 in L2.blocks or 1 in L2.blocks
                if d["n5"] is None:
                    if p2 != [0, 1]:
                        break
                    if 1 in L2.blocks and s2[1][R.S_OMD2] != st[1][R.S_OMD2]:
                        d["n5"], d["lsb"] = L2.n, R.s32(s2[1][R.S_OMD2] - st[1][R.S_OMD2])
                elif touched:
                    d["n_next"] = L2.n
                    break
            out.append(d)
        was = now
    return out


def rho0(x, y):
    """The zero-lag correlation of two windows."""
    e = float(np.dot(x, x)) * float(np.dot(y, y))
    return float(np.dot(x, y)) / math.sqrt(e) if e > 0 else 0.0


def notch_shift(x, lines_hz, delay=0.0, half=1.5):
    """x without its bins within +-half Hz of lines_hz, advanced by `delay` samples."""
    N = good_size(len(x))
    Z = np.fft.rfft(np.asarray(x, float), N)
    f = np.arange(len(Z)) * FS / N
    for f0 in lines_hz:
        Z[np.abs(f - f0) <= half] = 0
    if delay:
        Z *= np.exp(2j * np.pi * f * delay / FS)
    return np.fft.irfft(Z, N)[:len(x)]


def log_reads(doc, fit, addr):
    """[(n, value)] of the log's status reads of addr, n from the host time (the log's clock fit)."""
    out = []
    for s, t, r in zip(doc["steps"], doc.get("t_us") or [], doc.get("replies") or []):
        if s[0] == "Q" and s[1] == addr and r and r[0] == "OK":
            out.append((fit[0] * t + fit[1], r[1] & 0xFFFFFFFF))
    return out


def play_start(tl, b, n_seed):
    """The first sweep >= n_seed in which block b plays."""
    play = []
    for L in tl.landings:
        if L.n > n_seed:
            break
        if L.sweep is not None:
            play = R.sweep_list(L.sweep)
    if b in play:
        return n_seed
    for L in tl.landings:
        if L.n > n_seed and L.sweep is not None and b in R.sweep_list(L.sweep):
            return L.n
    return None


def next_go_on(tl, b, n_after):
    """The first landing after n_after that writes block b (None if none)."""
    for L in tl.landings:
        if L.n > n_after and b in L.blocks:
            return L.n
    return None


def last_seed(tl, b, n_before):
    n = None
    for L in tl.landings:
        if L.n > n_before:
            break
        if b in L.blocks and L.blocks[b][0] & R.FULL == R.FULL:
            n = L.n
    return n


# ============================================================================
# The analysis
# ============================================================================
class Row:
    def __init__(self, take, feature, expected, measured, tol=None, kind="abs", unit="", note=""):
        self.take, self.feature, self.expected, self.measured = take, feature, expected, measured
        self.tol, self.kind, self.unit, self.note = tol, kind, unit, note

    def err(self):
        if self.measured is None or self.expected is None:
            return None
        if self.kind in ("abs", "bound"):
            return abs(self.measured - self.expected)
        if self.kind == "rel%":
            return abs(self.measured / self.expected - 1) * 100
        if self.kind == "min":            # a correlation: the shortfall from 1
            return 1 - self.measured
        if self.kind == "exact":
            return 0 if self.measured == self.expected else 1
        return None

    def ok(self, scale=1.0):
        if self.kind == "info":
            return True
        e = self.err()
        if e is None:
            return False
        if self.kind == "min":
            return e <= (1 - self.tol) * scale
        if self.kind == "exact":
            return e == 0
        if self.kind == "bound":             # a bound on the signal itself: the replay is not at 0 either
            return e <= self.tol
        return e <= self.tol * scale

    def as_dict(self, scale=1.0):
        return dict(take=self.take, feature=self.feature, expected=self.expected, measured=self.measured,
                    tol=self.tol, kind=self.kind, unit=self.unit, err=self.err(), ok=self.ok(scale), note=self.note)


def analyze(doc, XL, XR, option="B", E=None, bits=24, verbose=True, g_dip=R.G_DIP_DEFAULT,
            takes=ALL_TAKES):
    """XL, XR: the recording (int arrays, full scale 2^(bits-1)). Returns the result dict."""
    t_start = time.time()
    E = E or XP.compute()[0]
    oi = 1 if option == "A" else 0
    TOL = {k: v[oi] for k, v in E["tolerances_B_A"].items()}
    log = (lambda *a: print(*a, flush=True)) if verbose else (lambda *a: None)
    rows, notes = [], []
    tl = R.Timeline.from_log(doc, g_dip=g_dip)
    fit = tl.info["fit"]
    if tl.problems:
        notes.append("timeline: " + "; ".join(tl.problems[:5]))
    X = XL.astype(float) / 2 ** (bits - 1)
    Xr = XR.astype(float) / 2 ** (bits - 1)
    T, missing, _ = find_takes(tl, E, takes)
    for m in missing:
        rows.append(Row(m.split()[0], f"{m}: found in the log", "present", "missing", kind="exact"))
    n_end = int(fit[0] * doc["t_us"][-1] + fit[1])
    n_T1 = T.get("T1", tl.n_start)
    log("  takes: " + ", ".join(f"{k} {(v - n_T1) / FS:.2f} s" for k, v in T.items()) +
        (f"; missing {missing}" if missing else ""))

    # ---- 1. replay on the board's grid, coarse and fine alignment -------------------------------------
    n_a = n_T1 - FS
    n_b = n_end + 2 * FS
    P1L, P1R = R.render_float(tl, n_a, 1.0, n_b - n_a, dtype=np.float32)
    eX, eP = frames_rms(X), frames_rms(P1L)
    N = good_size(len(eX) + len(eP))
    c = np.fft.irfft(np.fft.rfft(eX, N) * np.conj(np.fft.rfft(eP, N)), N)
    lags = np.where(np.arange(N) < N // 2, np.arange(N), np.arange(N) - N)
    ok_l = (lags > -len(eP)) & (lags < len(eX))
    l0 = int(lags[ok_l][np.argmax(c[ok_l])])
    # an anchor's lag is as sharp as its band is wide. In a session of some takes only, T1's anchor (a 1 kHz tone,
    # pulled up to 2 samples by a comb line at 1000 Hz) stands alone, far from the others, and would tilt the
    # line: there each anchor counts by its mean square slope (RH003). A whole session is fitted as before.
    partial = set(takes) != set(ALL_TAKES)
    sharp = (lambda x: float(np.mean(np.diff(x) ** 2) / np.mean(x * x))) if partial else (lambda x: 1.0)
    W, step, S1 = FS // 2, int(2.5 * FS), 1400
    pts = []
    for k0 in range(0, len(P1L) - W, step):
        tm = P1L[k0:k0 + W].astype(float)
        if np.sqrt(np.mean(tm * tm)) < 10 ** (-55 / 20):
            continue
        m0 = k0 + l0 * FRAME
        if m0 - S1 < 0 or m0 + W + S1 > len(X):
            continue
        lag, rho, sgn = xcorr_lag(X[m0 - S1:m0 + W + S1], tm, S1)
        if rho > 0.3:
            pts.append((n_a + k0, m0 + lag, rho * sharp(tm), sgn))
    if len(pts) < 5:
        raise RuntimeError(f"alignment: only {len(pts)} anchors")
    pts = np.array(pts)
    pol = 1.0 if np.sum(pts[:, 2] * pts[:, 3]) >= 0 else -1.0
    if partial:
        pts = pts[consensus(pts[:, 0], pts[:, 1], pts[:, 2])]
    a, b, keep, rms1 = robust_line(pts[:, 0], pts[:, 1], pts[:, 2], floor=2.0)
    log(f"  coarse: {len(pts)} anchors, {keep.sum()} kept, rms {rms1:.2f} samples, {(b - 1) * 1e6:+.2f} ppm")
    X *= pol
    Xr *= pol
    # then the replay at the recorder's instants; residual lags at the anchors, until the correction is
    # nothing (a long session needs two passes; one of T1 and T8 only has few anchors and needs more: RH003)
    for it in range(8):
        P2, P2R = R.render_float(tl, (0 - a) / b, 1.0 / b, len(X), dtype=np.float32)
        S2 = 24
        q = []
        for k0 in range(S2, len(X) - W - S2, step):
            tm = P2[k0:k0 + W].astype(float)
            if np.sqrt(np.mean(tm * tm)) < 10 ** (-55 / 20):
                continue
            lag, rho, sgn = xcorr_lag(X[k0 - S2:k0 + W + S2], tm, S2)
            if rho > 0.5 and sgn > 0:
                q.append((k0, lag, rho * sharp(tm)))
        if len(q) < 3:
            raise RuntimeError(f"alignment: only {len(q)} anchors match the replay of the log (pass {it + 1})")
        q = np.array(q)
        da, db_, keep2, rms2 = robust_line(q[:, 0], q[:, 1], q[:, 2], floor=0.3)
        # m = a + b n + da + db m  ->  m (1 - db) = a + da + b n
        a, b = (a + da) / (1 - db_), b / (1 - db_)
        log(f"  fine {it + 1}: {len(q)} anchors, {keep2.sum()} kept, residual rms {rms2:.3f} samples; "
            f"correction {da:+.3f} + {db_ * 1e6:+.4f} ppm")
        if abs(da) < 0.05 and abs(db_) * len(X) < 0.05:
            break
    else:
        notes.append(f"alignment: not converged, last correction {da:+.3f} samples {db_ * 1e6:+.4f} ppm")
    if option == "A":
        if abs(b - 1) > 1e-6:
            notes.append(f"option A: the capture's clock is {(b - 1) * 1e6:+.3f} ppm from the board's (expected 0)")
        a, b = float(round(a)), 1.0
        P2, P2R = R.render_float(tl, -a, 1.0, len(X), dtype=np.float32)
    m_of = lambda n: a + b * n
    n_of = lambda m: (m - a) / b
    strong = np.abs(P2) > 1e-3
    gain = float(np.dot(X[strong], P2[strong]) / np.dot(P2[strong].astype(float), P2[strong]))
    strong_r = np.abs(P2R) > 1e-3
    gain_r = float(np.dot(Xr[strong_r], P2R[strong_r]) / np.dot(P2R[strong_r].astype(float), P2R[strong_r])) \
        if strong_r.any() else 0.0
    align = dict(offset_samples=a + b * n_T1, ppm=(b - 1) * 1e6, a=a, b=b, polarity=int(pol), gain_db=db(gain),
                 gain_right_db=db(gain_r),
                 anchors=int(keep2.sum()), residual_rms_samples=rms2, take_onset_T1_sample=m_of(n_T1))
    log(f"  alignment: T1 onset at recorder sample {m_of(n_T1):.2f}, clock {(b - 1) * 1e6:+.3f} ppm, "
        f"gain {db(gain):+.2f} dB, polarity {'+' if pol > 0 else '-'}")

    ends = sorted([(v, k) for k, v in T.items() if k in ("T1", "T2", "T3", "T4", "T5", "T6", "T7", "T8")])
    span = {}
    for i, (v, k) in enumerate(ends):
        span[k] = (v, ends[i + 1][0] if i + 1 < len(ends) else n_end)

    def seg_m(n0, n1):
        return max(int(math.ceil(m_of(n0))), 0), min(int(math.floor(m_of(n1))), len(X))

    # ---- T0: the floor ---------------------------------------------------------------------------------
    m_T1 = int(m_of(n_T1))
    cal = dict(delay=0.0, gain=1.0, measured=False)        # right against left, from T1 (RH003)
    f_comb = []                                            # the 250 Hz comb's lines, where T0 shows them
    e0 = frames_rms(X[:max(m_T1 - FS // 2, 0)])
    floor_pow, floor_pow_r, comb = 0.0, 0.0, []
    T0 = {}
    if len(e0) >= 100:
        Wf = min(500, len(e0))
        cs = np.convolve(e0 ** 2, np.ones(Wf) / Wf, "valid")
        j0 = int(np.argmin(cs))
        f0, f1 = j0 * FRAME, (j0 + Wf) * FRAME
        x0 = X[f0:f1]
        floor_pow = float(np.mean(x0 * x0))
        floor_pow_r = float(np.mean(Xr[f0:f1] ** 2))
        T0 = dict(start_s=f0 / FS, length_s=(f1 - f0) / FS, rms_dbfs=db(math.sqrt(floor_pow)),
                  zero=bool(np.all(XL[f0:f1] == 0) and np.all(XR[f0:f1] == 0)))
        comb = comb_lines(x0, f0)
        f_comb = sorted({round(c_[0] / 250) * 250.0 for c_ in comb + comb_lines(Xr[f0:f1], f0)
                         if c_[0] > 125 and abs(c_[0] - round(c_[0] / 250) * 250.0) < 0.5})
        T0["lines"] = [dict(f_hz=round(c_[0], 4), dbfs=round(db(c_[1]), 1)) for c_ in comb[:25]]
        rows.append(Row("T0", "floor RMS (recorder dBFS)", None, T0["rms_dbfs"], kind="info", unit="dBFS",
                        note=f"quietest {T0['length_s']:.1f} s before T1; {len(comb)} lines"))
        if option == "A":
            rows.append(Row("T0", "WPMS output exactly 0 (C4-D6)", True, T0["zero"], kind="exact"))
    else:
        notes.append("T0: the recording starts less than 1.5 s before T1; no floor")

    def env_row(take, key, n0, n1):
        """Both channels, each with its own gain and floor; the right with the left's tolerance (RH002)."""
        m0, m1 = seg_m(n0, n1)
        out = []
        for name, x, p, g, fp in (("", X, P2, gain, floor_pow), (", right", Xr, P2R, gain_r, floor_pow_r)):
            ex, ep = frames_rms(x[m0:m1]), frames_rms(p[m0:m1])
            model = np.sqrt(g * g * ep * ep + fp)
            r = float(np.corrcoef(ex, model)[0, 1])
            rows.append(Row(take, f"envelope correlation{name} (10 ms RMS)", 1.0, r, TOL[key], "min"))
            out.append(r)
        return out

    # ---- T1 ------------------------------------------------------------------------------------------
    e1 = E["takes"]["T1"]
    if "T1" in T:
        n0 = n_T1
        lo, hi = e1["bin0_hz"] / b, (e1["bin0_hz"] + (e1["N"] - 1) * e1["df_hz"]) / b
        # the chain's lines near the band (the comb's 1000 Hz is 0.06 Hz above the band's top bin), measured
        # in the residual of the recording against the replay over T1's first 12 s, and taken out
        mm0, mm1 = seg_m(n0, n0 + 12 * FS)
        ps = P2[mm0:mm1].astype(float)
        tt = np.arange(mm0, mm1) / FS
        m0, m1 = mm0 + int(0.01 * FS * b), mm0 + int(10 * FS * b)
        # T1's own delay (RH004; reports/lab_board.md D6, O1): the session's straight line can leave T1, at the
        # start, out of phase with the replay (2026-12-22: 10.24 samples, -77 deg), and both estimators below
        # need the two in phase. The delay is the phase of the in-band product over the first 10 s (the main
        # lobe weighs most), within half a period of the carrier of the line's; the recording is read that
        # much later for T1 only. Repeated with the lines taken out, until it no longer moves.
        d_t1 = 0.0
        pad = 16
        xpad = X[max(mm0 - pad, 0):mm1 + pad]
        o_pad = mm0 - max(mm0 - pad, 0)
        zp = analytic_band(ps, lo - 0.3, hi + 0.3, 0.6)[m0 - mm0:m1 - mm0]

        def t1_band(d):
            """T1's recording read d samples later; the chain's lines near the band taken out; the band."""
            x_raw = (warp(xpad, np.array([0.0, float(len(xpad))]), np.array([d, d]))
                     if d else xpad)[o_pad:o_pad + (mm1 - mm0)]
            xs, lines = x_raw, []
            for _ in range(4):               # the gain and the lines, alternately (each biases the other)
                g_t1 = float(np.dot(xs, ps) / np.dot(ps, ps))
                lines = [c_ for c_ in comb_lines(x_raw - g_t1 * ps, mm0) if lo - 85 < c_[0] < hi + 85]
                xs = x_raw.copy()
                for f, amp, ph, t_ref in lines:
                    xs -= amp * np.cos(2 * np.pi * f * (tt - t_ref) + ph)
            # recording and replay through the same narrow band: the band's ringing (the main lobe's onset rings
            # into the weak sidelobes) is common to both and cancels where they are compared
            return x_raw, xs, lines, analytic_band(xs, lo - 0.3, hi + 0.3, 0.6)[m0 - mm0:m1 - mm0]

        for it_d in range(6 if T1_LOCAL else 1):
            x_raw, xs, lines, zx = t1_band(d_t1)
            if not T1_LOCAL:
                break
            dd_ = -float(np.angle(np.sum(zx * np.conj(zp)))) / (2 * np.pi * e1["carrier_hz"] / b) * FS
            d_t1 += dd_
            if abs(dd_) < 0.005:
                break
        align["T1_local_delay_samples"] = d_t1
        # carrier: the phase slope of zx conj(zp), by lag products (tau = 2 s)
        qd = (zx * np.conj(zp))[::48]
        tau = 2 * FS // 48
        acc = np.sum(qd[tau:] * np.conj(qd[:-tau]))
        dfr = float(np.angle(acc)) / (2 * np.pi * tau * 48 / FS)
        fc_rec = e1["carrier_hz"] / b + dfr
        fc = fc_rec * b
        rows.append(Row("T1", "carrier (Hz, board time)", e1["carrier_hz"], fc, TOL["T1 carrier Hz"], unit="Hz",
                        note=f"recorder time {fc_rec:.5f} Hz -> clock {(e1['carrier_hz'] / fc_rec - 1) * 1e6:+.2f} ppm "
                             f"(session fit {(b - 1) * 1e6:+.2f} ppm); T1's own delay {d_t1:+.3f} samples "
                             f"against the session's line, taken out (RH004)"))
        # nulls: zero crossings of the demodulated, de-rotated envelope (D(t) changes sign at each null), the
        # recording's against the replay's; the spacing is the replay's plus the drift between them
        t = np.arange(m0, m1)[::48] / FS
        rot = np.exp(-2j * np.pi * fc_rec * t)
        bx, bp = zx[::48] * rot, zp[::48] * rot
        th = 0.5 * np.angle(np.sum(bp * bp))
        yx, yp = np.real(bx * np.exp(-1j * th)), np.real(bp * np.exp(-1j * th))
        g1 = float(np.dot(yx, yp) / np.dot(yp, yp))
        sig_r = float(np.sqrt(np.mean((yx - g1 * yp) ** 2)))

        def crossings(y):
            i = np.nonzero(np.sign(y[1:]) != np.sign(y[:-1]))[0]
            tz = t[i] + (t[i + 1] - t[i]) * y[i] / (y[i] - y[i + 1])
            return tz, np.abs(y[i + 1] - y[i]) / (t[i + 1] - t[i])

        tp, slp = crossings(yp)
        tx, _ = crossings(yx)
        sp_exp = e1["null_spacing_ms"] / 1e3 / b
        kk, dd, sg = [], [], []
        for z, sl in zip(tp, slp):
            if not len(tx):
                break
            j = int(np.argmin(np.abs(tx - z)))
            sig = sig_r / max(abs(g1) * sl, 1e-30)
            if abs(tx[j] - z) < sp_exp / 3 and sig < 0.5e-3:
                kk.append(round((z - tp[0]) / sp_exp))
                dd.append(tx[j] - z)
                sg.append(sig)
        if len(kk) >= 3:
            kk, dd, sg = np.array(kk, float), np.array(dd), np.array(sg)
            keep = np.ones(len(kk), bool)
            for _ in range(5):
                Wt = 1 / sg[keep] ** 2
                A_ = np.vstack([np.ones(keep.sum()), kk[keep]]).T
                cov = np.linalg.inv(A_.T @ (A_ * Wt[:, None]))
                c0, d1 = cov @ (A_.T @ (Wt * dd[keep]))
                k2 = np.abs(dd - c0 - d1 * kk) <= 4 * sg + 1e-6
                if np.array_equal(k2, keep) or k2.sum() < 3:
                    break
                keep = k2
            spacing = e1["null_spacing_ms"] + d1 * b * 1e3
            note = (f"{len(lines)} chain line(s) near the band taken out; "
                    f"{int(keep.sum())} nulls in the first 10 s against the replay's; drift {d1 * 1e6:+.2f} "
                    f"+- {math.sqrt(cov[1, 1]) * 1e6:.2f} us per null; offset {c0 * 1e6:+.0f} us")
        else:
            spacing, note = None, f"{len(kk)} usable nulls"
        rows.append(Row("T1", "envelope null spacing (ms, board time)", e1["null_spacing_ms"], spacing,
                        TOL["T1 null spacing ms"], unit="ms", note=note))
        rows.append(Row("T1", "main lobe period (s)", e1["lobe_period_s"], None, kind="info",
                        note="shown, not measured in 60 s"))
        # the right channel against the left, where L = R (the test origin routes block 0 to both)
        cm0, cm1 = seg_m(n0 + int(0.5 * FS), n0 + 10 * FS)
        # T1 is a tone near 998 Hz, its correlation repeats every 48.1 samples: the peak nearest zero is meant
        Sd = 20                              # (RH003; was 96)
        if cm0 - Sd >= 0 and cm1 + Sd <= len(Xr):
            lag_rl, rho_rl, sg_rl = xcorr_lag(Xr[cm0 - Sd:cm1 + Sd], X[cm0:cm1], Sd)
            pl = P2[cm0:cm1].astype(float)
            pr_ = P2R[cm0:cm1].astype(float)
            gl1 = float(np.dot(X[cm0:cm1], pl) / np.dot(pl, pl))
            gr1 = float(np.dot(Xr[cm0:cm1], pr_) / np.dot(pr_, pr_))
            rows.append(Row("T1", "right / left gain (dB)", None, db(abs(gr1)) - db(abs(gl1)), kind="info", unit="dB",
                            note=f"each against the replay over T1's 0.5 ... 10 s; session gains L {db(gain):+.2f}, "
                                 f"R {db(gain_r):+.2f} dB"))
            cal = dict(delay=lag_rl, gain=abs(gr1) / abs(gl1), measured=True)
            rows.append(Row("T1", "right - left delay (samples)", None, lag_rl, kind="info", unit="samples",
                            note=f"{lag_rl / FS * 1e6:+.2f} us; correlation {rho_rl:.4f}, polarity "
                                 f"{'+' if sg_rl > 0 else '-'}"))

    # ---- band peaks (T2, T4) -----------------------------------------------------------------------------
    def band_peaks(n0, n1, band, period_s, skip_s=0.25):
        """Lobe peaks (board s) in the recording and the replay, band-filtered, in [n0, n1)."""
        m0, m1 = seg_m(n0, n1)
        pad = FS
        mm0, mm1 = max(m0 - pad, 0), min(m1 + pad, len(X))
        lo, hi = band[0] / b - 1.0, band[1] / b + 1.0
        ex = np.abs(analytic_band(X[mm0:mm1], lo, hi, 3.0)) ** 2
        ep = np.abs(analytic_band(P2[mm0:mm1].astype(float), lo, hi, 3.0)) ** 2
        Ps = period_s * FS * b
        a0, a1 = m0 - mm0 + int(skip_s * FS), m1 - mm0 - int(0.1 * FS)
        out = []
        if a1 <= a0:
            return out
        top = float(ep[a0:a1].max())
        half, w3 = int(0.012 * FS), int(0.3 * FS)
        k = a0
        while k < a1:
            j = k + int(np.argmax(ep[k:min(k + int(Ps), a1)]))
            lo_, hi_ = max(j - w3, a0), min(j + w3, a1)
            if a0 + half < j < a1 - half and ep[j] >= ep[lo_:hi_].max() and ep[j] >= 0.1 * top:
                kp = peak_refine(ep, j, int(0.02 * FS), half)
                kx = peak_refine(ex, kp, int(0.25 * FS), half) if kp is not None else None
                if kx is not None:
                    out.append((n_of(mm0 + kx) / FS, n_of(mm0 + kp) / FS))
            k = max(j, k) + int(0.5 * Ps)
        return out

    # ---- T2 ------------------------------------------------------------------------------------------
    if "T2" in T:
        n0, n1 = span["T2"]
        for blk in E["takes"]["T2"]["blocks"]:
            if blk["b"] not in E["takes"]["T2"]["sweep"]:
                continue
            pk = band_peaks(n0, n1, blk["band_hz"], blk["period_s"])
            if len(pk) < 2:
                rows.append(Row("T2", f"block {blk['b']} lobe period (ms)", blk["period_s"] * 1e3, None,
                                TOL["T2 period ms"], unit="ms", note=f"{len(pk)} lobe(s) in the take"))
                continue
            tx = np.array([p[0] for p in pk])
            tp = np.array([p[1] for p in pk])
            kk = np.round((tx - tx[0]) / blk["period_s"])
            per = np.polyfit(kk, tx, 1)[0] if len(pk) > 2 else (tx[-1] - tx[0]) / kk[-1]
            rows.append(Row("T2", f"block {blk['b']} ({blk['f_knob']:.1f} Hz) lobe period (ms)",
                            blk["period_s"] * 1e3, per * 1e3, TOL["T2 period ms"], unit="ms",
                            note=f"{len(pk)} lobes; peak vs replay max {np.max(np.abs(tx - tp)) * 1e3:.3f} ms"))
        env_row("T2", "T2 envelope corr", n0, n1)

    # ---- T3 ------------------------------------------------------------------------------------------
    e3 = E["takes"]["T3"]
    if "T3" in T and "T3_seed" in T:
        lo, hi = e3["band_hz"][0] / b - 5, e3["band_hz"][1] / b + 5
        Pm = e3["period_s"] * FS * b
        res = {}
        for name, n0, n1 in (("zero", T["T3"], T["T3_seed"]), ("schroeder", T["T3_seed"], span["T3"][1])):
            m0, m1 = seg_m(n0 + int(0.3 * FS), n1 - int(0.05 * FS))
            k = int((m1 - m0) // Pm)
            if k < 1:
                res[name] = None
                continue
            mm0, mm1 = max(m0 - FS, 0), min(m1 + FS, len(X))
            xb = np.real(analytic_band(X[mm0:mm1], lo, hi, 4.0))[m0 - mm0:m0 - mm0 + int(round(k * Pm))]
            pk, rms = float(np.max(np.abs(xb))), float(np.sqrt(np.mean(xb * xb)))
            res[name] = dict(periods=k, peak=db(pk), rms=db(rms), crest=db(pk) - db(rms))
        if res.get("zero") and res.get("schroeder"):
            z, s = res["zero"], res["schroeder"]
            rows.append(Row("T3", "RMS change, zero -> Schroeder (dB)", e3["rms_change_db"], s["rms"] - z["rms"],
                            TOL["T3 RMS dB"], unit="dB",
                            note=f"zero {z['periods']} periods, Schroeder {s['periods']} periods"))
            rows.append(Row("T3", "crest factor, zero phases (dB)", e3["zero"]["crest_db"], z["crest"],
                            TOL["T3 crest dB"], unit="dB"))
            rows.append(Row("T3", "crest factor, Schroeder (dB)", e3["schroeder"]["crest_db"], s["crest"],
                            TOL["T3 crest dB"], unit="dB"))
        else:
            rows.append(Row("T3", "RMS and crest", "whole periods", None, kind="exact",
                            note="a part shorter than one period"))

    # ---- T4 ------------------------------------------------------------------------------------------
    e4 = E["takes"]["T4"]
    if "T4" in T:
        n0, n1 = span["T4"]
        per = e4["period_s"]
        Psw = M32 / e4["slots_a"][R.S_OMD1]
        starts = []
        for blk, sl in ((1, e4["slots_a"]), (2, e4["slots_b"])):
            ns = last_seed(tl, blk, n0)
            ps = play_start(tl, blk, ns) if ns is not None else None
            starts.append(None if ps is None else ps + ((-sl[R.S_PHD1]) % M32) / sl[R.S_OMD1])
        exp_off = None
        if None not in starts:
            exp_off = ((starts[1] - starts[0]) % Psw) / FS
        pa = band_peaks(n0, n1, e4["band_a_hz"], per)
        pb = band_peaks(n0, n1, e4["band_b_hz"], per)
        offs, offs_p = [], []
        for tb, tbp in pb:
            prev = [x for x in pa if 0 < tb - x[0] < per]
            if prev:
                offs.append(tb - prev[-1][0])
                offs_p.append(tbp - prev[-1][1])
        meas = float(np.mean(offs)) * 1e3 if offs else None
        rows.append(Row("T4", "B's pulse after A's (ms)", None if exp_off is None else exp_off * 1e3, meas,
                        TOL["T4 offset ms"], unit="ms",
                        note=(f"tau_B - tau_A {e4['offset_s'] * 1e3:.3f} ms + first played sweeps "
                              f"{(exp_off - e4['offset_s']) * 1e3:+.3f} ms (log); " if exp_off is not None else "") +
                             f"{len(offs)} pairs; replay {np.mean(offs_p) * 1e3 if offs_p else float('nan'):.3f} ms"))

    # ---- T5 ------------------------------------------------------------------------------------------
    if "T5" in T:
        env_row("T5", "T5 envelope corr", *span["T5"])

    # ---- T6 ------------------------------------------------------------------------------------------
    e6 = E["takes"]["T6"]
    if "T6" in T:
        hs = [T.get(f"T6_{h}") for h in range(len(e6["holds"]))]
        Pm = e3["period_s"] * FS * b
        for h, hold in enumerate(e6["holds"]):
            if hs[h] is None:
                continue
            n_go = next_go_on(tl, 0, hs[h])         # the hold ends at the next GO on its block (RH002)
            n1 = min(x for x in (n_go, span["T6"][1]) if x is not None)
            m0, m1 = seg_m(hs[h] + int(0.3 * FS), n1 - int(0.05 * FS))
            k = int((m1 - m0) // Pm)
            if k < 1:
                rows.append(Row("T6", f"centroid, {hold['hold']}", hold["centroid_hz"], None, TOL["T6 centroid %"],
                                "rel%", "Hz", note="hold shorter than one period"))
                continue
            x = X[m0:m0 + int(round(k * Pm))]
            Z = np.abs(np.fft.rfft(x * np.hanning(len(x)))) ** 2
            f = np.arange(len(Z)) * FS / len(x) * b
            band = (f >= e3["band_hz"][0] - 10) & (f <= e3["band_hz"][1] + 10)
            cen = float(np.sum(f[band] * Z[band]) / np.sum(Z[band]))
            rows.append(Row("T6", f"centroid, {hold['hold']}", hold["centroid_hz"], cen, TOL["T6 centroid %"],
                            "rel%", "Hz", note=f"{k} periods, {(n1 - hs[h]) / FS:.1f} s held"))

    # ---- T7: CLIP ------------------------------------------------------------------------------------
    clips = log_reads(doc, fit, A_CLIP)
    first = first_clip(tl, P1L, P1R, n_a)
    del P1L, P1R
    bad, unsure = 0, 0
    for n, v in clips:
        if n < n_T1:
            continue
        pred = sum(1 << c for c in (0, 1) if first[c] is not None and n > first[c])
        if any(f_ is not None and abs(n - f_) < 3 * max(tl.info.get("fit_rms_samples") or 0, 50) for f_ in first):
            unsure += 1
            continue
        bad += (v & 3) != pred
    rows.append(Row("T7", "every CLIP read = the replay's sticky clip", 0, bad, kind="exact",
                    note=f"{len(clips)} reads, {unsure} within the host-time error of the first clip skipped; "
                         f"first clip L {fmt_s(first[0], n_T1)}, R {fmt_s(first[1], n_T1)} after T1"))
    if "T7" in T:
        n0, n1 = span["T7"]
        gs = [(n0, None)] + [(m.n, m.value & 15) for m in tl.masters if m.what == "g_ctrl" and n0 < m.n < n1]
        ind = {x["G"]: x["indicator_dbfs"] for x in E["takes"]["T7"]["indicator"]}
        # CLIP is sticky: only the reads before the replay's first clip can test "0 while < 0 dBFS" (RH002)
        fcs = [f_ for f_ in first if f_ is not None]
        n_fc = min(fcs) if fcs else None
        margin = 3 * max(tl.info.get("fit_rms_samples") or 0, 50)
        steps, viol = [], 0
        for i, (ns, g) in enumerate(gs):
            g = int(tl.g_at(np.array([ns + 1]))[0]) if g is None else g
            ne = gs[i + 1][0] if i + 1 < len(gs) else n1
            judged = n_fc is None or ns < n_fc - margin
            lim = ne if n_fc is None else min(ne, n_fc - margin)
            rd = [v & 3 for n, v in clips if ns < n < lim] if judged else []
            last = rd[-1] if rd else None
            steps.append(dict(G=g, indicator_dbfs=ind.get(g), clip_read=last, judged=judged))
            if judged and ind.get(g) is not None and ind[g] < 0 and last:
                viol += 1
        rows.append(Row("T7", "CLIP 0 while the indicator < 0 dBFS", 0, viol, kind="exact",
                        note="; ".join((f"G {s['G']}: ind {s['indicator_dbfs']:+.2f} dBFS, CLIP {s['clip_read']}"
                                        if s["indicator_dbfs"] is not None else f"G {s['G']}: CLIP {s['clip_read']}")
                                       + ("" if s["judged"] else " (after the first predicted clip: not judged)")
                                       for s in steps) + f"; first predicted clip {fmt_s(n_fc, n_T1)} after T1"))

    # ---- T8 ------------------------------------------------------------------------------------------
    rj = log_reads(doc, fit, A_REJECT0)
    if rj:
        rows.append(Row("T8", "REJECT[0] since connect", 0, (rj[-1][1] - rj[0][1]) & 0xFFFFFFFF, kind="exact",
                        note=f"{len(rj)} reads"))
    else:
        rows.append(Row("T8", "REJECT[0] since connect", 0, None, kind="exact", note="no REJECT0 read in the log"))
    if "T8" in T:
        env_row("T8", "T8 envelope corr", *span["T8"])
    # the stereo part (RH003)
    stereo = []
    passes = [d for d in find_stereo(tl) if "T8" not in T or d["n4"] >= T["T8"]] if "T8" in takes else []
    if "T8" in takes and not any(d["n5"] for d in passes):
        rows.append(Row("T8", "stereo part", None, None, kind="info",
                        note="not played" if not passes else "step 4 played, step 5 not played"))
    for i, d in enumerate(d for d in passes if d["n5"]):
        tag = f"stereo {i + 1}" if sum(1 for q in passes if q["n5"]) > 1 else "stereo"
        n4, n5 = d["n4"], d["n5"]
        # E1: the replay's channels are the same samples up to step 5, on the board's own grid
        nE = d["n1"] if d["n1"] is not None else n4
        bL, bR = R.render_float(tl, nE, 1.0, n5 - nE)
        n_x = min(n5 - n4, FS // 4)
        xL, xR, _, _ = R.render_exact(tl, n4, n4 + n_x)
        rows.append(Row("T8", f"{tag}: E1, replay samples with L != R before step 5", 0,
                        int(np.sum(bL != bR)) + int(np.sum(xL != xR)), kind="exact",
                        note=f"{(n5 - nE) / FS:.2f} s from {'step 1' if d['n1'] is not None else 'step 4'}; the first "
                             f"{n_x / FS:.2f} s of step 4 bit for bit; step 4 at {fmt_s(n4, n_T1)}, step 5 at "
                             f"{fmt_s(n5, n_T1)} after T1, OMD2 {d['lsb']:+d} LSB"))
        m0, m1 = seg_m(n4, min(n5 + ST_TAIL, n_end))
        pad = 4 * FS                                       # the notches ring; keep that outside
        p0, p1 = max(m0 - pad, 0), min(m1 + pad, len(X))
        cut = slice(m0 - p0, m1 - p0)
        sL, qL, qR = (notch_shift(x[p0:p1], f_comb)[cut] for x in (X, P2, P2R))
        sR = notch_shift(Xr[p0:p1], f_comb, cal["delay"])[cut] / cal["gain"]
        k5 = int(round(m_of(n5))) - m0
        if m1 - m0 < k5 + 4 * FS:
            rows.append(Row("T8", f"{tag}: 4 s recorded after step 5", True, False, kind="exact"))
            continue
        curve, skipped = [], 0
        for k in range(0, m1 - m0 - ST_W + 1, ST_HOP):
            w = slice(k, k + ST_W)
            lv = min(db(math.sqrt(float(np.mean(q[w] ** 2)))) for q in (qL, qR))
            if lv < ST_FLOOR_DB:
                skipped += 1
                continue
            curve.append(((k + ST_W / 2 - k5) / FS / b, rho0(sL[w], sR[w]), rho0(qL[w], qR[w])))
        dev = [abs(c_[1] - c_[2]) for c_ in curve]
        j = int(np.argmax(dev)) if dev else 0
        rows.append(Row("T8", f"{tag}: largest |rho_rec - rho_replay|", 0.0, dev[j] if dev else None, ST_TOL[option],
                        note=(f"at step 5 {curve[j][0]:+.2f} s; mean {np.mean(dev):.4f}; " if dev else "") +
                             f"{len(curve)} windows of 0.2 s, {skipped} below {ST_FLOOR_DB:g} dBFS skipped; "
                             f"{len(f_comb)} comb lines notched; right "
                             + (f"{db(cal['gain']):+.3f} dB, {cal['delay']:+.3f} samples (T1) taken out"
                                if cal["measured"] else "not calibrated (no T1)")))
        # E3: up to the next move
        k_end = min(m1 - m0, int(m_of(d["n_next"])) - m0 if d["n_next"] is not None else m1 - m0)
        ks = range(k5 + 2 * FS, k_end - 2 * FS + 1, FS // 2)
        for name, x, y in (("recording", sL, sR), ("replay", qL, qR)):
            v = [abs(rho0(x[k:k + 2 * FS], y[k:k + 2 * FS])) for k in ks]
            rows.append(Row("T8", f"{tag}: E3, largest |rho| in 2 s windows, {name}", 0.0 if v else None,
                            max(v) if v else None, ST_E3, "bound" if v else "info",
                            note=f"{len(v)} windows, from 2 s after step 5" if v else
                                 "not judged: the next move came less than 4 s after step 5"))
        # which channel is which: rho is the same with L and R exchanged
        for name, x, y in (("left", sL, qL), ("right", sR, qR)):
            r_ = float(np.corrcoef(frames_rms(x[k5:]), frames_rms(y[k5:]))[0, 1])
            rows.append(Row("T8", f"{tag}: {name} envelope from step 5", 1.0, r_, ST_ENV[option], "min",
                            note=f"{(len(x) - k5) / FS:.1f} s, 10 ms RMS"))
        stereo.append(dict(step1=None if d["n1"] is None else (d["n1"] - n_T1) / FS, step4=(n4 - n_T1) / FS,
                           step5=(n5 - n_T1) / FS, lsb=d["lsb"], skipped=skipped, tol=ST_TOL[option],
                           next_move=None if d["n_next"] is None else (d["n_next"] - n5) / FS,
                           t=[c_[0] for c_ in curve], rho_rec=[c_[1] for c_ in curve],
                           rho_replay=[c_[2] for c_ in curve]))

    # ---- E-BIT (option A) ------------------------------------------------------------------------------
    if option == "A":
        nw, mis, tot = 0, 0, 0
        for k in ("T1", "T2", "T3", "T4", "T5", "T6", "T7", "T8"):
            if k not in T:
                continue
            n0 = T[k] + 2 * FS
            n1 = n0 + FS // 4
            m0 = int(m_of(n0))
            if m0 < 0 or m0 + (n1 - n0) > len(XL):
                continue
            eL, eR, _, _ = R.render_exact(tl, n0, n1)
            cL, cR = XL[m0:m0 + n1 - n0].astype(np.int64), XR[m0:m0 + n1 - n0].astype(np.int64)
            if pol < 0:
                cL, cR = -cL, -cR
            if bits == 16:
                eL, eR = eL >> 8, eR >> 8
            mis += int(np.sum(eL != cL) + np.sum(eR != cR))
            tot += 2 * (n1 - n0)
            nw += 1
        rows.append(Row("T8", f"E-BIT: {nw} windows of 0.25 s at take start + 2 s, both channels", 0, mis,
                        kind="exact", note=f"{tot} samples compared ({bits}-bit capture)"))

    verdict = all(r.ok() for r in rows)
    return dict(option=option, verdict="PASS" if verdict else "FAIL", rows=rows, takes=T, missing=missing,
                alignment=align, T0=T0, stereo=stereo, notes=notes, timeline=dict(info=tl.info, problems=tl.problems),
                seconds=time.time() - t_start)


def fmt_s(n, n_ref):
    return "none" if n is None else f"{(n - n_ref) / FS:.3f} s"


def comb_lines(x, m_off, max_lines=40):
    """The floor's spectral lines: (f Hz, amplitude, phase at t_ref, t_ref s), strongest first."""
    n = len(x)
    if n < FS:
        return []
    w = np.blackman(n)
    Z = np.fft.rfft(x * w, 4 * n)
    P = np.abs(Z)
    f = np.arange(len(Z)) * FS / (4 * n)
    med = np.median(P)
    if med <= 0:
        return []
    h1 = int(round(1.0 / (FS / (4 * n))))                # a line is the largest within +-1 Hz
    from numpy.lib.stride_tricks import sliding_window_view
    loc = np.full(len(P), np.inf)
    loc[h1:len(P) - h1] = sliding_window_view(P, 2 * h1 + 1).max(axis=1)
    cand = np.nonzero((P >= loc) & (P > 30 * med) & (f > 20))[0]
    cand = cand[(cand > 0) & (cand < len(P) - 1)]
    cand = cand[np.argsort(-P[cand])][:max_lines]
    out = []
    t = (np.arange(n) + m_off) / FS
    h = n // 2
    for k in cand:
        y0, y1, y2 = np.log(P[k - 1]), np.log(P[k]), np.log(P[k + 1])
        fr = f[k] + 0.5 * (y0 - y2) / (y0 - 2 * y1 + y2) * FS / (4 * n)
        for _ in range(2):                               # refine by the phase advance between the halves
            ph = [np.angle(np.sum(x[s:s + h] * np.exp(-2j * np.pi * fr * t[s:s + h]))) for s in (0, h)]
            d = (ph[1] - ph[0] + np.pi) % (2 * np.pi) - np.pi
            fr += d / (2 * np.pi * h / FS)
        e = np.exp(-2j * np.pi * fr * t)
        cplx = 2 * np.sum(x * e) / n
        out.append((float(fr), float(abs(cplx)), float(np.angle(cplx)), 0.0))
    return out


def first_clip(tl, PL, PR, n_a):
    """The first board sweep each channel saturates (L, R), from the replay, confirmed bit for bit."""
    out = []
    for c in (0, 1):
        x = PL if c == 0 else PR
        cand = np.nonzero(np.abs(x) >= 1 - 2 ** -12)[0]
        found = None
        k = 0
        tries = 0
        while k < len(cand) and tries < 400:
            n0 = n_a + int(cand[k])
            eL, eR, cl, cr = R.render_exact(tl, n0 - 4, n0 + 64)
            cc = cl if c == 0 else cr
            if cc.any():
                found = n0 - 4 + int(np.argmax(cc))
                break
            tries += 1
            nxt = np.searchsorted(cand, cand[k] + 64)
            k = max(nxt, k + 1)
        if found is None and tries >= 400:
            hi = np.nonzero(np.abs(x) >= 1 - 2 ** -23)[0]
            found = n_a + int(hi[0]) if len(hi) else None
        out.append(found)
    return out


# ============================================================================
# The report
# ============================================================================
def fmt_val(v, unit=""):
    if v is None:
        return "—"
    if isinstance(v, bool):
        return str(v)
    if isinstance(v, float):
        return f"{v:.6g}" if abs(v) < 1e5 else f"{v:.1f}"
    return str(v)


def report_md(res, title, scale=1.0):
    L = [f"# {title}", "", f"Option {res['option']}. Verdict: **{res['verdict']}**" +
         (f" (each feature within {scale:g} of its tolerance)" if scale != 1.0 else ""), ""]
    al = res["alignment"]
    L.append(f"Alignment: T1 onset at recorder sample {al['take_onset_T1_sample']:.2f}; clock {al['ppm']:+.3f} ppm; "
             f"gain {al['gain_db']:+.2f} dB; polarity {'+' if al['polarity'] > 0 else '−'}; "
             f"{al['anchors']} anchors, residual {al['residual_rms_samples']:.3f} samples.")
    if res["missing"]:
        L.append(f"Missing in the log: {', '.join(res['missing'])}.")
    L += ["", "| Take | Feature | Expected | Measured | Error | Tolerance | Verdict | Note |", "|---|---|---|---|---|---|---|---|"]
    for r in res["rows"]:
        tol = "—" if r.tol is None else (f"≥ {1 - (1 - r.tol) * scale:.4g}" if r.kind == "min" else
                                         f"±{r.tol * scale:.4g}{' %' if r.kind == 'rel%' else ''}")
        if r.kind == "exact":
            tol = "exact"
        if r.kind == "bound":
            tol = f"≤ {r.tol:g}"
        if r.kind == "info":
            tol = "recorded"
        e = r.err()
        L.append(f"| {r.take} | {r.feature} | {fmt_val(r.expected)} | {fmt_val(r.measured)} | "
                 f"{'—' if e is None or r.kind == 'info' else f'{e:.4g}'} | {tol} | "
                 f"{'—' if r.kind == 'info' else ('ok' if r.ok(scale) else '**FAIL**')} | {r.note} |")
    if res["T0"].get("lines"):
        L += ["", "T0 lines (recorder): " + ", ".join(f"{x['f_hz']:.2f} Hz {x['dbfs']:.1f} dBFS"
                                                     for x in res["T0"]["lines"][:12])]
    for n in res["notes"]:
        L.append(f"- {n}")
    return "\n".join(L) + "\n"


def res_json(res, scale=1.0):
    d = dict(res)
    d["rows"] = [r.as_dict(scale) for r in res["rows"]]
    return d


# ============================================================================
# Self-test: synthetic recordings of a scripted session, five mutants
# ============================================================================
def _mutate(tl, n0, n1, fn):
    """A copy of the timeline with fn(b, slots) applied to every landing's block items in [n0, n1)."""
    L2 = []
    for L in tl.landings:
        L = copy.copy(L)
        if n0 <= L.n < n1:
            L.blocks = {b: (m, fn(b, list(v)), r) for b, (m, v, r) in L.blocks.items()}
        L2.append(L)
    return R.Timeline(L2, tl.masters, g_dip=tl.g_dip, mg0=tl.mg0, mg_target0=tl.mg_target0,
                      mg_rate0=tl.mg_rate0, g_ctrl0=tl.g_ctrl0)


def selftest(out_dir=None, free_s=60.0, seed=1, verbose=True, cases="all"):
    import lab_session_sim as S
    log = (lambda *a: print(*a, flush=True)) if verbose else (lambda *a: None)
    E = XP.compute()[0]
    rng = np.random.default_rng(seed)
    t0 = time.time()
    ebit = []
    T_log = {}
    results, ok_all = [], True

    def run(name, tl_truth, option, d=None, expect=None, scale=0.1, mute_=None, n_r0=None, cnt=None, n_t1=None,
            takes=ALL_TAKES, chain=None, post=None, must=None, drift=None):
        t1 = time.time()
        if n_r0 is None:                     # the base session
            d, mute_, n_r0, cnt = doc, mute, n_rec0, count
        XL, XR = S.synthesize(tl_truth, n_r0, cnt, ppm=20.0, mute=mute_, option=option, chain=chain,
                              exact_windows=ebit if option == "A" else (), seed=int(rng.integers(1 << 30)),
                              drift=drift)
        if post:
            XL, XR = post(XL, XR)
        log(f"{name}: option {option}, {cnt / FS:.1f} s synthesized in {time.time() - t1:.0f} s")
        res = analyze(d, XL, XR, option=option, E=E, verbose=verbose, takes=takes)
        del XL, XR
        if expect is None:
            passed = all(r.ok(scale) for r in res["rows"])
            al = res["alignment"]
            # the clock and the T1 onset recovered
            e_ppm = abs(al["ppm"] - (20.0 if option == "B" else 0.0))
            t1 = T_log["T1"] if n_t1 is None else n_t1
            m_t1 = (t1 - n_r0) * (1 + (20e-6 if option == "B" else 0))
            if drift:                        # the recording's T1 is later by the drift there (RH004)
                m_t1 += drift[0] * math.exp(-m_t1 / FS / drift[1])
                e_ppm = 0.0                  # the line's slope takes the curve's mean slope: not the clock's
                e_on_got = al["take_onset_T1_sample"] + al.get("T1_local_delay_samples", 0.0)
                e_on_line = abs(al["take_onset_T1_sample"] - m_t1)
            e_on = abs((e_on_got if drift else al["take_onset_T1_sample"]) - m_t1)
            passed = passed and e_ppm < 0.05 and e_on < 0.5
            outside = [f"{r.take} {r.feature}" for r in res["rows"] if not r.ok(scale)]
            what = (f"all within {scale:g} of tolerance" if not outside else f"outside {scale:g} of tolerance: {outside}") + \
                f"; clock error {e_ppm:.4f} ppm, T1 onset error {e_on:.3f} samples" + \
                (f" (with T1's own delay; the session's line alone: {e_on_line:.3f})" if drift else "")
        else:
            failing = [f"{r.take} {r.feature}" for r in res["rows"] if not r.ok()]
            hit = [f for f in failing if expect(f) and (must is None or must(f))]
            other = [f for f in failing if not expect(f)]
            passed = res["verdict"] == "FAIL" and bool(hit) and not other
            what = f"caught by: {hit}" + (f"; also failing: {other}" if other else "")
        log(f"  -> {'ok' if passed else 'NOT OK'}: {what} ({res['seconds']:.0f} s)")
        results.append(dict(name=name, option=option, ok=passed, what=what, verdict=res["verdict"],
                            report=report_md(res, f"Self-test: {name}", scale if expect is None else 1.0),
                            json=res_json(res, scale if expect is None else 1.0)))
        return passed

    if cases in ("all", "base"):
        log("selftest: the scripted session (virtual board) ...")
        doc, board, marks, _ = S.session(seed, free_s=free_s)
        log(f"  session: {len(doc['steps'])} steps, {(marks['end']):.1f} s, {time.time() - t0:.0f} s")
        nb = lambda k: S.board_n_at(board, marks[k])
        truth = board.timeline()
        n_rec0 = board.n_base - int(rng.uniform(1.0, 4.0) * FS)
        count = int((nb("end") + 3 * FS - n_rec0) * (1 + 20e-6))
        S.patch_clip(doc, board, truth, nb("T1"), nb("end") + FS)
        mute = (nb("T0_on"), nb("T0_off"))
        tl_log = R.Timeline.from_log(doc)
        T_log, _, _ = find_takes(tl_log, E)
        for k in ("T1", "T2", "T3", "T4", "T5", "T6", "T7", "T8"):
            if k in T_log:
                ebit.append((T_log[k] + 2 * FS, T_log[k] + 2 * FS + FS // 4))
        ok_all &= run("nominal, option B (+20 ppm, offset, comb -57 dBFS, noise -80 dBFS)", truth, "B")
        ok_all &= run("nominal, option A (the board's PCM, E-BIT)", truth, "A")
        # mutants on the truth (the log stays the nominal one)
        s4 = XP.st_of(E["takes"]["T4"]["slots_b"])
        d50 = int(round(0.050 * FS * s4[R.S_OMD1]))
        mt = _mutate(truth, nb("T4"), nb("T5"), lambda b, v: (v.__setitem__(R.S_PHD1, R.s32(v[R.S_PHD1] - d50)) or v)
                     if b == 2 else v)
        ok_all &= run("mutant: tau_B +50 ms", mt, "B", expect=lambda f: f.startswith("T4"))
        sch = XP.st_of(E["takes"]["T3"]["slots_schroeder"])
        c1 = E["takes"]["T3"]["schroeder"]["crest_db"]
        alpha = 1.0
        for al_ in np.arange(0.98, 0.3, -0.02):
            s_ = list(sch)
            s_[R.S_PHD1], s_[R.S_PHD2] = R.s32(int(round(al_ * sch[R.S_PHD1]))), R.s32(int(round(al_ * sch[R.S_PHD2])))
            pk, rms = XP.crest_rms(s_, XP.T3_G)
            if pk - rms - c1 >= 2.0:
                alpha = float(al_)
                break
        log(f"  crest mutant: Schroeder PHD1, PHD2 x {alpha:.2f} -> crest {pk - rms:.2f} dB (nominal {c1:.2f})")
        mt = _mutate(truth, nb("T3_seed"), nb("T4"), lambda b, v: (
            v.__setitem__(R.S_PHD1, R.s32(int(round(alpha * v[R.S_PHD1])))) or
            v.__setitem__(R.S_PHD2, R.s32(int(round(alpha * v[R.S_PHD2])))) or v) if b == 0 else v)
        ok_all &= run(f"mutant: crest +2 dB (Schroeder phases x {alpha:.2f})", mt, "B",
                      expect=lambda f: f.startswith("T3 crest factor, Schroeder"))
        mt = _mutate(truth, nb("T6"), nb("T7"), lambda b, v: (
            v.__setitem__(R.S_OM0, R.s32(int(round(1.05 * v[R.S_OM0])))) or
            v.__setitem__(R.S_OMD1, R.s32(int(round(1.05 * v[R.S_OMD1])))) or v) if b == 0 else v)
        ok_all &= run("mutant: centroid +5 % (T6: OM0, OMD1 x 1.05)", mt, "B", expect=lambda f: f.startswith("T6"))
        mt = _mutate(truth, nb("T2"), nb("T3"), lambda b, v: (v.__setitem__(R.S_OMD1, v[R.S_OMD1] - 4) or v)
                     if v[R.S_OMD1] == 5592 else v)
        dp = (M32 / 5588 - M32 / 5592) / FS * 1e3
        ok_all &= run(f"mutant: period +{dp:.2f} ms (T2: OMD1 5592 -> 5588)", mt, "B",
                      expect=lambda f: f.startswith("T2") and "period" in f)
        log("selftest: the session without T4 ...")
        doc2, board2, marks2, _ = S.session(seed, skip=("T4",), free_s=free_s)
        tr2 = board2.timeline()
        nb2 = lambda k: S.board_n_at(board2, marks2[k])
        S.patch_clip(doc2, board2, tr2, nb2("T1"), nb2("end") + FS)
        r0 = board2.n_base - int(rng.uniform(1.0, 4.0) * FS)
        ok_all &= run("mutant: a missing take (T4 not played)", tr2, "B", d=doc2, expect=lambda f: f.startswith("T4"),
                      mute_=(nb2("T0_on"), nb2("T0_off")), n_r0=r0, cnt=int((nb2("end") + 3 * FS - r0) * (1 + 20e-6)))
        # RH002: the two features of the 2026-12-22 session found in its log (LAB_B2_BRIEF §3)
        for label, kw in (("a T6 hold followed by intermediate Raw settings", dict(t6_steps=True)),
                          ("T7 back to G = 9 after the first clip", dict(t7_back=True))):
            log(f"selftest: the session with {label} ...")
            d3, b3, m3, _ = S.session(seed, free_s=free_s, **kw)
            tr3 = b3.timeline()
            nb3 = lambda k: S.board_n_at(b3, m3[k])
            S.patch_clip(d3, b3, tr3, nb3("T1"), nb3("end") + FS)
            r3 = b3.n_base - int(rng.uniform(1.0, 4.0) * FS)
            T3_, _, _ = find_takes(R.Timeline.from_log(d3), E)
            ok_all &= run(f"nominal, option B, {label}", tr3, "B", d=d3, mute_=(nb3("T0_on"), nb3("T0_off")), n_r0=r3,
                          cnt=int((nb3("end") + 3 * FS - r3) * (1 + 20e-6)), n_t1=T3_.get("T1"))
    if cases in ("all", "drift"):
        # RH004: the recorder's clock drifting beyond a straight line, about as on 2026-12-22 (T1 10.24 samples
        # off the session's line): late by 14 exp(-t / 120 s) samples more. The nominal session, then the same
        # with T1's own delay not taken out (T1_LOCAL False, as in RH003), which must fail T1 as the board did.
        log("selftest: the session with a drifting recorder clock ...")
        dd, bd, mk, _ = S.session(seed, free_s=free_s)
        trd = bd.timeline()
        nbd = lambda k: S.board_n_at(bd, mk[k])
        S.patch_clip(dd, bd, trd, nbd("T1"), nbd("end") + FS)
        rd = bd.n_base - int(rng.uniform(1.0, 4.0) * FS)
        Td, _, _ = find_takes(R.Timeline.from_log(dd), E)
        kwd = dict(d=dd, mute_=(nbd("T0_on"), nbd("T0_off")), n_r0=rd, cnt=int((nbd("end") + 3 * FS - rd) * (1 + 20e-6)),
                   n_t1=Td.get("T1"), drift=(14.0, 120.0))
        ok_all &= run("option B, the recorder's clock drifting (14 exp(-t / 120 s) samples beyond +20 ppm)",
                      trd, "B", scale=1.0, **kwd)
        global T1_LOCAL
        T1_LOCAL = False
        try:
            ok_all &= run("the same without T1's own delay (the analysis of 2026-12-23): T1 must fail",
                          trd, "B", expect=lambda f: f.startswith("T1"), **kwd)
        finally:
            T1_LOCAL = True
        del trd, dd
    if cases not in ("base", "drift"):
        log("selftest: the session with T8's stereo part ...")

        def stereo_session(**kw):
            d, bd, mk, _ = S.session(seed, t8_stereo=True, **kw)
            tr = bd.timeline()
            n = lambda k: S.board_n_at(bd, mk[k])
            S.patch_clip(d, bd, tr, n("T1"), n("end") + FS)
            r0_ = bd.n_base - int(rng.uniform(1.0, 4.0) * FS)
            return d, tr, dict(d=d, mute_=(n("T0_on"), n("T0_off")), n_r0=r0_,
                               cnt=int((n("end") + 3 * FS - r0_) * (1 + 20e-6)))

        if cases in ("all", "stereo", "stereo-full"):
            d4, tr4, kw4 = stereo_session(free_s=free_s)
            tl4 = R.Timeline.from_log(d4)
            T_log, _, _ = find_takes(tl4, E)
            ebit = [(T_log[k] + 2 * FS, T_log[k] + 2 * FS + FS // 4) for k in ALL_TAKES if k in T_log]
            ok_all &= run("nominal, option B, whole session with the stereo part", tr4, "B", **kw4)
            ok_all &= run("nominal, option A, whole session with the stereo part (E-BIT)", tr4, "A", **kw4)
            del tr4, d4
        if cases in ("all", "stereo", "stereo-short"):
            two = ("T1", "T8")
            d5, tr5, kw5 = stereo_session(free_s=5.0, skip=("T2", "T3", "T4", "T5", "T6", "T7"))
            kw5["takes"] = two
            tl5 = R.Timeline.from_log(d5)
            T_log, _, _ = find_takes(tl5, E, two)
            st = find_stereo(tl5)[0]
            m4, m5 = (int(round((st[k] - kw5["n_r0"]) * (1 + 20e-6))) for k in ("n4", "n5"))
            ok_all &= run("nominal, option B, T1 and T8 only (--takes T1,T8)", tr5, "B", **kw5)
            ok_all &= run("option B, T1 and T8 only, a chain like the board session's (no comb, -0.7 dB above 3 kHz, "
                          "nothing above 22 kHz, floor -77.6 dBFS, right -0.046 dB and +0.3 samples)", tr5, "B",
                          chain=dict(lowpass_hz=22000.0, shelf_db=-0.7, comb_db=None, noise_db=-77.6, right_db=-0.046,
                                     right_delay=0.3), scale=1.0, **kw5)
            in_t8 = lambda f: f.startswith("T8")
            rho = lambda f: "rho_rec" in f
            ch = lambda f: "envelope from step 5" in f

            def delayed(L, Rr):
                Rr = Rr.copy()
                Rr[m4 + 400:] = Rr[m4:-400].copy()
                Rr[m4:m4 + 400] = 0
                return L, Rr

            def swapped(L, Rr):
                return np.concatenate([L[:m5], Rr[m5:]]), np.concatenate([Rr[:m5], L[m5:]])

            mt = _mutate(tr5, st["n5"], st["n5"] + 1, lambda b, v: (
                v.__setitem__(R.S_OMD2, R.s32(v[R.S_OMD2] + 9)) or v) if b == 1 else v)
            ok_all &= run("mutant: right chirp +18 LSB instead of +9", mt, "B", expect=in_t8, must=rho, **kw5)
            ok_all &= run("mutant: right channel 400 samples late from step 4", tr5, "B", expect=in_t8, must=rho,
                          post=delayed, **kw5)
            ok_all &= run("mutant: mono recording (right = left)", tr5, "B", expect=in_t8, must=rho,
                          post=lambda L, Rr: (L, L.copy()), **kw5)
            ok_all &= run("mutant: L and R exchanged from step 5", tr5, "B", expect=in_t8, must=ch, post=swapped, **kw5)
    log(f"selftest: {'PASS' if ok_all else 'FAIL'} ({time.time() - t0:.0f} s)")
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
        md = ["# analyze_lab_recording.py — self-test on synthetic recordings", "",
              "LAB_BOARD_PLAN_2026-12-16 §5 B0 item 4. The recordings are synthesized from a scripted session of "
              "the Lab on a virtual board (lab_session_sim.py): the Lab's own controller, a step log in the real "
              "format, then the truth rendered at +20 ppm with a random offset, the 250 Hz comb at −57 dBFS and "
              "white noise at −80 dBFS (option B), or the board's PCM (option A). The nominal recordings must give "
              "every feature within one tenth of its tolerance; each mutant must be caught by its own feature "
              "and by nothing else.", "", f"Result: **{'PASS' if ok_all else 'FAIL'}**", "",
              "| Case | Verdict of the analysis | Self-test | Detail |", "|---|---|---|---|"]
        for r in results:
            md.append(f"| {r['name']} | {r['verdict']} | {'ok' if r['ok'] else '**NOT OK**'} | {r['what']} |")
        md.append("")
        for r in results:
            md += ["---", "", r["report"].replace("# ", "## ", 1)]
        open(os.path.join(out_dir, "selftest.md"), "w").write("\n".join(md))
        json.dump(dict(result="PASS" if ok_all else "FAIL", cases=[dict(name=r["name"], ok=r["ok"], what=r["what"],
                                                                        analysis=r["json"]) for r in results]),
                  open(os.path.join(out_dir, "selftest.json"), "w"), indent=1, default=_js)
    return ok_all


def _js(o):
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, (np.bool_,)):
        return bool(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, tuple):
        return list(o)
    return str(o)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("log", nargs="?")
    ap.add_argument("wav", nargs="?")
    ap.add_argument("--option", choices=("A", "B"), default="B")
    ap.add_argument("--expected", help="expected_<date>.json (default: the newest in host_lab/)")
    ap.add_argument("--out", help="directory for analysis.md / .json (or the self-test's)")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--cases", choices=("all", "base", "drift", "stereo", "stereo-full", "stereo-short"), default="all",
                    help="the self-test's cases (parts may run side by side)")
    ap.add_argument("--takes", default=",".join(ALL_TAKES), help="the takes the session has, e.g. T1,T8")
    ap.add_argument("--g-dip", type=int, default=R.G_DIP_DEFAULT)
    a = ap.parse_args()
    if a.selftest:
        sys.exit(0 if selftest(a.out, cases=a.cases) else 1)
    if not (a.log and a.wav):
        ap.error("LOG and WAV are needed (or --selftest)")
    takes = tuple(x.strip() for x in a.takes.split(","))
    if set(takes) - set(ALL_TAKES) or "T1" not in takes:
        ap.error("--takes: T1 and any of T2 ... T8")
    path = a.expected or (sorted(glob.glob(os.path.join(XP.EVID, "expected_*.json"))) or [None])[-1]
    E = json.load(open(path)) if path else XP.compute()[0]
    doc = R.Timeline.load(a.log)
    XL, XR, fs, bits = read_wav(a.wav)
    if fs != FS:
        raise SystemExit(f"{a.wav}: {fs} Hz; the analysis needs 48 kHz")
    res = analyze(doc, XL, XR, a.option, E, bits=bits, g_dip=a.g_dip, takes=takes)
    md = report_md(res, f"Lab board session: {os.path.basename(a.wav)} against {os.path.basename(a.log)}")
    print(md)
    if a.out:
        os.makedirs(a.out, exist_ok=True)
        open(os.path.join(a.out, "analysis.md"), "w").write(md)
        json.dump(res_json(res), open(os.path.join(a.out, "analysis.json"), "w"), indent=1, default=_js)
    sys.exit(0 if res["verdict"] == "PASS" else 1)


if __name__ == "__main__":
    main()
