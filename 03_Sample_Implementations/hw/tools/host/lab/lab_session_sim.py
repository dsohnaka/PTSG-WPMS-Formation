#!/usr/bin/env python3
# ============================================================================
# lab_session_sim.py — OUTSIDE WPMS: a scripted board session of the Lab, in
# virtual time, for the self-test of analyze_lab_recording.py (LAB_BOARD_PLAN
# _2026-12-16 §5 B0 item 4). Nothing here talks to a board.
#
#   * VirtualBoard: the switch as the Lab sees it through the bridge, at the
#     transaction level (staging, COMMIT and SWEEP_COMMIT go-now, TEST_ORIGIN
#     with the ROM's list, the master words, the status words), on a sample
#     clock of its own (the host's clock runs `skew_ppm` apart). It keeps the
#     TRUTH: every GO with the sweep it lands on, every master write.
#   * the Lab's own controller (wpms_lab_ctl.LabController, unchanged) drives it
#     through a stand-in of the bridge client, with time.monotonic() replaced by
#     a virtual clock: one transaction 0.3 .. 0.5 ms (a few of 3 ms).
#   * session(): the takes of the session sheet (plan §4, with the B0 additions):
#     T0 .. T8 in order, as the architect would play them; its step log is a
#     real Lab step log (wpms_ctl step log 1).
#   * synthesize(): the recording: the truth rendered by lab_render (float) at
#     the recorder's instants (a clock `ppm` apart), the soft mute of T0, a gain,
#     the 250 Hz comb, white noise; option A: the board's PCM itself, bit-exact
#     where E-BIT looks.
# License: MIT (Layer 3 tooling; not part of the WPMS design).
# ----------------------------------------------------------------------------
# REVISION HISTORY(RH)
# 001 2026-12-18       Claude Code   Add : First version (LAB_BOARD_PLAN_2026-12-16 §5 B0).
# 002 2026-12-23       Claude Code   Add : session(t6_steps=, t7_back=) for the two self-test cases of
#                                          LAB_B2_BRIEF_2026-12-22 §3: Raw typed in steps between T6's p = 1 hold
#                                          and its Raw hold; T7 returning to G = 9 after G = 6. Off by default:
#                                          the B0 session is unchanged.
# 003 2026-12-23       Claude Code   Add : session(t8_stereo=): T8 opens with the stereo part, steps 1 to 5 of
#                                          LAB_B2_ADDENDUM_T8_STEREO_2026-12-22 §1; skip= takes "T2" too (a
#                                          session of T1 and T8 only); synthesize(chain=): the chain's response. Off by default: the older sessions are
#                                          unchanged.
# 004 2026-12-24       Claude          Add : synthesize(drift=(amp, tau)): the recorder's clock drifts against the
#                                          board's beyond a straight line, as on 2026-12-22 (reports/lab_board.md
#                                          D6): the recording is late by amp * exp(-t / tau) samples more, t from
#                                          its start. Off by default: the older cases are unchanged.
# ============================================================================
import json, math, os, random, sys

import numpy as np

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lab_render as R                   # noqa: E402
import wpms_lab_ctl as LC                # noqa: E402
C = LC.C                                 # ../gui/wpms_ctl.py
FS = R.FS
M32 = R.M32
PRESETS = os.path.join(HERE, "presets")


class VirtualTime:
    def __init__(self):
        self.t = 0.0

    def monotonic(self):
        return self.t

    def sleep(self, d):
        self.t += d

    def time(self):
        return self.t


class VirtualBoard:
    """The switch through the bridge, transaction by transaction; GOs land 2 sweeps after their EXEC."""

    def __init__(self, vt, rng, skew_ppm=37.0, n_power_on=48_000 * 100, nmax=1008):
        self.vt, self.rng, self.skew = vt, rng, skew_ppm * 1e-6
        self.nmax = nmax
        self.shadow = [0] * 128
        self.rtout = [3] * 8
        self.sweep_st = 0
        self.go_seq = self.applied_seq = 0
        self.applied_sample = 0
        self.pending = []                         # (seq, n_land)
        self.mg_target, self.mg_rate, self.g_ctrl, self.clip = 0, 0, 0, 0
        self.truth = []                           # Landing
        self.masters = []                         # Master
        self.n_base = n_power_on
        self.reject0 = 0
        self._origin(n_power_on - 3)              # the ROM's origin after the power-on reset

    def n_now(self):
        return self.n_base + int(math.floor(self.vt.t * FS * (1 + self.skew)))

    def _fire(self, blocks, sweep, note):
        self.go_seq = (self.go_seq + 1) & 0xFFFFFFFF
        n_land = self.n_now() + 2
        self.pending.append((self.go_seq, n_land))
        self.truth.append(R.Landing(n_land, blocks, sweep, self.go_seq, True, int(self.vt.t * 1e6), note))

    def _origin(self, at=None):
        for a, d, _ in R.ROM.rom_list(self.nmax):
            if 0x200 <= a <= 0x27F:
                self.shadow[a - 0x200] = d
            elif 0x280 <= a <= 0x287:
                self.rtout[a - 0x280] = d & 3
            elif a == R.A_SWEEP:
                self.sweep_st = d
            elif a == R.A_MG_TARGET:
                self.mg_target = R.s32(d)
                self.masters.append(R.Master(self.n_now() + 1, "mg_target", self.mg_target, True))
        blk = {0: (R.FULL, [R.s32(x) for x in self.shadow[0:16]], self.rtout[0])}
        self._fire(blk, self.sweep_st, "test origin (ROM)")

    def _advance(self):
        n = self.n_now()
        while self.pending and self.pending[0][1] <= n:
            seq, nl = self.pending.pop(0)
            self.applied_seq, self.applied_sample = seq, nl

    def _dur(self):
        r = self.rng.random()
        return 0.003 if r < 0.004 else 0.0003 + 0.0002 * self.rng.random()

    def op(self, kind, a, d=0):
        dt = self._dur()
        self.vt.t += dt
        self._advance()
        us = int(dt * 1e6)
        if kind == "R":
            return ("OK", self.read(a) & 0xFFFFFFFF, 0, us)
        self.write(a, d & 0xFFFFFFFF)
        return ("OK", d & 0xFFFFFFFF, 0, us)

    def write(self, a, d):
        if 0x200 <= a <= 0x27F:
            self.shadow[a - 0x200] = d
        elif 0x280 <= a <= 0x287:
            self.rtout[a - 0x280] = d & 3
        elif 0x288 <= a <= 0x28F and d >> 31 & 1:
            b = a - 0x288
            self._fire({b: (d & R.FULL, [R.s32(x) for x in self.shadow[16 * b:16 * b + 16]], self.rtout[b])},
                       None, f"COMMIT[{b}] go-now")
        elif a == R.A_SWEEP:
            self.sweep_st = d
        elif a == R.A_SWEEP_COMMIT and d >> 31 & 1:
            self._fire({}, self.sweep_st, "SWEEP_COMMIT go-now")
        elif a == R.A_ORIGIN and d & 1:
            self._origin()
        elif a in (R.A_MG_TARGET, R.A_MG_RATE, R.A_G_CTRL):
            what = {R.A_MG_TARGET: "mg_target", R.A_MG_RATE: "mg_rate", R.A_G_CTRL: "g_ctrl"}[a]
            v = d & 31 if a == R.A_G_CTRL else R.s32(d)
            setattr(self, what, v)
            self.masters.append(R.Master(self.n_now() + 1, what, v, True))
        elif a == 0x016:
            self.clip &= ~d

    def read(self, a):
        if 0x200 <= a <= 0x27F:
            return self.shadow[a - 0x200]
        return {0x000: 0x5750_4D53, 0x002: 0x2003_F081, 0x009: self.go_seq, 0x00A: self.applied_seq,
                0x00B: self.applied_sample, 0x010: self.mg_target, 0x011: self.mg_rate, 0x012: self.mg_target,
                0x013: self.g_ctrl, 0x014: self.g_ctrl & 15 if self.g_ctrl & 0x10 else 12, 0x016: self.clip,
                0x030: self.reject0, R.A_SWEEP: self.sweep_st}.get(a, 0)

    def timeline(self, from_seq=None, g_dip=12):
        L = [x for x in self.truth if from_seq is None or x.seq >= from_seq]
        n0 = L[0].n
        return R.Timeline(L, [m for m in self.masters if m.n >= n0], g_dip=g_dip)


class StandinBridge:
    """The bridge client's interface (wpms_ctl.Bridge) on a VirtualBoard."""

    def __init__(self, board):
        self.board = board

    def connect(self):
        return self

    def close(self):
        pass

    def write(self, addr, data):
        return self.board.op("W", addr, data)

    def read(self, addr):
        return self.board.op("R", addr)

    def batch(self, ops):
        R_ = [self.board.op(o[0], o[1], o[2] if o[0] == "W" else 0) for o in ops]
        return R_, sum(x[3] for x in R_)

    def ping(self):
        return 0x5750_4D53, 0x2003_F081

    def quit(self, shutdown=False):
        return "OK"


# ---- the scripted session ----------------------------------------------------------------------------
def preset(name):
    return json.load(open(os.path.join(PRESETS, name + ".json")))


T6_RAW = dict(win_mode="raw", win_start_db=0.0, win_slope_db=-0.4, win_curv_db=0.0035)


def session(seed=1, skip=(), skew_ppm=37.0, t2_preset="lab_t2_scale_g9", free_s=120.0, t6_steps=False,
            t7_back=False, t8_stereo=False):
    """Play the session sheet's takes on a VirtualBoard. Returns (log doc, board, marks): marks are the
    virtual times of the script's own steps (T0 on/off, each take's start)."""
    rng = random.Random(seed)
    vt = VirtualTime()
    real_time = C.time
    C.time = vt                                   # the controller's clock becomes virtual
    try:
        board = VirtualBoard(vt, rng, skew_ppm)
        C.Bridge = lambda host, port: StandinBridge(board)
        ctl = LC.LabController()
        ctl.t0 = vt.t
        ctl.connect()
        marks = {}

        def run(sec):
            end = vt.t + sec
            while vt.t < end:
                if not ctl.step():
                    vt.t += 0.002

        def load(name):
            pr, notes = ctl.load_preset(preset(name))
            if pr:
                raise RuntimeError(f"preset {name}: {pr}")

        run(3.0)
        marks["T0_on"] = vt.t
        run(10.0)                                 # SW[3] = 1: the soft mute (not in the log)
        marks["T0_off"] = vt.t
        run(6.0)                                  # wait >= 5 s for MG to come back (session sheet)
        marks["T1"] = vt.t
        ctl.test_origin()
        run(60.0)
        if "T2" not in skip:
            marks["T2"] = vt.t
            load(t2_preset)
            run(40.0)
        if "T3" not in skip:
            marks["T3"] = vt.t
            load("lab_t3_single")
            run(32.0)
            marks["T3_seed"] = vt.t
            ctl.set_block(0, phase_preset="Schroeder")
            ctl.seed(0)
            run(32.0)
        if "T4" not in skip:
            marks["T4"] = vt.t
            load("lab_t4_pair")
            run(40.0)
        if "T5" not in skip:
            marks["T5"] = vt.t
            load("chirp_bloom")
            run(40.0)
        if "T6" not in skip:
            marks["T6"] = vt.t
            load("lab_t3_single")
            run(0.5)
            for k, kw in enumerate((dict(win_pos=0.0), dict(win_pos=0.5), dict(win_pos=1.0), T6_RAW)):
                if k == 3 and t6_steps:           # Raw typed in steps, as on the board (2026-12-22)
                    for kw_ in (dict(win_mode="raw", win_start_db=0.0, win_slope_db=-0.4, win_curv_db=0.0),
                                dict(win_curv_db=0.002)):
                        if ctl.set_block(0, **kw_):
                            raise RuntimeError("T6 step")
                        run(12.0)
                marks[f"T6_{k}"] = vt.t
                pr = ctl.set_block(0, **kw)
                if pr:
                    raise RuntimeError(pr)
                run(20.0)
        if "T7" not in skip:
            marks["T7"] = vt.t
            load(t2_preset)
            run(8.0)
            for g in (8, 7, 6) + ((9,) if t7_back else ()):
                ctl.set_g(g)
                run(8.0)
        marks["T8"] = vt.t
        if t8_stereo:                             # the addendum's steps 1 to 5
            def move(b, **kw):
                pr = ctl.set_block(b, **kw)
                if pr:
                    raise RuntimeError(f"T8 stereo: {pr}")
            load("lab_t8_1_center")
            run(9.0)
            marks["ST_2"] = vt.t
            move(2, chirp=2000.0)
            run(9.0)
            marks["ST_3"] = vt.t
            load("lab_t8_2_ready")
            run(4.0)
            marks["ST_4"] = vt.t
            load("lab_t8_3_start")
            run(7.3)
            marks["ST_5"] = vt.t
            move(1, chirp=2000.0001)
            run(22.0)
        # the free performance: a move every 2 .. 6 s
        end = vt.t + free_s
        while vt.t < end:
            r = rng.random()
            if r < 0.12:
                load(rng.choice(["schroeder_pad", "chirp_bloom", "lab_t3_single", t2_preset]))
            elif ctl.play:
                b = rng.choice(ctl.play)
                p = ctl.params[b]
                if r < 0.35:
                    ctl.set_block(b, level=max(-24.0, min(-6.0, p["level"] + rng.choice([-3.0, 3.0]))))
                elif r < 0.55:
                    ctl.set_block(b, f=p["f"] * rng.choice([2 ** (1 / 12), 2 ** (-1 / 12), 1.5, 2 / 3]))
                elif r < 0.65:
                    ctl.set_block(b, chirp=rng.choice([0.0, 0.0005, -0.0005]))
                elif r < 0.8:
                    ctl.set_block(b, win_pos=rng.choice([0.25, 0.5, 0.75]))
                else:
                    ctl.set_block(b, phase_preset=rng.choice(["Zero", "Schroeder", "Half-Schroeder"]))
                    ctl.seed(b)
            run(rng.uniform(2.0, 6.0))
        run(5.0)
        marks["end"] = vt.t
        doc = dict(format="wpms_ctl step log 1", note="synthetic session (lab_session_sim.py)", bridge="virtual",
                   id=ctl.id, config=ctl.config, nmax=ctl.nmax, origin=ctl.origin_state, counts=ctl.counts,
                   steps=[e["step"] for e in ctl.log], t_us=[e["t_us"] for e in ctl.log],
                   replies=[e["reply"] for e in ctl.log])
        doc = json.loads(json.dumps(doc))
        return doc, board, marks, ctl
    finally:
        C.time = real_time
        C.Bridge = _REAL_BRIDGE


_REAL_BRIDGE = C.Bridge


def board_n_at(board, t):
    return board.n_base + int(math.floor(t * FS * (1 + board.skew)))


def patch_clip(doc, board, truth_tl, n_from, n_to):
    """The CLIP status reads of the log, made true: the sticky clip bits of the truth rendered (float)."""
    L, Rr = R.render_float(truth_tl, n_from, 1.0, n_to - n_from, dtype=np.float32)
    first = []
    for x in (L, Rr):
        i = np.nonzero(np.abs(x) >= 1.0 - 2 ** -23)[0]
        first.append(n_from + int(i[0]) if len(i) else None)
    n_set = 0
    for k, s in enumerate(doc["steps"]):
        if s[0] == "Q" and s[1] == 0x016 and doc["replies"][k]:
            n = board_n_at(board, doc["t_us"][k] / 1e6)
            bits = sum(1 << c for c in (0, 1) if first[c] is not None and n > first[c])
            doc["replies"][k][1] = bits
            n_set += bits != 0
    return first, n_set


def synthesize(truth_tl, n_rec0, count, ppm=20.0, mute=None, gain=0.7, comb_db=-57.0, noise_db=-80.0,
               seed=5, exact_windows=(), option="B", chain=None, drift=None):
    """The recording: float (L, R) of the truth at the recorder's instants n_rec0 + m / (1 + ppm 1e-6).
    mute: (n_on, n_off, n_ramp_end) of the soft mute (sweeps): silent from n_on, back to 0 dB at 60 dB/s from
    n_off. Option A: no clock, no comb, no noise, gain 1, PCM rounded; exact_windows [(n0, n1)] bit-exact.
    chain (option B, RH003): dict of lowpass_hz, shelf_db (reached at 3 kHz, from 1 kHz), right_db, right_delay
    [samples], and comb_db, noise_db in place of the defaults.
    drift (option B, RH004): (amp, tau_s): recorder sample m is late by amp * exp(-m / FS / tau_s) samples more
    than the straight line says. Rendered in pieces of 5 s, each on its own straight line through the curve's
    values at its ends (no interpolation of the rendered sound)."""
    chain = dict(chain or {})
    comb_db, noise_db = chain.get("comb_db", comb_db), chain.get("noise_db", noise_db)
    rng = np.random.default_rng(seed)
    if option == "A":
        ppm, gain, comb_db, noise_db = 0.0, 1.0, None, None
    dt = 1.0 / (1.0 + ppm * 1e-6)
    if drift and option != "A":
        amp, tau = drift
        P = 5 * FS
        ks = np.arange(0, count + P, P)
        pk = n_rec0 + dt * (ks - amp * np.exp(-ks / FS / tau))           # board position of recorder sample k
        L, Rr = np.zeros(count), np.zeros(count)
        pos = np.zeros(count)
        for i in range(len(ks) - 1):
            k0, k1 = int(ks[i]), int(min(ks[i + 1], count))
            if k1 <= k0:
                break
            step = (pk[i + 1] - pk[i]) / P
            L[k0:k1], Rr[k0:k1] = R.render_float(truth_tl, pk[i], step, k1 - k0, dtype=np.float64)
            pos[k0:k1] = pk[i] + step * np.arange(k1 - k0)
    else:
        L, Rr = R.render_float(truth_tl, n_rec0, dt, count, dtype=np.float64)
        pos = n_rec0 + dt * np.arange(count)
    if mute:
        n_on, n_off = mute
        g = np.ones(count)
        g[(pos >= n_on) & (pos < n_off)] = 0.0
        after = pos >= n_off
        db = -192.66 + 60.0 * (pos[after] - n_off) / FS
        g[after] = np.minimum(1.0, 10 ** (np.minimum(db, 0.0) / 20))
        L *= g
        Rr *= g
    if option == "A":
        Li = np.round(L * 2 ** 23).astype(np.int64)
        Ri = np.round(Rr * 2 ** 23).astype(np.int64)
        for n0, n1 in exact_windows:
            a, b = int(n0 - n_rec0), int(n1 - n_rec0)
            if 0 <= a < b <= count:
                eL, eR, _, _ = R.render_exact(truth_tl, n0, n1)
                Li[a:b], Ri[a:b] = eL, eR
        return np.clip(Li, -2 ** 23, 2 ** 23 - 1), np.clip(Ri, -2 ** 23, 2 ** 23 - 1)
    if chain:
        N = 1 << math.ceil(math.log2(count + FS))
        f = np.arange(N // 2 + 1) * FS / N
        H = 10 ** (chain.get("shelf_db", 0.0) / 20 * np.clip((f - 1000) / 2000, 0, 1))
        H[f > chain.get("lowpass_hz", FS)] = 0
        L = np.fft.irfft(np.fft.rfft(L, N) * H, N)[:count]
        H = H * 10 ** (chain.get("right_db", 0.0) / 20) * np.exp(-2j * np.pi * f * chain.get("right_delay", 0.0) / FS)
        Rr = np.fft.irfft(np.fft.rfft(Rr, N) * H, N)[:count]
    t = np.arange(count) / FS
    comb = np.zeros(count)
    if comb_db is not None:
        a = 10 ** (comb_db / 20)
        for m in range(1, 21):
            comb += a * np.sin(2 * np.pi * 250.0 * m * t + rng.uniform(0, 2 * np.pi))
    out = []
    for x in (L, Rr):
        y = gain * x + comb
        if noise_db is not None:
            y = y + rng.normal(0, 10 ** (noise_db / 20), count)
        out.append(np.clip(np.round(y * 2 ** 23), -2 ** 23, 2 ** 23 - 1).astype(np.int64))
    return out[0], out[1]
