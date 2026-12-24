#!/usr/bin/env python3
# ============================================================================
# compare_render.py — OUTSIDE WPMS: a recording against the file an audio editor
# rendered from it. What did the render change: length, sample rate, start, gain,
# dither, and does any of it change along the file (T1 ... T8)?
#
#   python3 compare_render.py ORIGINAL.wav RENDERED.wav [--analysis ANALYSIS.json] [--out DIR]
#   python3 compare_render.py --selftest
# ANALYSIS.json: the analysis of the RENDERED file (its takes and alignment give T1 ... T8).
# Needs numpy only. Reads both files in parts; writes no audio.
#
# Method. 1 s blocks every 2 s of the rendered file. For each: the original at the same place (coarse offset from the
# 10 ms envelopes), brought to the rendered rate by FFT if the rates differ; the delay from the phase slope of
# the cross spectrum; the gain by least squares; the residual after ONE delay and ONE gain for the whole file.
# CHANGED (limits set before the original was available; not committed before it) if: the residual's RMS, over any take, is above -100 dBFS (22 dB under
# the recording's own floor, -77.6 dBFS); or the gain moves by more than 0.01 dB, or the delay by more than 0.05
# sample, between takes; or the channels differ in gain by more than 0.01 dB or in delay by more than 0.05 sample.
# The gain by part comes from the sampled blocks: with a gain very near 1, rounding leaves small samples untouched, so
# a quiet part reads low. one_gain_check.py takes every sample.
# One constant gain, one constant start offset and dither alone are not CHANGED; they are reported.
# License: MIT (Layer 3 tooling; not part of the WPMS design).
# ----------------------------------------------------------------------------
# REVISION HISTORY(RH)
# 001 2026-12-24       Claude Code   Add : First version (Log #6, B2 supplement, item 1).
# ============================================================================
import argparse, hashlib, json, math, os, struct, sys, tempfile
from fractions import Fraction

import numpy as np

RES_DB, GAIN_DB, DELAY_S = -100.0, 0.01, 0.05


class Wav:
    def __init__(self, path):
        self.path, self.size = path, os.path.getsize(path)
        self.chunks = []
        with open(path, "rb") as f:
            if f.read(12)[0:4] not in (b"RIFF", b"RF64"):
                raise SystemExit(f"{path}: not a RIFF WAV")
            while True:
                h = f.read(8)
                if len(h) < 8:
                    break
                cid, n = struct.unpack("<4sI", h)
                p = f.tell()
                self.chunks.append(cid.decode("latin1"))
                if cid == b"fmt ":
                    b = f.read(n)
                    self.fmt, self.ch, self.fs, _, self.align, self.bits = struct.unpack("<HHIIHH", b[:16])
                    if self.fmt == 0xFFFE:
                        self.fmt = struct.unpack("<H", b[24:26])[0]
                if cid == b"data":
                    n = min(n, self.size - p) if n != 0xFFFFFFFF else self.size - p
                    self.off, self.n = p, n // self.align
                f.seek(p + n + (n & 1))
        self.mm = np.memmap(path, np.uint8, "r", self.off, (self.n * self.align,))

    def read(self, a, n):
        """(n, ch) floats, full scale 1; zeros outside the file."""
        out = np.zeros((n, self.ch))
        s, e = max(a, 0), min(a + n, self.n)
        if e <= s:
            return out
        raw = np.array(self.mm[s * self.align:e * self.align])
        w = self.align // self.ch
        if self.fmt == 3:
            x = raw.view("<f4" if w == 4 else "<f8").astype(float)
        elif w == 3:
            b = raw.reshape(-1, 3).astype(np.int32)
            x = b[:, 0] | b[:, 1] << 8 | b[:, 2] << 16
            x = np.where(x >= 1 << 23, x - (1 << 24), x) / 2.0 ** 23
        else:
            x = raw.view({2: "<i2", 4: "<i4"}[w]) / 2.0 ** (8 * w - 1)
        out[s - a:e - a] = x.reshape(-1, self.ch)
        return out

    def sha(self):
        h = hashlib.sha256()
        with open(self.path, "rb") as f:
            for b in iter(lambda: f.read(1 << 22), b""):
                h.update(b)
        return h.hexdigest()

    def env(self, hop_s=0.01):
        F = int(round(hop_s * self.fs))
        out = []
        for k in range(0, self.n // F, 2000):
            m = min(2000, self.n // F - k)
            x = self.read(k * F, m * F)[:, 0].reshape(m, F)
            out.append(np.sqrt(np.mean(x * x, axis=1)))
        return np.concatenate(out)


def db(x):
    return 20 * math.log10(max(float(x), 1e-15))


def to_rate(A, a_start, T, fs_b, pad):
    """T s of A (plus pad s each side) from original time a_start [s], at fs_b, by FFT (band-limited)."""
    nA, nB = int(round((T + 2 * pad) * A.fs)), int(round((T + 2 * pad) * fs_b))
    s0 = a_start * A.fs
    i0 = int(math.floor(s0))
    x = A.read(i0 - int(round(pad * A.fs)), nA)
    if A.fs == fs_b and s0 == i0:
        return x
    Z = np.fft.rfft(x * np.minimum(1, np.minimum(np.arange(nA), nA - 1 - np.arange(nA)) / (0.25 * pad * A.fs))[:, None],
                    axis=0)
    f = np.arange(len(Z)) / (T + 2 * pad)
    Z *= np.exp(2j * np.pi * f * (s0 - i0) / A.fs)[:, None]
    Y = np.zeros((nB // 2 + 1, x.shape[1]), complex)
    m = min(len(Z), len(Y))
    Y[:m] = Z[:m]
    return np.fft.irfft(Y, nB, axis=0) * nB / nA


def delay_of(x, y, fs, lo=30.0, hi=20000.0):
    """How much later y is than x [samples], from the phase slope of the cross spectrum, weighted by power."""
    n = len(x)
    w = np.hanning(n)
    X, Y = np.fft.rfft(x * w), np.fft.rfft(y * w)
    f = np.arange(len(X)) * fs / n
    c = np.where((f > lo) & (f < hi), Y * np.conj(X), 0)
    cc = np.fft.irfft(c, 4 * n)
    j = int(np.argmax(cc))
    d = (j if j < 2 * n else j - 4 * n) / 4
    om = 2 * np.pi * f / fs
    for _ in range(3):
        r = c * np.exp(1j * om * d)
        W = np.abs(c) * om ** 2
        if not W.sum():
            return 0.0
        d -= float(np.sum(np.angle(r) * np.abs(c) * om) / W.sum())
    return d


def compare(pa, pb, analysis=None, sha=True, say=print):
    A, B = Wav(pa), Wav(pb)
    L = []
    out = lambda s="": (L.append(s), say(s))
    out("| | original | rendered |")
    out("|---|---|---|")
    kind = lambda w: f"{'float' if w.fmt == 3 else 'PCM'} {w.bits} bit, {w.ch} ch, {w.fs} Hz"
    out(f"| file | {os.path.basename(pa)} | {os.path.basename(pb)} |")
    out(f"| bytes | {A.size} | {B.size} |")
    if sha:
        out(f"| SHA-256 | {A.sha()} | {B.sha()} |")
    out(f"| format | {kind(A)} | {kind(B)} |")
    out(f"| frames, length | {A.n}, {A.n / A.fs:.6f} s | {B.n}, {B.n / B.fs:.6f} s |")
    out(f"| chunks | {' '.join(A.chunks)} | {' '.join(B.chunks)} |")
    out()
    res = dict(rate_ratio=str(Fraction(B.fs, A.fs)), frames_ratio=B.n / A.n, length_ratio=(B.n / B.fs) / (A.n / A.fs))
    out(f"Header rates: ratio {res['rate_ratio']}. Frames: ratio {res['frames_ratio']:.9f}. Seconds: ratio "
        f"{res['length_ratio']:.9f}, difference {B.n / B.fs - A.n / A.fs:+.6f} s.")
    ea, eb = A.env(), B.env()
    N = 1 << math.ceil(math.log2(len(ea) + len(eb)))
    ca = lambda e: np.minimum(e, 4 * np.median(e) + 1e-6) - np.mean(np.minimum(e, 4 * np.median(e) + 1e-6))
    c = np.fft.irfft(np.fft.rfft(ca(eb), N) * np.conj(np.fft.rfft(ca(ea), N)), N)
    j = int(np.argmax(c))
    t0 = (j if j < N // 2 else j - N) * 0.01              # rendered time - original time, 10 ms grid
    nch = min(A.ch, B.ch)
    T, pad = 1.0, 0.25
    P = int(round(pad * B.fs))
    n = int(T * B.fs)
    # ---- pass 1: the delay and the gain of every block
    pts = []
    for tb in np.arange(0.5, B.n / B.fs - T - 0.5, 2.0):
        mb = int(round(tb * B.fs))
        ta = mb / B.fs - t0
        if ta - 0.5 < 0 or ta + T + 0.5 > A.n / A.fs:
            continue
        y = B.read(mb, n)
        x = to_rate(A, ta, T, B.fs, pad)[P:P + n]
        row = [mb]
        for ch in range(nch):
            lv = math.sqrt(float(np.mean(y[:, ch] ** 2)))
            row += [delay_of(x[:, ch], y[:, ch], B.fs) if lv > 10 ** (-60 / 20) else np.nan, lv]
        pts.append(row)
    pts = np.array(pts)
    ok = np.isfinite(pts[:, 1])
    if ok.sum() < 3:
        raise SystemExit("fewer than three blocks above -60 dBFS line up: not the same recording?")
    d_med = float(np.median(pts[ok, 1]))
    good = ok & (np.abs(pts[:, 1] - d_med) < 480)
    k_, b_ = np.polyfit(pts[good, 0], pts[good, 1], 1)
    keep = np.abs(pts[:, 1] - np.polyval((k_, b_), pts[:, 0])) < 0.5
    if (keep & good).sum() >= 3:
        k_, b_ = np.polyfit(pts[keep & good, 0], pts[keep & good, 1], 1)
    slope_ppm = k_ * 1e6
    d0 = float(np.median(pts[good, 1]))
    offs = t0 * B.fs + d0
    if abs(offs - round(offs)) < 1e-3 and A.fs == B.fs:
        offs = float(round(offs))
    res.update(offset_samples=offs, slope_ppm=slope_ppm, blocks=int(good.sum()), blocks_off=int((ok & ~good).sum()))
    out(f"Start: the rendered file is {offs:+.4f} of its samples ({offs / B.fs * 1e3:+.4f} ms) later than the original; "
        f"clock slope {slope_ppm:+.5f} ppm over {int(good.sum())} blocks"
        + (f"; **{int((ok & ~good).sum())} blocks do not line up**" if (ok & ~good).any() else "") + ".")
    # ---- pass 2: one delay for all; gains, residual
    xx, xy, rows = np.zeros(nch), np.zeros(nch), []
    for mb in pts[:, 0].astype(int):
        ta = (mb - offs) / B.fs
        if A.fs == B.fs and offs == round(offs):
            x = A.read(mb - int(offs), n)[:, :nch]
        else:
            x = to_rate(A, ta, T, B.fs, pad)[P:P + n, :nch]
        y = B.read(mb, n)[:, :nch]
        rows.append((mb, (x * x).sum(0), (x * y).sum(0), (y * y).sum(0)))
        xx += rows[-1][1]
        xy += rows[-1][2]
    g = xy / xx
    res["gain_db"] = [db(v) for v in g]
    E = np.array([r[1] for r in rows]), np.array([r[2] for r in rows]), np.array([r[3] for r in rows])
    # residual with the one gain, from the samples (the sums lose it to rounding), and its character
    rp, psd, same, tot, big, kur = [], 0, 0, 0, 0.0, []
    for i, mb in enumerate(pts[:, 0].astype(int)):
        if A.fs == B.fs and offs == round(offs):
            x = A.read(mb - int(offs), n)[:, :nch]
        else:
            x = to_rate(A, (mb - offs) / B.fs, T, B.fs, pad)[P:P + n, :nch]
        y = B.read(mb, n)[:, :nch]
        r = y - g * x
        rp.append(np.mean(r * r, axis=0))
        same += int(np.sum(x == y))
        tot += x.size
        big = max(big, float(np.max(np.abs(r))))
        psd = psd + np.abs(np.fft.rfft(r * np.hanning(n)[:, None], axis=0)) ** 2
    rp = np.array(rp)
    lsb = 2.0 ** -(min(B.bits, 24) - 1) if B.fmt != 3 else 2.0 ** -23
    rms = np.sqrt(rp.mean(axis=0))
    f = np.arange(len(psd)) * B.fs / n
    bands = [(20, 200), (200, 2000), (2000, 8000), (8000, 16000), (16000, 20000), (20000, B.fs / 2)]
    dens = [10 * math.log10(float(np.mean(psd[(f >= a) & (f < b)])) + 1e-40) for a, b in bands]
    dens = [v - max(dens) for v in dens]
    res.update(residual_db=[db(v) for v in rms], residual_peak_db=db(big), residual_lsb=[float(v / lsb) for v in rms],
               identical=same / tot, bands=dens)
    out(f"Gain: " + ", ".join(f"{'LR'[c] if c < 2 else c} {db(v):+.5f} dB" for c, v in enumerate(g)) + ".")
    out(f"Residual after that one offset and gain: RMS " + ", ".join(f"{db(v):.1f}" for v in rms) +
        f" dBFS ({', '.join(f'{v / lsb:.2f}' for v in rms)} LSB of the rendered file), peak {db(big):.1f} dBFS; "
        f"identical samples {same / tot * 100:.2f} %.")
    q = float(np.mean(rms)) / lsb
    flat = max(dens) - min(dens) < 3
    ch = ("none: bit for bit" if same == tot else
          "rounding to the file's word only (0.29 LSB)" if q < 0.35 and flat else
          "white, about the size of dither with rounding (0.41 LSB rectangular, 0.50 LSB triangular)" if q < 0.7 and flat else
          "small but not white: noise-shaped dither, or a filter near the band's end" if q < 8 else
          "larger than dither")
    res["character"] = ch
    out(f"Its character: {ch}. Density by band, dB below the strongest: " +
        ", ".join(f"{a:g}-{b:g} Hz {v:.1f}" for (a, b), v in zip(bands, dens)) + ".")
    # ---- by take
    spans = [("whole", 0, B.n)]
    if analysis:
        an = json.load(open(analysis))
        al, tk = an["alignment"], an["takes"]
        ks = [k for k in ("T1", "T2", "T3", "T4", "T5", "T6", "T7", "T8") if k in tk]
        for i, k in enumerate(ks):
            m = lambda v: al["a"] + al["b"] * v
            spans.append((k, m(tk[k]), m(tk[ks[i + 1]]) if i + 1 < len(ks) else B.n))
        spans.insert(1, ("before T1", 0, spans[1][1]))
    else:
        q_ = B.n / 8
        spans += [(f"part {i + 1}/8", i * q_, (i + 1) * q_) for i in range(8)]
    out()
    out("| Part | blocks | offset against the start [samples] L, R | gain [dB] L, R | residual [dBFS] L, R |")
    out("|---|---|---|---|---|")
    parts = []
    for name, m0, m1 in spans:
        s = (pts[:, 0] >= m0) & (pts[:, 0] + n <= m1)
        if not s.any():
            out(f"| {name} | 0 | — | — | — |")
            continue
        ds = [pts[s & ok & np.isfinite(pts[:, 1 + 2 * c]), 1 + 2 * c] + t0 * B.fs - offs for c in range(nch)]
        ds = [float(np.median(v)) if len(v) else None for v in ds]
        quiet = float(np.mean(E[0][s])) / n < 1e-9
        gs = [db(E[1][s, c].sum() / E[0][s, c].sum()) if not quiet and E[1][s, c].sum() > 0 else None for c in range(nch)]
        rs = [db(math.sqrt(float(rp[s, c].mean()))) for c in range(nch)]
        parts.append(dict(name=name, blocks=int(s.sum()), offset=ds, gain_db=gs, residual_db=rs,
                          loud=int((s & ok).sum())))
        F = lambda v, p: ", ".join("—" if x is None else format(x, p) for x in v)
        out(f"| {name} | {int(s.sum())} | {F(ds, '+.4f')} | {F(gs, '+.5f')} | {F(rs, '.1f')} |")
    res["parts"] = parts
    # ---- the verdict
    why = []
    P_ = [p for p in parts if p["name"] != "whole"]
    if max(max(p["residual_db"]) for p in parts) > RES_DB:
        why.append(f"residual above {RES_DB:g} dBFS")
    gl = [v for p in P_ if p["loud"] >= 2 for v in p["gain_db"] if v is not None]
    if gl and max(gl) - min(gl) > GAIN_DB:
        why.append(f"gain moves by {max(gl) - min(gl):.4f} dB between parts or channels")
    dl = [v for p in P_ if p["loud"] >= 2 for v in p["offset"] if v is not None]
    if dl and max(dl) - min(dl) > DELAY_S:
        why.append(f"offset moves by {max(dl) - min(dl):.4f} samples between parts or channels")
    if res["blocks_off"]:
        why.append(f"{res['blocks_off']} blocks do not line up")
    res["src"] = A.fs != B.fs
    res["changed"], res["why"] = bool(why), why
    out()
    out(f"Sample rate conversion: {'YES, ' + res['rate_ratio'] if A.fs != B.fs else 'no (same rate)' if abs(slope_ppm) < 0.01 else f'same header rate, but the clock slope is {slope_ppm:+.4f} ppm'}.")
    out(f"**{'CHANGED: ' + '; '.join(why) if why else 'NOT CHANGED beyond one offset, one gain and the residual above'}.** "
        f"(limits: residual {RES_DB:g} dBFS, gain {GAIN_DB:g} dB, offset {DELAY_S:g} sample)")
    return res, "\n".join(L) + "\n"


# ============================================================================
def write24(path, x, fs):
    v = np.clip(np.round(x * 2 ** 23), -2 ** 23, 2 ** 23 - 1).astype(np.int32)
    raw = np.stack([v & 255, v >> 8 & 255, v >> 16 & 255], -1).astype(np.uint8).tobytes()
    open(path, "wb").write(b"RIFF" + struct.pack("<I", 36 + len(raw)) + b"WAVEfmt " +
                           struct.pack("<IHHIIHH", 16, 1, 2, fs, fs * 6, 6, 24) + b"data" + struct.pack("<I", len(raw)) + raw)


def synth(fs, T, t_off=0.0, seed=4):
    """A band-limited test signal at any rate, computed at its own instants (no resampler in the test)."""
    r = np.random.default_rng(seed)
    t = np.arange(int(T * fs)) / fs + t_off
    x = np.zeros((len(t), 2))
    for k in range(60):
        f0, a, p, m = r.uniform(60, 18000), r.uniform(.002, .012), r.uniform(0, 6.28, 2), r.uniform(.05, .8)
        e = 0.55 + 0.45 * np.sin(2 * np.pi * m * t + p[1])
        x[:, 0] += a * e * np.sin(2 * np.pi * f0 * t + p[0])
        x[:, 1] += a * e * np.sin(2 * np.pi * f0 * t + p[1])
    return x


def selftest():
    r = np.random.default_rng(2)
    T, fs = 60, 48000
    x = np.round(synth(fs, T) * 2 ** 23) / 2 ** 23
    tpdf = (r.random(x.shape) - r.random(x.shape)) / 2 ** 23
    ramp = 10 ** (np.linspace(0, -0.05, len(x)) / 20)[:, None]
    lim = np.clip(x, -0.12, 0.12)
    late = x.copy()
    late[fs * 30:] = x[fs * 30 - 1:-1]
    cases = [
        ("copy", x, x, fs, fs, lambda q: not q["changed"] and q["identical"] == 1 and q["offset_samples"] == 0),
        ("cut 1234 samples at the head", x, x[1234:], fs, fs, lambda q: not q["changed"] and q["offset_samples"] == -1234 and q["identical"] == 1),
        ("gain -0.3 dB", x, x * 10 ** (-.3 / 20), fs, fs, lambda q: not q["changed"] and all(abs(v + .3) < 1e-4 for v in q["gain_db"]) and "rounding" in q["character"]),
        ("triangular dither", x, x + tpdf, fs, fs, lambda q: not q["changed"] and "dither with" in q["character"]),
        ("gain drifting by 0.05 dB", x, x * ramp, fs, fs, lambda q: q["changed"]),
        ("limiter", x, lim, fs, fs, lambda q: q["changed"]),
        ("one sample inserted half-way", x, late, fs, fs, lambda q: q["changed"]),
        ("right channel +0.05 dB", x, x * [1, 10 ** (.05 / 20)], fs, fs, lambda q: q["changed"]),
        ("44.1 kHz -> 48 kHz", synth(44100, T), x, 44100, fs, lambda q: q["src"] and not q["changed"] and q["rate_ratio"] == "160/147" and abs(q["offset_samples"]) < .001),
        ("96 kHz -> 48 kHz, 0.3 sample late", synth(96000, T), synth(fs, T, -.3 / fs), 96000, fs, lambda q: q["src"] and not q["changed"] and abs(q["offset_samples"] - .3) < .001),
    ]
    good = True
    with tempfile.TemporaryDirectory() as d:
        for name, a, b, fa, fb, chk in cases:
            pa, pb = os.path.join(d, "a.wav"), os.path.join(d, "b.wav")
            write24(pa, a, fa)
            write24(pb, b, fb)
            q, _ = compare(pa, pb, sha=False, say=lambda s: None)
            ok = bool(chk(q))
            good &= ok
            print(f"{'ok    ' if ok else 'NOT OK'} {name}: {'CHANGED (' + '; '.join(q['why']) + ')' if q['changed'] else 'not changed'}; offset "
                  f"{q['offset_samples']:+.4f}, gain {q['gain_db'][0]:+.5f} / {q['gain_db'][1]:+.5f} dB, residual "
                  f"{max(q['residual_db']):.1f} dBFS, {q['character']}", flush=True)
    print("selftest:", "PASS" if good else "FAIL")
    return good


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("original", nargs="?")
    ap.add_argument("rendered", nargs="?")
    ap.add_argument("--analysis")
    ap.add_argument("--out")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        sys.exit(0 if selftest() else 1)
    if not (a.original and a.rendered):
        ap.error("ORIGINAL and RENDERED are needed (or --selftest)")
    res, text = compare(a.original, a.rendered, a.analysis)
    if a.out:
        os.makedirs(a.out, exist_ok=True)
        open(os.path.join(a.out, "compare.md"), "w", encoding="utf-8").write(text)
        json.dump(res, open(os.path.join(a.out, "compare.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
