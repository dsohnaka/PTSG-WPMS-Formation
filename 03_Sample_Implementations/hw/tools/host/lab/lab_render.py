#!/usr/bin/env python3
# ============================================================================
# lab_render.py — OUTSIDE WPMS: the board's sound, predicted at its real time,
# from a Lab (or GUI) step log (LAB_BOARD_PLAN_2026-12-16 §1.2, §5 B0).
#
# cosim_gui_replay.py replays a step log through the switch RTL, but it shortens
# the session's pauses to a few strobes. Envelopes over 40 s, lobe periods and
# E-BIT need the whole session at 48 kHz, with every GO landing on the sweep it
# landed on the board. This file gives that:
#
#   * Timeline.from_log(doc) — the state the switch hands the Formation, GO by
#     GO, from the log's writes (staging, COMMIT go-now, SWEEP, TEST_ORIGIN with
#     the ROM's own list, gen_switch_rom.rom_list) and the master writes
#     (MG_TARGET, MG_RATE, G_CTRL). Each GO lands on the sweep APPLIED_SAMPLE
#     names (Ch.5: a GO plays from APPLIED_SAMPLE on). Where the log read
#     APPLIED_SAMPLE for that GO with nothing else pending, the landing is
#     EXACT; otherwise it is estimated from the host's time, by a straight line
#     fitted to the exact ones (reported).
#   * render_exact(tl, n0, n1) — PCM, bit for bit: the customer's semantics of
#     a sweep (sweep_sim.Reference: a block advances PH0, PHD1, PHD2 and its
#     level glide on every sweep it plays; a GO's items land after that sweep)
#     and the L1 + output stage of l1_model.py (exp2 of the customer's oracle,
#     the Maclaurin core, Q1.63 products, Q12.63 accumulators, round and
#     saturate at 2^-G, MG slewed per strobe), in numpy int64. Checked here
#     against sweep_sim.Reference -> l1_model.Output sample for sample
#     (selftest), which cosim_switch.py checks against the RTL.
#   * render_float(tl, t0, dt, count) — the same sound as floats at any sample
#     instants t0 + m*dt (dt = 1 + ppm: another clock, an ideal DAC), fast: per
#     block and segment, one matrix of sin/cos per chunk, then two products.
#     Equal to render_exact within 1 LSB of 24 bits (selftest).
#
# Not modelled (not in the log): SW[3] (soft mute; its MG ramp), KEY[1],
# a reset. The prediction starts at the session's TEST_ORIGIN (ruling
# 2026-10-14) and assumes MG at its target there (session sheet: wait 5 s
# after SW[3] = 0 before Test origin).
#
#   python3 lab_render.py --selftest
#   python3 lab_render.py LOG.json [--wav OUT.wav] [--exact] [--from S --to S]
# License: MIT (Layer 3 tooling; not part of the WPMS design).
# ----------------------------------------------------------------------------
# REVISION HISTORY(RH)
# 001 2026-12-18       Claude Code   Add : First version (LAB_BOARD_PLAN_2026-12-16 §5 B0).
# 002 2026-12-24       Claude          Fix : render_float rendered silence for a segment starting at MG mute when MG
#                                          rose inside it (reports/lab_board.md D7, O2): the separable path's
#                                          reference level is taken without MG unless MG is constant. Self-test:
#                                          the case of a landing in a mute with MG rising after it.
# ============================================================================
import argparse, gzip, json, math, os, random, sys, time, wave

import numpy as np

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, TOOLS)
import l1_model as M                     # noqa: E402  (the L1 model; imports the customer's oracle unchanged)
import gen_switch_rom as ROM             # noqa: E402  (the ROM's list of the test origin)
O = M.O

FS = 48_000
M32 = 1 << 32
MASK32 = M32 - 1
FULL = 0x9FFF | 1 << 16                  # every writable slot + RT.OUT (a full re-seed)
GONOW = 1 << 31
S_N, S_LP, S_LAD1, S_LAD2, S_LE0, S_PH0, S_PHD1, S_PHD2, S_LPT, S_OM0, S_OMD1, S_OMD2, S_LS0 = \
    0x0, 0x2, 0x3, 0x4, 0x5, 0x6, 0x7, 0x8, 0x9, 0xA, 0xB, 0xC, 0xF
A_ORIGIN, A_GO_SEQ, A_APPLIED, A_APPLIED_SAMPLE = 0x01C, 0x009, 0x00A, 0x00B
A_MG_TARGET, A_MG_RATE, A_G_CTRL, A_SWEEP, A_SWEEP_COMMIT = 0x010, 0x011, 0x013, 0x290, 0x291
G_DIP_DEFAULT = 12                       # SW[1:0] = 11 (session sheet S0)


def s32(v):
    v = int(v) & MASK32
    return v - M32 if v >> 31 else v


def sweep_list(w):
    P = w & 0xF
    return [(w >> (4 + 3 * i)) & 7 for i in range(min(P, 8))]


# ============================================================================
# The timeline: what lands on which sweep
# ============================================================================
class Landing:
    """One GO: items {b: (mask, slots16, rt)} and/or a sweep word, landing on sweep n (plays from n)."""

    def __init__(self, n, blocks=None, sweep=None, seq=None, exact=True, t_us=None, note=""):
        self.n, self.blocks, self.sweep, self.seq = n, blocks or {}, sweep, seq
        self.exact, self.t_us, self.note = exact, t_us, note

    def __repr__(self):
        return f"Landing(n={self.n}, blocks={sorted(self.blocks)}, sweep={self.sweep}, seq={self.seq}, {self.note})"


class Master:
    """A master write, effective from strobe n (MG target/rate: the MG step at strobe n; G: the bank closed at n)."""

    def __init__(self, n, what, value, exact=False, t_us=None):
        self.n, self.what, self.value, self.exact, self.t_us = n, what, value, exact, t_us


class Timeline:
    """Landings and master writes in sweep order, from the session's test origin on."""

    def __init__(self, landings, masters=(), g_dip=G_DIP_DEFAULT, mg0=0, mg_target0=0,
                 mg_rate0=M.MG_RATE_DEFAULT, g_ctrl0=0, info=None):
        self.landings = sorted(landings, key=lambda L: L.n)
        self.masters = sorted(masters, key=lambda m: m.n)
        self.g_dip, self.mg0, self.mg_target0, self.mg_rate0, self.g_ctrl0 = g_dip, mg0, mg_target0, mg_rate0, g_ctrl0
        self.info = info or {}
        self.n_start = self.landings[0].n if self.landings else 0
        self._check()

    def _check(self):
        known, play, prob = set(), [], []
        for L in self.landings:
            for b, (mask, _, _) in L.blocks.items():
                if mask & FULL == FULL:
                    known.add(b)
                elif b not in known:
                    prob.append(f"sweep {L.n}: block {b} changed (mask {mask:05X}) before any full re-seed")
            if L.sweep is not None:
                play = sweep_list(L.sweep)
            bad = [b for b in play if b not in known]
            if bad:
                prob.append(f"sweep {L.n}: blocks {bad} play with an unknown state")
        self.problems = prob

    # ---- the log -------------------------------------------------------------------------------
    @staticmethod
    def load(path):
        doc = json.load(gzip.open(path, "rt") if str(path).endswith(".gz") else open(path))
        if doc.get("format") != "wpms_ctl step log 1":
            raise SystemExit(f"{path}: not a wpms_ctl step log")
        return doc

    @classmethod
    def from_log(cls, doc, g_dip=G_DIP_DEFAULT):
        steps = [tuple(s) for s in doc["steps"]]
        t_us = doc.get("t_us") or [0] * len(steps)
        replies = doc.get("replies") or [None] * len(steps)
        nmax = doc.get("nmax", 1008)
        shadow = [0] * 128
        rtout = [3] * 8
        sweep_st = None
        gos = []                       # dict(seq, t, blocks, sweep, note)
        masters = []                   # (t, what, value)
        sample_of_seq = {}             # seq -> APPLIED_SAMPLE (exact)
        info = dict(origin=False, origin_steps=0, unknown_reads=0)
        last_go = None                 # index in gos of a GO whose GO_SEQ read is awaited
        st_batch = {}                  # status batch: GO_SEQ, APPLIED_SEQ read (t_us -> values)
        origin_g0 = None
        started = False

        def stage_write(a, d):
            nonlocal sweep_st
            if 0x200 <= a <= 0x27F:
                shadow[a - 0x200] = d & MASK32
            elif 0x280 <= a <= 0x287:
                rtout[a - 0x280] = d & 3
            elif a == A_SWEEP:
                sweep_st = d & MASK32

        def snapshot(b, mask):
            return (mask & FULL, [s32(x) for x in shadow[16 * b:16 * b + 16]], rtout[b])

        for i, (s, t, r) in enumerate(zip(steps, t_us, replies)):
            ok = r is not None and r[0] == "OK"
            if s[0] == "W":
                a, d = s[1], s[2] & MASK32
                refused = ok and r[2]
                if not ok or refused:
                    continue
                if a == A_ORIGIN and d & 1:
                    # the ROM plays its list (port 3), ending in GO_ALL: block 0 and the sweep
                    for ra, rd, _ in ROM.rom_list(nmax):
                        if ra in (0x008, 0x020):
                            continue
                        if ra == A_MG_TARGET:
                            masters.append((t, "mg_target", s32(rd)))
                            continue
                        if ra in (0x288, A_SWEEP_COMMIT):
                            continue
                        stage_write(ra, rd)
                    seq = None if origin_g0 is None else (origin_g0 + 1) & MASK32
                    gos.append(dict(seq=seq, t=t, blocks={0: snapshot(0, FULL)}, sweep=sweep_st,
                                    note="test origin (ROM)"))
                    info["origin"] = True
                    started = True
                    continue
                if not started:
                    continue
                if 0x288 <= a <= 0x28F and d & GONOW:
                    b = a - 0x288
                    gos.append(dict(seq=None, t=t, blocks={b: snapshot(b, d & FULL)}, sweep=None, note=s[3]))
                    last_go = len(gos) - 1
                elif a == A_SWEEP_COMMIT and d & GONOW:
                    gos.append(dict(seq=None, t=t, blocks={}, sweep=sweep_st, note=s[3]))
                    last_go = len(gos) - 1
                elif a == A_MG_TARGET:
                    masters.append((t, "mg_target", s32(d)))
                elif a == A_MG_RATE:
                    masters.append((t, "mg_rate", s32(d)))
                elif a == A_G_CTRL:
                    masters.append((t, "g_ctrl", d & 31))
                else:
                    stage_write(a, d)
            elif s[0] == "Q" and ok:
                a, v = s[1], r[1] & MASK32
                note = s[2] if len(s) > 2 else ""
                if a == A_GO_SEQ:
                    if note.startswith("GO_SEQ before the test origin"):
                        origin_g0 = v
                    elif note.startswith("GO_SEQ of this GO") and last_go is not None:
                        gos[last_go]["seq"] = v
                        last_go = None
                    elif note.startswith("status"):
                        st_batch = dict(go_seq=v, i=i)
                elif a == A_APPLIED:
                    if note.startswith("status") and st_batch.get("i") == i - 1:
                        st_batch["applied"] = v
                elif a == A_APPLIED_SAMPLE:
                    # trustworthy: the status batch saw nothing pending, or the read follows the APPLY
                    # of this controller's GO (Lab RH002), when nothing else can be pending
                    if note.startswith("status") and st_batch.get("i") == i - 2 and \
                            st_batch.get("go_seq") == st_batch.get("applied"):
                        sample_of_seq.setdefault(st_batch["applied"], v)
                    elif note.startswith("APPLIED_SAMPLE of GO"):
                        try:
                            sample_of_seq.setdefault(int(note.split()[3]) & MASK32, v)
                        except (IndexError, ValueError):
                            info["unknown_reads"] += 1
        if not gos:
            raise ValueError("the log has no test origin (Test origin must be pressed first, ruling 2026-10-14)")
        # landings: exact where APPLIED_SAMPLE is known, else from the host time
        pts = [(g["t"], sample_of_seq[g["seq"]]) for g in gos if g["seq"] in sample_of_seq]
        fit = fit_clock(pts)
        L = []
        for g in gos:
            if g["seq"] in sample_of_seq:
                n, ex = sample_of_seq[g["seq"]], True
            else:
                n, ex = int(round(fit[0] * g["t"] + fit[1])), False
            L.append(Landing(n, g["blocks"], g["sweep"], g["seq"], ex, g["t"], g["note"]))
        # landings must be increasing in sweep; an estimate may not pass an exact neighbour
        for k in range(1, len(L)):
            if L[k].n <= L[k - 1].n:
                L[k].n = L[k - 1].n + 1
        Ms = [Master(int(round(fit[0] * t + fit[1])) + 1, w, v, False, t) for t, w, v in masters]
        Ms = [m for m in Ms if m.n >= L[0].n]
        org = doc.get("origin") or {}
        info.update(gos=len(L), exact=sum(x.exact for x in L), clock_us_per_sample=None if not fit[0] else 1 / fit[0],
                    fit_points=len(pts), fit_rms_samples=fit[2], fit=(fit[0], fit[1]))
        g_ctrl0 = org.get("g_ctrl", 0)
        return cls(L, Ms, g_dip=g_dip, mg_target0=org.get("mg_target", 0),
                   mg_rate0=org.get("mg_rate", M.MG_RATE_DEFAULT), g_ctrl0=g_ctrl0, info=info)

    # ---- state at a sweep --------------------------------------------------------------------------
    def segments(self, n_end):
        """Yield (n0, n1, play, st, landing) from the first landing to n_end: st[b] holds the slots of
        block b valid for sweep n0 (before it plays). The landing at n1 (or None) follows the segment."""
        st = [None] * 8
        rt = [3] * 8
        play = []
        Ls = self.landings
        k = 0
        n = Ls[0].n
        while k < len(Ls) and Ls[k].n <= n:
            st, rt, play = self._land(Ls[k], st, rt, play)
            k += 1
        while n < n_end:
            n1 = min(Ls[k].n if k < len(Ls) else n_end, n_end)
            yield n, n1, list(play), [None if x is None else list(x) for x in st], list(rt)
            for b in play:
                if st[b] is not None:
                    advance(st[b], n1 - n)
            n = n1
            while k < len(Ls) and Ls[k].n <= n:
                st, rt, play = self._land(Ls[k], st, rt, play)
                k += 1

    @staticmethod
    def _land(L, st, rt, play):
        for b, (mask, vals, r) in L.blocks.items():
            if st[b] is None:
                st[b] = [0] * 16
            for i in range(16):
                if i not in (13, 14) and mask >> i & 1:
                    st[b][i] = s32(vals[i])
            if mask >> 16 & 1:
                rt[b] = r & 3
        if L.sweep is not None:
            play = sweep_list(L.sweep)
        return st, rt, play

    def master_track(self, n0, n1):
        """Per sweep n in [n0, n1): MG used by sweep n (Q6.26) and G of the strobe that closes sweep n."""
        n = np.arange(n0, n1, dtype=np.int64)
        return self.mg_at(n), self.g_at(n)

    def _mg_pieces(self):
        """MG (Output.strobe): strobe n steps MG toward the target effective at strobe n; the new value is the
        MG of sweep n. Pieces (start, MG of sweep start-1, target, rate) between MG writes."""
        if getattr(self, "_mgp", None) is None:
            ms = [m for m in self.masters if m.what in ("mg_target", "mg_rate")]
            mg_t, mg_r, prev, n = self.mg_target0, self.mg_rate0, self.mg0, self.n_start
            st, pv, tg, rt = [], [], [], []
            k = 0
            while True:
                while k < len(ms) and ms[k].n <= n:
                    if ms[k].what == "mg_target":
                        mg_t = ms[k].value
                    else:
                        mg_r = ms[k].value
                    k += 1
                tgt, rate = min(mg_t, 0), max(mg_r, 0)
                st.append(n); pv.append(prev); tg.append(tgt); rt.append(rate)
                if k >= len(ms):
                    break
                nxt = max(ms[k].n, n + 1)
                prev = int(ramp(prev, tgt, rate, np.array([nxt - n]))[0])
                n = nxt
            self._mgp = tuple(np.array(x, np.int64) for x in (st, pv, tg, rt))
        return self._mgp

    def mg_at(self, n):
        st, pv, tg, rt = self._mg_pieces()
        n = np.asarray(n, np.int64)
        i = np.clip(np.searchsorted(st, n, "right") - 1, 0, len(st) - 1)
        steps = np.maximum(n - st[i] + 1, 0) * rt[i]
        p, t = pv[i], tg[i]
        return np.where(t > p, np.minimum(p + steps, t), np.where(t < p, np.maximum(p - steps, t), t))

    def g_at(self, n):
        """G of the strobe n + 1, which closes sweep n (G_CTRL as written by then)."""
        gs = [m for m in self.masters if m.what == "g_ctrl"]
        g_of = lambda gc: gc & 15 if gc & 0x10 else self.g_dip
        n = np.asarray(n, np.int64)
        if not gs:
            return np.full(n.shape, g_of(self.g_ctrl0), np.int64)
        at = np.array([m.n - 1 for m in gs], np.int64)
        val = np.array([g_of(self.g_ctrl0)] + [g_of(m.value) for m in gs], np.int64)
        return val[np.searchsorted(at, n, "right")]


def ramp(x0, tgt, rate, j):
    """x after j steps of step_toward(x, tgt, rate) (the oracle's glide law, closed form)."""
    d = tgt - x0
    if rate <= 0 or d == 0:
        return np.full(len(j), x0, np.int64) if d else np.full(len(j), tgt, np.int64)
    j = np.asarray(j, np.int64)
    if d > 0:
        return np.minimum(x0 + j * rate, tgt).astype(np.int64)
    return np.maximum(x0 - j * rate, tgt).astype(np.int64)


def advance(s, m):
    """Slots of a block after it played m sweeps (Reference.sample, closed form)."""
    if m <= 0:
        return s
    s[S_PH0] = s32(s[S_PH0] + m * s[S_OM0])
    s[S_PHD1] = s32(s[S_PHD1] + m * s[S_OMD1])
    s[S_PHD2] = s32(s[S_PHD2] + m * s[S_OMD2])
    s[S_LP] = int(ramp(s[S_LP], s[S_LPT], s[S_LE0], np.array([m]))[0]) if s[S_LE0] >= 0 else \
        s[S_LP] + m * max(-s[S_LE0], 0)
    return s


def fit_clock(pts):
    """Straight line sweep = a * t_us + b through (t_us, sweep) pairs; (a, b, rms residual in sweeps)."""
    if not pts:
        return (FS / 1e6, 0.0, None)
    t = np.array([p[0] for p in pts], float)
    n = np.array([p[1] for p in pts], float)
    if len(pts) == 1 or np.ptp(t) < 1e5:
        a = FS / 1e6
        b = float(np.median(n - a * t))
    else:
        a, b = np.polyfit(t, n, 1)
    res = n - (a * t + b)
    return (float(a), float(b), float(np.sqrt(np.mean(res ** 2))))


# ============================================================================
# Exact arithmetic (numpy int64), as l1_model.py and the oracle
# ============================================================================
_T = np.array(O._T, np.int64)
_C1, _C2 = int(O._C1), int(O._C2)
SIN_C = [int(x) for x in M.SIN_C]


def tz(x, sh):
    return np.where(x >= 0, x >> sh, -((-x) >> sh))


def exp2_q131(Lq):
    """The oracle's exp2_q131, vectorized: Lq (Q.30, int64) -> Q1.31."""
    Lq = np.asarray(Lq, np.int64)
    ip = Lq >> 30
    fr = Lq - (ip << 30)
    hi = fr >> 22
    lo = fr & ((1 << 22) - 1)
    p = (1 << 30) + ((_C1 * lo) >> 30) + ((_C2 * ((lo * lo) >> 30)) >> 30)
    m = (_T[hi] * p) >> 30
    sh = np.clip(-ip, 0, 62)
    out = (m << 1) >> sh
    out = np.where(Lq >= 0, (1 << 31) - 1, out)
    return np.where(Lq < -31 * (1 << 30), 0, out)


def sin_q040(phase):
    """l1_model.sin_q040, vectorized: phase (Q0.32, int64 in [0, 2^32)) -> Q0.40."""
    phase = np.asarray(phase, np.int64) & MASK32
    quad = phase >> 30
    xi = phase & ((1 << 30) - 1)
    xi = np.where(quad & 1, ((1 << 30) - 1) - xi, xi)
    u = xi >> M.SIN_U_DROP
    U = (u * u) >> M.SIN_UU_DROP
    c, sh = SIN_C, M.SIN_SH
    S5 = c[4] - tz(U * c[5], sh[5])
    S4 = c[3] - tz(U * S5, sh[4])
    S3 = c[2] - tz(U * S4, sh[3])
    S2 = c[1] - tz(U * S3, sh[2])
    S1 = c[0] - tz(U * S2, sh[1])
    v = tz(u * S1, sh[0])
    return np.where(quad & 2, -v, v)


def product_q163(a, s):
    """tz(a * s, 8) for a in [0, 2^31), |s| < 2^40, without overflow: returned as (hi, lo) with
    value = hi * 2^32 + lo, lo in [0, 2^32)."""
    sg = np.where(s < 0, -1, 1)
    m = np.abs(s)
    mh, ml = m >> 20, m & ((1 << 20) - 1)
    P = ((a * mh) << 12) + ((a * ml) >> 8)          # = (a * m) >> 8 exactly, < 2^63
    p = sg * P
    return p >> 32, p & MASK32


def window_log2_q30(st, n):
    """s_k = LS0<<10 + k LAD1<<6 + C(k,2) LAD2 (Q.30), k = 0 .. n-1 (the oracle's recurrence, closed form)."""
    k = np.arange(n, dtype=np.int64)
    return (np.int64(st[S_LS0]) << 10) + k * (np.int64(st[S_LAD1]) << 6) + (k * (k - 1) // 2) * np.int64(st[S_LAD2])


def bin_words(st, n):
    """(base phase words, frequency words) of the n bins, uint64 in [0, 2^32)."""
    k = np.arange(n, dtype=np.int64)
    C2 = k * (k - 1) // 2
    base = (st[S_PH0] % M32 + k * (st[S_PHD1] % M32) + C2 * (st[S_PHD2] % M32)) % M32
    freq = (st[S_OM0] % M32 + k * (st[S_OMD1] % M32) + C2 * (st[S_OMD2] % M32)) % M32
    return base.astype(np.int64), freq.astype(np.int64)


def pcm_of(H, Lo, g):
    """saturate(round(acc * 2^-G)) with acc = H * 2^32 + Lo exactly (l1_model.pcm_of)."""
    Lo2 = Lo + (np.int64(1) << (39 + g))
    q = Lo2 >> 32
    y = (H + q) >> (8 + g)
    clip = (y > M.PCM_MAX) | (y < M.PCM_MIN)
    return np.clip(y, M.PCM_MIN, M.PCM_MAX), clip


def render_exact(tl, n0, n1, chunk=2048):
    """PCM (int64 arrays L, R, Q1.23) of sweeps n0 .. n1-1, bit for bit, and the clip flags."""
    outL = np.zeros(n1 - n0, np.int64)
    outR = np.zeros(n1 - n0, np.int64)
    mg_arr, g_arr = tl.master_track(n0, n1)
    HL = np.zeros(n1 - n0, np.int64); LL = np.zeros(n1 - n0, np.int64)
    HR = np.zeros(n1 - n0, np.int64); LR = np.zeros(n1 - n0, np.int64)
    for a, b, play, st, rt in tl.segments(n1):
        lo, hi = max(a, n0), b
        if hi <= lo:
            continue
        for blk in play:
            s = st[blk]
            if s is None:
                continue
            N = int(s[S_N]) & 0xFFF
            base, freq = bin_words(s, N)
            win = window_log2_q30(s, N)
            for c0 in range(lo, hi, chunk):
                c1 = min(c0 + chunk, hi)
                j = np.arange(c0 - a, c1 - a, dtype=np.int64)          # sweeps this block played in the segment
                ph = (base[:, None] + (j[None, :] % M32) * freq[:, None]) & MASK32
                sn = sin_q040(ph)
                LP = ramp(s[S_LP], s[S_LPT], s[S_LE0], j) if s[S_LE0] >= 0 else s[S_LP] + j * 0
                lvl = (LP << 4) + (mg_arr[c0 - n0:c1 - n0] << 4)
                amp = exp2_q131(win[:, None] + lvl[None, :])
                h, l = product_q163(amp, sn)
                hs, ls = h.sum(axis=0), l.sum(axis=0)
                sl = slice(c0 - n0, c1 - n0)
                if rt[blk] & 1:
                    HL[sl] += hs; LL[sl] += ls
                if rt[blk] & 2:
                    HR[sl] += hs; LR[sl] += ls
    clipL = np.zeros(n1 - n0, bool); clipR = np.zeros(n1 - n0, bool)
    for g in np.unique(g_arr):
        m = g_arr == g
        outL[m], clipL[m] = pcm_of(HL[m], LL[m], int(g))
        outR[m], clipR[m] = pcm_of(HR[m], LR[m], int(g))
    return outL, outR, clipL, clipR


# ============================================================================
# Float rendering at any sample instants (fast)
# ============================================================================
def render_float(tl, t0, dt, count, chunk=2048, only_blocks=None, dtype=np.float64):
    """The sound (L, R) in full-scale units at sweep positions t0 + m*dt, m = 0 .. count-1 (float).
    A board sweep n is the sample at position n; between sweeps the bins are continuous sinusoids (an ideal
    DAC), their amplitudes held from the sweep before. only_blocks: render these blocks only (band templates).
    Per block and segment one matrix of cos/sin (bins x chunk) is made once; each chunk is then two products."""
    outL = np.zeros(count, dtype)
    outR = np.zeros(count, dtype)
    if count <= 0:
        return outL, outR
    t_end = t0 + dt * (count - 1)
    n_hi = int(math.floor(t_end)) + 2

    def idx_of(x):                       # first m with t0 + m dt >= x
        return int(min(max(math.ceil((x - t0) / dt - 1e-9), 0), count))

    for a, b, play, st, rt in tl.segments(n_hi):
        if b <= t0 or a > t_end:
            continue
        m0, m1 = idx_of(a), idx_of(b)
        if m1 <= m0:
            continue
        mg_seg = tl.mg_at(np.array([max(a, int(t0)), max(min(b, n_hi) - 1, a)]))
        for blk in play:
            s = st[blk]
            if s is None or (only_blocks is not None and blk not in only_blocks):
                continue
            N = int(s[S_N]) & 0xFFF
            base, freq = bin_words(s, N)
            fsig = np.where(freq >= M32 // 2, freq - M32, freq).astype(float) / M32     # cycles per sweep
            win = window_log2_q30(s, N)
            gliding = s[S_LE0] > 0 and s[S_LP] != s[S_LPT]
            mg_const = mg_seg[0] == mg_seg[1] and np.all(tl.mg_at(np.array([a, b - 1])) == mg_seg[0])
            # the separable path's reference level: with MG only when MG is constant over the segment (RH002:
            # a segment starting at MG mute, -2^31, would make amp0 integer 0, and the per-sample factor of a
            # rising MG would then multiply 0)
            lvl0 = (int(s[S_LP]) << 4) + ((int(mg_seg[0]) << 4) if mg_const else 0)
            amp0 = exp2_q131(win + lvl0).astype(float) / 2 ** 31
            top = (max(int(s[S_LP]), int(s[S_LPT])) << 4) + 0
            separable = int(win.max()) + top < 0
            mm = np.arange(chunk, dtype=float) * dt
            arg = 2 * np.pi * fsig[:, None] * mm[None, :]
            Cm, Sm = np.cos(arg), np.sin(arg)
            del arg
            for c0 in range(m0, m1, chunk):
                c1 = min(c0 + chunk, m1)
                M_ = c1 - c0
                p0 = t0 + c0 * dt - a                               # sweeps since the segment start
                j0 = int(math.floor(p0))
                frac0 = p0 - j0
                w0 = (base + (j0 % M32) * freq) % M32               # exact phase words at sweep a + j0
                phi = 2 * np.pi * (w0.astype(float) / M32 + fsig * frac0)
                sa, ca = np.sin(phi), np.cos(phi)
                if (not gliding and mg_const) or separable:
                    x = (amp0 * sa) @ Cm[:, :M_] + (amp0 * ca) @ Sm[:, :M_]
                    if not (not gliding and mg_const):
                        jj = np.floor(p0 + np.arange(M_) * dt).astype(np.int64)
                        LP = ramp(s[S_LP], s[S_LPT], s[S_LE0], jj)
                        mgv = tl.mg_at(a + jj)
                        x = x * np.exp2(((LP << 4) + (mgv << 4) - lvl0).astype(float) / 2 ** 30)
                else:
                    jj = np.floor(p0 + np.arange(M_) * dt).astype(np.int64)
                    LP = ramp(s[S_LP], s[S_LPT], s[S_LE0], jj)
                    mgv = tl.mg_at(a + jj)
                    amp = exp2_q131(win[:, None] + ((LP << 4) + (mgv << 4))[None, :]).astype(float) / 2 ** 31
                    x = np.sum(amp * (sa[:, None] * Cm[:, :M_] + ca[:, None] * Sm[:, :M_]), axis=0)
                if rt[blk] & 1:
                    outL[c0:c1] += x
                if rt[blk] & 2:
                    outR[c0:c1] += x
    # 2^-G of the strobe that closes the sweep; saturation at full scale
    for c0 in range(0, count, 1 << 20):
        c1 = min(c0 + (1 << 20), count)
        g = tl.g_at(np.floor(t0 + np.arange(c0, c1) * dt).astype(np.int64))
        sc = np.exp2(-g.astype(float))
        outL[c0:c1] = np.clip(outL[c0:c1] * sc, -1.0, 1.0 - 2 ** -23)
        outR[c0:c1] = np.clip(outR[c0:c1] * sc, -1.0, 1.0 - 2 ** -23)
    return outL, outR


# ============================================================================
# Self-test: against sweep_sim.Reference -> l1_model, and float against exact
# ============================================================================
def _reference_pcm(tl, n_end):
    """The chain cosim_switch.py checks the RTL with: sweep_sim.Reference + l1_model.Output."""
    sys.path.insert(0, os.path.normpath(os.path.join(TOOLS, "..", "..", "tools")))
    import sweep_sim as SS
    ref = SS.Reference(O.step_toward)
    out = M.Output(g=tl.g_dip, mg_target=tl.mg_target0, mg_rate=tl.mg_rate0)
    out.mg = tl.mg0
    gc = tl.g_ctrl0
    by_n = {}
    for L in tl.landings:
        by_n.setdefault(L.n, []).append(L)
    ms = list(tl.masters)
    n0 = tl.landings[0].n
    pcm = []
    mg_open = out.mg
    # sweep n0 - 1 is silent (nothing played); the GO landing at n0 is taken at strobe n0 - 1
    for n in range(n0 - 1, n_end):
        go = None
        if n + 1 in by_n:
            blocks, sweep = {}, None
            for L in by_n[n + 1]:
                for b, (mask, vals, rt) in L.blocks.items():
                    blocks[b] = (mask, [s32(v) for v in vals], rt)
                if L.sweep is not None:
                    sweep = L.sweep
            go = dict(blocks=blocks, sweep=sweep)
        Nplay = [ref.blk[b][0] for b in range(8)]
        obs = ref.sample(go)
        pk = [(list(bun), Nplay[b]) for b, bun in obs]
        # strobe n + 1 closes sweep n: the master values effective at strobe n + 1
        for m in [m for m in ms if m.n == n + 1]:
            if m.what == "mg_target": out.mg_target = m.value
            elif m.what == "mg_rate": out.mg_rate = m.value
            else: gc = m.value
        out.g = gc & 15 if gc & 0x10 else tl.g_dip
        al, ar = M.sweep_acc(pk, mg_open) if n >= n0 else (0, 0)
        bank = out.strobe(al, ar, mg_open)
        mg_open = out.mg
        if n >= n0:
            pcm.append(bank)
    return pcm


def random_timeline(rng, n_go=8, span=160):
    q26 = 1 << 26
    n = 1000 + rng.randrange(1000)
    Ls, Ms = [], []
    known = set()

    def rand_slots(N):
        v = [0] * 16
        v[S_N] = N
        v[S_LP] = rng.randrange(-6 * q26, 0) if rng.random() < 0.8 else rng.randrange(-q26 // 4, 0)
        v[S_LPT] = rng.choice([v[S_LP], rng.randrange(-8 * q26, 0)])
        v[S_LE0] = rng.choice([0, 13933, rng.randrange(0, q26 // 64)])
        gamma = 10 ** rng.uniform(-6, -2)
        ls0, lad1, lad2, _ = O.gaussian_slots(N, gamma)
        v[S_LS0], v[S_LAD1], v[S_LAD2] = ls0 + rng.randrange(-q26 // 64, q26 // 64), lad1, lad2
        for i in (S_PH0, S_PHD1, S_PHD2):
            v[i] = s32(rng.randrange(M32))
        v[S_OM0] = round(rng.uniform(40, 6000) * M32 / FS)
        v[S_OMD1] = round(rng.uniform(0.01, 30) * M32 / FS)
        v[S_OMD2] = rng.choice([0, round(rng.uniform(-0.01, 0.01) * M32 / FS)])
        return v

    play = []
    for k in range(n_go):
        blocks, sweep = {}, None
        if k == 0:
            Ns = [rng.choice([32, 40, 64]) for _ in range(3)]
            for b, N in enumerate(Ns):
                blocks[b] = (FULL, rand_slots(N), rng.choice([1, 2, 3]))
                known.add(b)
            play = [0, 1, 2]
            sweep = 3 | 0 << 4 | 1 << 7 | 2 << 10
        else:
            r = rng.random()
            b = rng.randrange(4)
            if r < 0.35 or b not in known:
                blocks[b] = (FULL, rand_slots(rng.choice([32, 48, 64])), rng.choice([1, 2, 3]))
                known.add(b)
            elif r < 0.7:
                mask = rng.choice([0x1C00, 0x0220, (1 << 3) | (1 << 4) | (1 << 15), 1 << 16])
                blocks[b] = (mask, rand_slots(48), rng.choice([1, 2, 3]))
            if rng.random() < 0.4:
                play = rng.sample(sorted(known), rng.randrange(1, len(known) + 1))
                sweep = len(play) | sum(p << (4 + 3 * i) for i, p in enumerate(play))
        Ls.append(Landing(n, blocks, sweep, seq=k, note=f"random {k}"))
        if rng.random() < 0.4:
            Ms.append(Master(n + rng.randrange(1, span), rng.choice(["mg_target", "g_ctrl", "mg_rate"]), 0))
            m = Ms[-1]
            m.value = (rng.randrange(-4 * q26, 1) if m.what == "mg_target" else
                       rng.choice([0, 0x10 | rng.randrange(0, 9)]) if m.what == "g_ctrl" else
                       rng.choice([13933, 200000, q26]))
        n += rng.randrange(3, span)
    return Timeline(Ls, Ms, g_dip=rng.choice([4, 8, 12]), mg0=0), n + rng.randrange(5, span)


def selftest(cases=12, seed=1, verbose=True):
    rng = random.Random(seed)
    lines, ok_all = [], True
    # 1. the vectorized primitives against the scalar originals
    r = np.random.default_rng(seed)
    Lq = np.concatenate([r.integers(-40 << 30, 1 << 30, 20000), np.array([0, -1, -31 << 30, (-31 << 30) - 1, 5])])
    e1 = np.array_equal(exp2_q131(Lq), np.array([O.exp2_q131(int(x)) for x in Lq]))
    ph = np.concatenate([r.integers(0, M32, 20000), np.array([0, 1 << 30, 1 << 31, 3 << 30, M32 - 1])])
    e2 = np.array_equal(sin_q040(ph), np.array([M.sin_q040(int(x)) for x in ph]))
    a = r.integers(0, 1 << 31, 20000)
    sv = np.array([M.sin_q040(int(x)) for x in r.integers(0, M32, 20000)])
    h, l = product_q163(a, sv)
    e3 = all((int(hh) << 32) + int(ll) == M.product_q163(int(aa), int(ss)) for hh, ll, aa, ss in zip(h, l, a, sv))
    lines.append(f"  primitives vs the scalar originals (exp2_q131 of the oracle, sin_q040, product_q163): "
                 f"{e1} / {e2} / {e3} over 20,005 / 20,005 / 20,000 values")
    ok_all &= e1 and e2 and e3
    # 2. render_exact against Reference -> l1_model, random timelines
    tot = eq = 0
    fl_max = 0
    t0 = time.time()
    for c in range(cases):
        tl, n_end = random_timeline(rng)
        ref = _reference_pcm(tl, n_end)
        L, R, _, _ = render_exact(tl, tl.n_start, n_end)
        got = list(zip(L.tolist(), R.tolist()))
        want = [tuple(x) for x in ref]
        tot += len(want)
        eq += sum(g == w for g, w in zip(got, want))
        if got != want:
            bad = next(i for i, (g, w) in enumerate(zip(got, want)) if g != w)
            lines.append(f"  case {c}: first difference at sweep {tl.n_start + bad}: exact {got[bad]} / reference {want[bad]}")
        fL, fR = render_float(tl, tl.n_start, 1.0, n_end - tl.n_start)
        d = max(np.max(np.abs(fL * 2 ** 23 - L)), np.max(np.abs(fR * 2 ** 23 - R)))
        fl_max = max(fl_max, float(d))
    ok2 = eq == tot
    ok3 = fl_max <= 8.0
    lines.append(f"  render_exact vs sweep_sim.Reference -> l1_model.Output: {eq}/{tot} samples (L, R) equal over "
                 f"{cases} random timelines (full and partial GOs, glides, chirps, sweep changes, MG and G writes)")
    lines.append(f"  render_float vs render_exact: max |difference| {fl_max:.3f} LSB of 24 bits (<= 8 required: the Maclaurin core is within 2^-24 of sin per bin, the float sum is not)")
    lines.append(f"  ({time.time() - t0:.0f} s)")
    ok_all &= ok2 and ok3
    # 3. the presets' sizes (N up to 1,008 in one sweep), against the same chain
    pre = os.path.join(HERE, "presets")
    eq = tot = 0
    names = [n for n in ("dirichlet_scale", "chirp_bloom", "lab_t3_single", "lab_t4_pair")
             if os.path.exists(os.path.join(pre, n + ".json"))]
    for name in names:
        d = json.load(open(os.path.join(pre, name + ".json")))
        sw = d["sweep"]
        w = len(sw) | sum(b << (4 + 3 * i) for i, b in enumerate(sw))
        Ls = [Landing(5000, {b["b"]: (FULL, [s32(x) for x in b["slots"]], b["rtout"]) for b in d["blocks"]}, w, 1),
              Landing(5000 + 37, {sw[0]: (0x1C00, [s32(x) for x in d["blocks"][sw[0]]["slots"]], 3)}, None, 2)]
        g = d["master"]["g_ctrl"]
        tl = Timeline(Ls, [], g_dip=12, g_ctrl0=g)
        n_end = 5000 + 60
        ref = _reference_pcm(tl, n_end)
        L, R, _, _ = render_exact(tl, tl.n_start, n_end)
        tot += len(ref)
        eq += sum(tuple(x) == (l, r) for x, l, r in zip(ref, L.tolist(), R.tolist()))
    ok4 = eq == tot
    lines.append(f"  render_exact vs the same chain on the presets {', '.join(names)} (up to 1,008 bins a sweep): "
                 f"{eq}/{tot} samples equal")
    ok_all &= ok4
    # 4. a landing in a mute, MG rising after it (RH002; reports/lab_board.md D7): render_float against
    #    render_exact, and render_exact against the reference chain
    d = json.load(open(os.path.join(pre, "lab_t3_single.json")))
    b0 = d["blocks"][0]
    sl = [s32(x) for x in b0["slots"]]
    sl[S_LP] = sl[S_LPT] = -3 << 26                      # low enough for render_float's separable path
    tl = Timeline([Landing(1000, {b0["b"]: (FULL, sl, 3)}, 1 | b0["b"] << 4, 1)],
                  [Master(1100, "mg_target", 0), Master(1100, "mg_rate", 1 << 21)],
                  g_dip=12, mg0=-(1 << 31), mg_target0=-(1 << 31), g_ctrl0=d["master"]["g_ctrl"])
    n_end = 5000
    ref = _reference_pcm(tl, n_end)
    L, R_, _, _ = render_exact(tl, tl.n_start, n_end)
    e5 = all(tuple(x) == (l, r) for x, l, r in zip(ref, L.tolist(), R_.tolist()))
    fL, fR = render_float(tl, tl.n_start, 1.0, n_end - tl.n_start)
    d5 = max(float(np.max(np.abs(fL * 2 ** 23 - L))), float(np.max(np.abs(fR * 2 ** 23 - R_))))
    ok5 = e5 and d5 <= 8.0 and int(np.abs(L).max()) > 0
    lines.append(f"  a landing in a mute (MG -2^31), MG rising after it: render_exact = reference {e5}; "
                 f"render_float max |difference| {d5:.3f} LSB (peak {int(np.abs(L).max())} LSB)")
    ok_all &= ok5
    return ok_all, lines


# ============================================================================
def write_wav(path, L, R, bits=24):
    """Stereo WAV from int PCM (Q1.23) arrays."""
    x = np.stack([L, R], axis=1).astype(np.int64)
    if bits == 16:
        x = x >> 8
        data = x.astype("<i2").tobytes()
    else:
        b = (x & 0xFFFFFF).astype("<u4").view(np.uint8).reshape(-1, 4)[:, :3]
        data = b.tobytes()
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(bits // 8)
        w.setframerate(FS)
        w.writeframes(data)


def main():
    ap = argparse.ArgumentParser(description="lab_render: the board's sound at its real time from a step log")
    ap.add_argument("log", nargs="?")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--cases", type=int, default=12)
    ap.add_argument("--wav", default=None)
    ap.add_argument("--exact", action="store_true", help="render bit for bit (slower)")
    ap.add_argument("--from", dest="t_from", type=float, default=0.0, help="seconds after the test origin")
    ap.add_argument("--to", dest="t_to", type=float, default=None)
    a = ap.parse_args()
    if a.selftest:
        ok, lines = selftest(a.cases)
        print("lab_render selftest — evidence class ORACLE (the chain cosim_switch.py checks the RTL with)")
        print("\n".join(lines))
        print(f"lab_render selftest: {'PASS' if ok else 'FAIL'}")
        sys.exit(0 if ok else 1)
    tl = Timeline.from_log(Timeline.load(a.log))
    print(f"lab_render: {tl.info}")
    for p in tl.problems:
        print("  problem:", p)
    last = tl.landings[-1].n + 10 * FS
    n0 = tl.n_start + int(a.t_from * FS)
    n1 = tl.n_start + int(a.t_to * FS) if a.t_to is not None else last
    if a.exact:
        L, R, cl, cr = render_exact(tl, n0, n1)
    else:
        fl, fr = render_float(tl, n0, 1.0, n1 - n0)
        L, R = np.round(fl * 2 ** 23).astype(np.int64), np.round(fr * 2 ** 23).astype(np.int64)
    print(f"  sweeps {n0} .. {n1}: peak L {np.abs(L).max()}, R {np.abs(R).max()}")
    if a.wav:
        write_wav(a.wav, L, R)
        print(f"  -> {a.wav}")


if __name__ == "__main__":
    main()
