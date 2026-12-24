#!/usr/bin/env python3
# OUTSIDE WPMS. Is every rendered sample the original times ONE gain, rounded to 24 bits? If a gain g exists with
# rendered = round(original x g) for every sample of both channels, the render added no dither, no filter and no
# automation. Two 24-bit WAVs of the same length. License: MIT.
#   python3 one_gain_check.py ORIGINAL.wav RENDERED.wav [ANALYSIS.json]
#   python3 one_gain_check.py --selftest
# With ANALYSIS.json (its takes and alignment): the least-squares gain of every take, from every sample.
import json, math, os, sys, tempfile
import numpy as np
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compare_render as C


def ints(w):
    m = w.mm.reshape(-1, 3)
    for k in range(0, len(m), 1 << 23):
        b = np.asarray(m[k:k + (1 << 23)]).astype(np.int32)
        x = b[:, 0] | b[:, 1] << 8 | b[:, 2] << 16
        yield np.where(x >= 1 << 23, x - (1 << 24), x).astype(np.int64)


def check(pa, pb, analysis=None):
    A, B = C.Wav(pa), C.Wav(pb)
    assert A.n == B.n and A.align == B.align == 6
    lo, hi, bad0, n = 0.0, 9.0, 0, 0
    for a, b in zip(ints(A), ints(B)):                # |b| - 1/2 <= |a| g <= |b| + 1/2 for every sample
        n += len(a)
        bad0 += int(np.sum((a == 0) & (b != 0)))
        nz = a != 0
        s = np.sign(a[nz])
        lo = max(lo, float(np.max((b[nz] * s - 0.5) / np.abs(a[nz]))))
        hi = min(hi, float(np.min((b[nz] * s + 0.5) / np.abs(a[nz]))))
    print(f"{n} samples (both channels); original 0 but rendered not 0: {bad0}")
    print(f"allowed gain: {lo:.12f} ... {hi:.12f}  ({20 * math.log10(lo):.8f} ... {20 * math.log10(hi):.8f} dB)")
    if lo <= hi and not bad0:
        g = (lo + hi) / 2
        miss = sum(int(np.sum(np.sign(a) * np.floor(np.abs(a) * g + 0.5).astype(np.int64) != b))
                   for a, b in zip(ints(A), ints(B)))
        pa = max(int(np.abs(a).max()) for a in ints(A))
        print(f"g = {g:.12f}: rendered = round(original x g) fails for {miss} samples; peak {pa} -> {pa * g:.2f} LSB, "
              f"{20 * math.log10(pa * g / 2 ** 23):.5f} dBFS")
        one = miss == 0
        print("ONE GAIN, ROUNDED: no dither, no filter, no automation" if one else "NOT one gain")
    else:
        one = False
        print("NOT one gain: no g satisfies every sample")
    if analysis:
        an = json.load(open(analysis))
        al, tk = an["alignment"], an["takes"]
        ks = [k for k in ("T1", "T2", "T3", "T4", "T5", "T6", "T7", "T8") if k in tk]
        at = [int(al["a"] + al["b"] * tk[k]) for k in ks] + [A.n]
        for k, m0, m1 in zip(["before T1"] + ks, [0] + at[:-1], at):
            xx = xy = 0.0
            for s in range(m0, m1, 1 << 21):
                x, y = A.read(s, min(1 << 21, m1 - s)), B.read(s, min(1 << 21, m1 - s))
                xx, xy = xx + np.sum(x * x), xy + np.sum(x * y)
            print(f"{k}: gain {20 * math.log10(xy / xx):+.6f} dB over {m1 - m0} frames")
    return one


def selftest():
    r = np.random.default_rng(3)
    x = np.round(C.synth(48000, 20) * 2 ** 23) / 2 ** 23
    g = 10 ** (0.00108 / 20)                               # not a short decimal: no sample lands on an exact half
    dith = (r.random(x.shape) - r.random(x.shape)) / 2 ** 23
    spot = x * g
    spot[500000:500480] = x[500000:500480]                 # the gain missing for 10 ms
    good = True
    with tempfile.TemporaryDirectory() as d:
        a, b = os.path.join(d, "a.wav"), os.path.join(d, "b.wav")
        C.write24(a, x, 48000)
        for name, y, want in (("one gain", x * g, True), ("one gain and triangular dither", x * g + dith, False),
                              ("one gain, missing for 10 ms", spot, False)):
            C.write24(b, y, 48000)
            print(f"-- {name}")
            good &= check(a, b) == want
    print("selftest:", "PASS" if good else "FAIL")
    return good


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        sys.exit(0 if selftest() else 1)
    check(*sys.argv[1:4])
