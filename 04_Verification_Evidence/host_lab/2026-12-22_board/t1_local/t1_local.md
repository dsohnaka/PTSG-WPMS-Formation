# SUPPLEMENTARY: the committed analysis with the recording before T2 advanced by T1's own delay (+10.244 samples)

Option B. Verdict: **PASS**

Alignment: T1 onset at recorder sample 3207715.11; clock -23.792 ppm; gain -14.67 dB; polarity +; 200 anchors, residual 1.210 samples.

T1's delay against the replay, measured in its band over T1 + 0.1 ... 8.1 s: -76.67 deg at 997.993 Hz = +10.244 samples. Only the T1 rows are read from this run; the rest is the committed analysis's (analysis/analysis.md).

| Take | Feature | Expected | Measured | Error | Tolerance | Verdict | Note |
|---|---|---|---|---|---|---|---|
| T0 | floor RMS (recorder dBFS) | — | -77.5841 | — | recorded | — | quietest 5.0 s before T1; 40 lines |
| T1 | carrier (Hz, board time) | 997.969 | 997.963 | 0.006787 | ±0.02 | ok | recorder time 997.98642 Hz -> clock -16.99 ppm (session fit -23.79 ppm) |
| T1 | envelope null spacing (ms, board time) | 253.624 | 253.624 | 0.0003886 | ±0.5 | ok | 4 chain line(s) near the band taken out; 3 nulls in the first 10 s against the replay's; drift +0.39 +- 130.41 us per null; offset -55 us |
| T1 | main lobe period (s) | 255.653 | — | — | recorded | — | shown, not measured in 60 s |
| T1 | right / left gain (dB) | — | -0.023884 | — | recorded | — | each against the replay over T1's 0.5 ... 10 s; session gains L -14.67, R -14.70 dB |
| T1 | right - left delay (samples) | — | 0.00340778 | — | recorded | — | +0.07 us; correlation 0.9997, polarity + |
| T2 | block 0 (261.6 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.03063 | ±5 | ok | 4 lobes; peak vs replay max 0.084 ms |
| T2 | block 1 (329.6 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.001298 | ±5 | ok | 4 lobes; peak vs replay max 0.136 ms |
| T2 | block 2 (392.0 Hz) lobe period (ms) | 16001.2 | 16001.1 | 0.01203 | ±5 | ok | 4 lobes; peak vs replay max 0.137 ms |
| T2 | block 3 (523.3 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.0003922 | ±5 | ok | 4 lobes; peak vs replay max 0.114 ms |
| T2 | block 4 (659.3 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.002741 | ±5 | ok | 4 lobes; peak vs replay max 0.131 ms |
| T2 | block 5 (784.0 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.007396 | ±5 | ok | 4 lobes; peak vs replay max 0.125 ms |
| T2 | block 6 (1046.5 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.01003 | ±5 | ok | 4 lobes; peak vs replay max 0.148 ms |
| T2 | block 7 (130.8 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.02893 | ±5 | ok | 4 lobes; peak vs replay max 0.307 ms |
| T2 | envelope correlation (10 ms RMS) | 1 | 0.999903 | 9.677e-05 | ≥ 0.95 | ok |  |
| T2 | envelope correlation, right (10 ms RMS) | 1 | 0.999903 | 9.71e-05 | ≥ 0.95 | ok |  |
| T3 | RMS change, zero -> Schroeder (dB) | -9.14244e-05 | 0.000358829 | 0.0004503 | ±0.5 | ok | zero 8 periods, Schroeder 11 periods |
| T3 | crest factor, zero phases (dB) | 26.2453 | 26.2562 | 0.01084 | ±1 | ok |  |
| T3 | crest factor, Schroeder (dB) | 5.99543 | 6.01982 | 0.02439 | ±1 | ok |  |
| T4 | B's pulse after A's (ms) | 4000 | 3999.98 | 0.02363 | ±10 | ok | tau_B - tau_A 4000.000 ms + first played sweeps +0.000 ms (log); 4 pairs; replay 4000.000 ms |
| T5 | envelope correlation (10 ms RMS) | 1 | 0.999952 | 4.819e-05 | ≥ 0.9 | ok |  |
| T5 | envelope correlation, right (10 ms RMS) | 1 | 0.999952 | 4.843e-05 | ≥ 0.9 | ok |  |
| T6 | centroid, p = 0 | 380.019 | 380.022 | 0.0007175 | ±2 % | ok | 4 periods, 20.3 s held |
| T6 | centroid, p = 0.5 | 400.112 | 400.11 | 0.0004159 | ±2 % | ok | 5 periods, 24.1 s held |
| T6 | centroid, p = 1 | 420.072 | 420.071 | 0.0002451 | ±2 % | ok | 6 periods, 27.4 s held |
| T6 | centroid, Raw: start 0 dB, slope -0.4 dB/bin, curvature +0.0035 dB/bin² | 406.852 | 406.85 | 0.0003632 | ±2 % | ok | 12 periods, 48.8 s held |
| T7 | every CLIP read = the replay's sticky clip | 0 | 0 | 0 | exact | ok | 4312 reads, 0 within the host-time error of the first clip skipped; first clip L 575.596 s, R 575.596 s after T1 |
| T7 | CLIP 0 while the indicator < 0 dBFS | 0 | 0 | 0 | exact | ok | G 9: ind -3.06 dBFS, CLIP 0; G 8: ind +2.96 dBFS, CLIP 0; G 7: ind +8.98 dBFS, CLIP None (after the first predicted clip: not judged); G 6: ind +15.00 dBFS, CLIP None (after the first predicted clip: not judged); G 7: ind +8.98 dBFS, CLIP None (after the first predicted clip: not judged); G 8: ind +2.96 dBFS, CLIP None (after the first predicted clip: not judged); G 9: ind -3.06 dBFS, CLIP None (after the first predicted clip: not judged); first predicted clip 575.596 s after T1 |
| T8 | REJECT[0] since connect | 0 | 0 | 0 | exact | ok | 4312 reads |
| T8 | envelope correlation (10 ms RMS) | 1 | 0.950694 | 0.04931 | ≥ 0.95 | ok |  |
| T8 | envelope correlation, right (10 ms RMS) | 1 | 0.950712 | 0.04929 | ≥ 0.95 | ok |  |

T0 lines (recorder): 48.97 Hz -80.9 dBFS, 146.93 Hz -82.9 dBFS, 97.95 Hz -84.0 dBFS, 244.87 Hz -87.3 dBFS, 195.90 Hz -87.8 dBFS, 587.70 Hz -90.9 dBFS, 489.75 Hz -90.8 dBFS, 685.65 Hz -94.3 dBFS, 538.72 Hz -94.9 dBFS, 13761.94 Hz -94.9 dBFS, 39.76 Hz -99.0 dBFS, 391.80 Hz -95.8 dBFS
