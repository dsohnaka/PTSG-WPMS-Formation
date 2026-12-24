# analyze_lab_recording.py — self-test on synthetic recordings

LAB_BOARD_PLAN_2026-12-16 §5 B0 item 4. The recordings are synthesized from a scripted session of the Lab on a virtual board (lab_session_sim.py): the Lab's own controller, a step log in the real format, then the truth rendered at +20 ppm with a random offset, the 250 Hz comb at −57 dBFS and white noise at −80 dBFS (option B), or the board's PCM (option A). The nominal recordings must give every feature within one tenth of its tolerance; each mutant must be caught by its own feature and by nothing else.

Result: **PASS**

| Case | Verdict of the analysis | Self-test | Detail |
|---|---|---|---|
| nominal, option B (+20 ppm, offset, comb -57 dBFS, noise -80 dBFS) | PASS | ok | all within 0.1 of tolerance; clock error 0.0004 ppm, T1 onset error 0.001 samples |
| nominal, option A (the board's PCM, E-BIT) | PASS | ok | all within 0.1 of tolerance; clock error 0.0000 ppm, T1 onset error 0.000 samples |
| mutant: tau_B +50 ms | FAIL | ok | caught by: ["T4 B's pulse after A's (ms)"] |
| mutant: crest +2 dB (Schroeder phases x 0.62) | FAIL | ok | caught by: ['T3 crest factor, Schroeder (dB)'] |
| mutant: centroid +5 % (T6: OM0, OMD1 x 1.05) | FAIL | ok | caught by: ['T6 centroid, p = 0', 'T6 centroid, p = 0.5', 'T6 centroid, p = 1', 'T6 centroid, Raw: start 0 dB, slope -0.4 dB/bin, curvature +0.0035 dB/bin²'] |
| mutant: period +11.45 ms (T2: OMD1 5592 -> 5588) | FAIL | ok | caught by: ['T2 block 0 (261.6 Hz) lobe period (ms)', 'T2 block 1 (329.6 Hz) lobe period (ms)', 'T2 block 2 (392.0 Hz) lobe period (ms)', 'T2 block 3 (523.3 Hz) lobe period (ms)', 'T2 block 4 (659.3 Hz) lobe period (ms)', 'T2 block 5 (784.0 Hz) lobe period (ms)', 'T2 block 6 (1046.5 Hz) lobe period (ms)', 'T2 block 7 (130.8 Hz) lobe period (ms)'] |
| mutant: a missing take (T4 not played) | FAIL | ok | caught by: ['T4 T4: found in the log'] |
| nominal, option B, a T6 hold followed by intermediate Raw settings | PASS | ok | all within 0.1 of tolerance; clock error 0.0005 ppm, T1 onset error 0.003 samples |
| nominal, option B, T7 back to G = 9 after the first clip | PASS | ok | all within 0.1 of tolerance; clock error 0.0010 ppm, T1 onset error 0.012 samples |

---

## Self-test: nominal, option B (+20 ppm, offset, comb -57 dBFS, noise -80 dBFS)

Option B. Verdict: **PASS** (each feature within 0.1 of its tolerance)

Alignment: T1 onset at recorder sample 1034126.68; clock +20.000 ppm; gain -3.10 dB; polarity +; 56 anchors, residual 0.029 samples.

| Take | Feature | Expected | Measured | Error | Tolerance | Verdict | Note |
|---|---|---|---|---|---|---|---|
| T0 | floor RMS (recorder dBFS) | — | -47.0372 | — | recorded | — | quietest 5.0 s before T1; 21 lines |
| T1 | carrier (Hz, board time) | 997.969 | 997.969 | 1.394e-05 | ±0.002 | ok | recorder time 997.94949 Hz -> clock +20.01 ppm (session fit +20.00 ppm); T1's own delay +0.001 samples against the session's line, taken out (RH004) |
| T1 | envelope null spacing (ms, board time) | 253.624 | 253.624 | 2.964e-05 | ±0.05 | ok | 1 chain line(s) near the band taken out; 39 nulls in the first 10 s against the replay's; drift +0.03 +- 0.52 us per null; offset -3 us |
| T1 | main lobe period (s) | 255.653 | — | — | recorded | — | shown, not measured in 60 s |
| T1 | right / left gain (dB) | — | -0.000138588 | — | recorded | — | each against the replay over T1's 0.5 ... 10 s; session gains L -3.10, R -3.10 dB |
| T1 | right - left delay (samples) | — | 5.75061e-05 | — | recorded | — | +0.00 us; correlation 0.9997, polarity + |
| T2 | block 0 (261.6 Hz) lobe period (ms) | 16001.2 | 16001.1 | 0.01201 | ±0.5 | ok | 2 lobes; peak vs replay max 0.008 ms |
| T2 | block 1 (329.6 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.003418 | ±0.5 | ok | 2 lobes; peak vs replay max 0.002 ms |
| T2 | block 2 (392.0 Hz) lobe period (ms) | 16001.2 | 16001.1 | 0.01666 | ±0.5 | ok | 2 lobes; peak vs replay max 0.010 ms |
| T2 | block 3 (523.3 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.003386 | ±0.5 | ok | 2 lobes; peak vs replay max 0.003 ms |
| T2 | block 4 (659.3 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.004896 | ±0.5 | ok | 2 lobes; peak vs replay max 0.002 ms |
| T2 | block 5 (784.0 Hz) lobe period (ms) | 16001.2 | 16001.1 | 0.0173 | ±0.5 | ok | 2 lobes; peak vs replay max 0.013 ms |
| T2 | block 6 (1046.5 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.001129 | ±0.5 | ok | 2 lobes; peak vs replay max 0.001 ms |
| T2 | block 7 (130.8 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.008956 | ±0.5 | ok | 2 lobes; peak vs replay max 0.006 ms |
| T2 | envelope correlation (10 ms RMS) | 1 | 0.999943 | 5.732e-05 | ≥ 0.995 | ok |  |
| T2 | envelope correlation, right (10 ms RMS) | 1 | 0.999943 | 5.735e-05 | ≥ 0.995 | ok |  |
| T3 | RMS change, zero -> Schroeder (dB) | -9.14244e-05 | 0.000124202 | 0.0002156 | ±0.05 | ok | zero 7 periods, Schroeder 7 periods |
| T3 | crest factor, zero phases (dB) | 26.2453 | 26.2554 | 0.0101 | ±0.1 | ok |  |
| T3 | crest factor, Schroeder (dB) | 5.99543 | 5.99973 | 0.004302 | ±0.1 | ok |  |
| T4 | B's pulse after A's (ms) | 4000 | 4000 | 0.0001027 | ±1 | ok | tau_B - tau_A 4000.000 ms + first played sweeps +0.000 ms (log); 2 pairs; replay 4000.000 ms |
| T5 | envelope correlation (10 ms RMS) | 1 | 0.99875 | 0.00125 | ≥ 0.99 | ok |  |
| T5 | envelope correlation, right (10 ms RMS) | 1 | 0.998749 | 0.001251 | ≥ 0.99 | ok |  |
| T6 | centroid, p = 0 | 380.019 | 380.02 | 0.0001458 | ±0.2 % | ok | 4 periods, 20.0 s held |
| T6 | centroid, p = 0.5 | 400.112 | 400.112 | 3.338e-05 | ±0.2 % | ok | 4 periods, 20.0 s held |
| T6 | centroid, p = 1 | 420.072 | 420.072 | 9.715e-05 | ±0.2 % | ok | 4 periods, 20.0 s held |
| T6 | centroid, Raw: start 0 dB, slope -0.4 dB/bin, curvature +0.0035 dB/bin² | 406.852 | 406.851 | 4.587e-05 | ±0.2 % | ok | 4 periods, 20.1 s held |
| T7 | every CLIP read = the replay's sticky clip | 0 | 0 | 0 | exact | ok | 1745 reads, 0 within the host-time error of the first clip skipped; first clip L 340.528 s, R 340.528 s after T1 |
| T7 | CLIP 0 while the indicator < 0 dBFS | 0 | 0 | 0 | exact | ok | G 9: ind -3.06 dBFS, CLIP 0; G 8: ind +2.96 dBFS, CLIP 0; G 7: ind +8.98 dBFS, CLIP None (after the first predicted clip: not judged); G 6: ind +15.00 dBFS, CLIP None (after the first predicted clip: not judged); first predicted clip 340.528 s after T1 |
| T8 | REJECT[0] since connect | 0 | 0 | 0 | exact | ok | 1745 reads |
| T8 | envelope correlation (10 ms RMS) | 1 | 0.999967 | 3.255e-05 | ≥ 0.995 | ok |  |
| T8 | envelope correlation, right (10 ms RMS) | 1 | 0.999967 | 3.254e-05 | ≥ 0.995 | ok |  |
| T8 | stereo part | — | — | — | recorded | — | not played |

T0 lines (recorder): 4000.00 Hz -57.0 dBFS, 1250.00 Hz -57.0 dBFS, 1750.00 Hz -57.0 dBFS, 2250.00 Hz -57.0 dBFS, 4500.00 Hz -57.0 dBFS, 750.00 Hz -57.0 dBFS, 500.00 Hz -57.0 dBFS, 3000.00 Hz -57.0 dBFS, 250.00 Hz -57.0 dBFS, 2000.00 Hz -57.0 dBFS, 2500.00 Hz -57.0 dBFS, 4750.00 Hz -57.0 dBFS

---

## Self-test: nominal, option A (the board's PCM, E-BIT)

Option A. Verdict: **PASS** (each feature within 0.1 of its tolerance)

Alignment: T1 onset at recorder sample 1034106.00; clock +0.000 ppm; gain -0.00 dB; polarity +; 68 anchors, residual 0.016 samples.

| Take | Feature | Expected | Measured | Error | Tolerance | Verdict | Note |
|---|---|---|---|---|---|---|---|
| T0 | floor RMS (recorder dBFS) | — | -240 | — | recorded | — | quietest 5.0 s before T1; 0 lines |
| T0 | WPMS output exactly 0 (C4-D6) | True | True | 0 | exact | ok |  |
| T1 | carrier (Hz, board time) | 997.969 | 997.969 | 4.047e-09 | ±0.002 | ok | recorder time 997.96946 Hz -> clock -0.00 ppm (session fit +0.00 ppm); T1's own delay -0.000 samples against the session's line, taken out (RH004) |
| T1 | envelope null spacing (ms, board time) | 253.624 | 253.624 | 5.497e-08 | ±0.05 | ok | 0 chain line(s) near the band taken out; 39 nulls in the first 10 s against the replay's; drift -0.00 +- 0.00 us per null; offset -0 us |
| T1 | main lobe period (s) | 255.653 | — | — | recorded | — | shown, not measured in 60 s |
| T1 | right / left gain (dB) | — | 0 | — | recorded | — | each against the replay over T1's 0.5 ... 10 s; session gains L -0.00, R -0.00 dB |
| T1 | right - left delay (samples) | — | 9.6248e-06 | — | recorded | — | +0.00 us; correlation 1.0000, polarity + |
| T2 | block 0 (261.6 Hz) lobe period (ms) | 16001.2 | 16001.2 | 1.72e-05 | ±0.5 | ok | 2 lobes; peak vs replay max 0.000 ms |
| T2 | block 1 (329.6 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.0001831 | ±0.5 | ok | 2 lobes; peak vs replay max 0.000 ms |
| T2 | block 2 (392.0 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.0001644 | ±0.5 | ok | 2 lobes; peak vs replay max 0.000 ms |
| T2 | block 3 (523.3 Hz) lobe period (ms) | 16001.2 | 16001.2 | 9.169e-05 | ±0.5 | ok | 2 lobes; peak vs replay max 0.000 ms |
| T2 | block 4 (659.3 Hz) lobe period (ms) | 16001.2 | 16001.2 | 8.271e-05 | ±0.5 | ok | 2 lobes; peak vs replay max 0.000 ms |
| T2 | block 5 (784.0 Hz) lobe period (ms) | 16001.2 | 16001.2 | 4.889e-05 | ±0.5 | ok | 2 lobes; peak vs replay max 0.000 ms |
| T2 | block 6 (1046.5 Hz) lobe period (ms) | 16001.2 | 16001.2 | 1.706e-05 | ±0.5 | ok | 2 lobes; peak vs replay max 0.000 ms |
| T2 | block 7 (130.8 Hz) lobe period (ms) | 16001.2 | 16001.2 | 1.386e-05 | ±0.5 | ok | 2 lobes; peak vs replay max 0.000 ms |
| T2 | envelope correlation (10 ms RMS) | 1 | 1 | 4.219e-15 | ≥ 0.999 | ok |  |
| T2 | envelope correlation, right (10 ms RMS) | 1 | 1 | 4.219e-15 | ≥ 0.999 | ok |  |
| T3 | RMS change, zero -> Schroeder (dB) | -9.14244e-05 | -2.26657e-06 | 8.916e-05 | ±0.05 | ok | zero 7 periods, Schroeder 7 periods |
| T3 | crest factor, zero phases (dB) | 26.2453 | 26.2543 | 0.008961 | ±0.02 | ok |  |
| T3 | crest factor, Schroeder (dB) | 5.99543 | 5.99562 | 0.0001911 | ±0.02 | ok |  |
| T4 | B's pulse after A's (ms) | 4000 | 4000 | 1.976e-06 | ±0.1 | ok | tau_B - tau_A 4000.000 ms + first played sweeps +0.000 ms (log); 2 pairs; replay 4000.000 ms |
| T5 | envelope correlation (10 ms RMS) | 1 | 1 | 1.38e-11 | ≥ 0.999 | ok |  |
| T5 | envelope correlation, right (10 ms RMS) | 1 | 1 | 1.38e-11 | ≥ 0.999 | ok |  |
| T6 | centroid, p = 0 | 380.019 | 380.019 | 1.939e-08 | ±0.05 % | ok | 4 periods, 20.0 s held |
| T6 | centroid, p = 0.5 | 400.112 | 400.112 | 1.617e-08 | ±0.05 % | ok | 4 periods, 20.0 s held |
| T6 | centroid, p = 1 | 420.072 | 420.072 | 1.228e-08 | ±0.05 % | ok | 4 periods, 20.0 s held |
| T6 | centroid, Raw: start 0 dB, slope -0.4 dB/bin, curvature +0.0035 dB/bin² | 406.852 | 406.852 | 1.674e-07 | ±0.05 % | ok | 4 periods, 20.1 s held |
| T7 | every CLIP read = the replay's sticky clip | 0 | 0 | 0 | exact | ok | 1745 reads, 0 within the host-time error of the first clip skipped; first clip L 340.528 s, R 340.528 s after T1 |
| T7 | CLIP 0 while the indicator < 0 dBFS | 0 | 0 | 0 | exact | ok | G 9: ind -3.06 dBFS, CLIP 0; G 8: ind +2.96 dBFS, CLIP 0; G 7: ind +8.98 dBFS, CLIP None (after the first predicted clip: not judged); G 6: ind +15.00 dBFS, CLIP None (after the first predicted clip: not judged); first predicted clip 340.528 s after T1 |
| T8 | REJECT[0] since connect | 0 | 0 | 0 | exact | ok | 1745 reads |
| T8 | envelope correlation (10 ms RMS) | 1 | 0.99998 | 2.017e-05 | ≥ 0.999 | ok |  |
| T8 | envelope correlation, right (10 ms RMS) | 1 | 0.99998 | 2.017e-05 | ≥ 0.999 | ok |  |
| T8 | stereo part | — | — | — | recorded | — | not played |
| T8 | E-BIT: 8 windows of 0.25 s at take start + 2 s, both channels | 0 | 0 | 0 | exact | ok | 192000 samples compared (24-bit capture) |

---

## Self-test: mutant: tau_B +50 ms

Option B. Verdict: **FAIL**

Alignment: T1 onset at recorder sample 1034126.70; clock +19.999 ppm; gain -3.47 dB; polarity +; 55 anchors, residual 0.022 samples.

| Take | Feature | Expected | Measured | Error | Tolerance | Verdict | Note |
|---|---|---|---|---|---|---|---|
| T0 | floor RMS (recorder dBFS) | — | -46.999 | — | recorded | — | quietest 5.0 s before T1; 20 lines |
| T1 | carrier (Hz, board time) | 997.969 | 997.969 | 3.259e-05 | ±0.02 | ok | recorder time 997.94947 Hz -> clock +20.03 ppm (session fit +20.00 ppm); T1's own delay -0.015 samples against the session's line, taken out (RH004) |
| T1 | envelope null spacing (ms, board time) | 253.624 | 253.624 | 0.000132 | ±0.5 | ok | 1 chain line(s) near the band taken out; 39 nulls in the first 10 s against the replay's; drift -0.13 +- 0.42 us per null; offset -3 us |
| T1 | main lobe period (s) | 255.653 | — | — | recorded | — | shown, not measured in 60 s |
| T1 | right / left gain (dB) | — | -0.000356982 | — | recorded | — | each against the replay over T1's 0.5 ... 10 s; session gains L -3.47, R -3.47 dB |
| T1 | right - left delay (samples) | — | 2.36145e-05 | — | recorded | — | +0.00 us; correlation 0.9997, polarity + |
| T2 | block 0 (261.6 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.0003596 | ±5 | ok | 2 lobes; peak vs replay max 0.002 ms |
| T2 | block 1 (329.6 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.0146 | ±5 | ok | 2 lobes; peak vs replay max 0.013 ms |
| T2 | block 2 (392.0 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.006166 | ±5 | ok | 2 lobes; peak vs replay max 0.006 ms |
| T2 | block 3 (523.3 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.006899 | ±5 | ok | 2 lobes; peak vs replay max 0.007 ms |
| T2 | block 4 (659.3 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.00779 | ±5 | ok | 2 lobes; peak vs replay max 0.004 ms |
| T2 | block 5 (784.0 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.0008041 | ±5 | ok | 2 lobes; peak vs replay max 0.007 ms |
| T2 | block 6 (1046.5 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.003495 | ±5 | ok | 2 lobes; peak vs replay max 0.003 ms |
| T2 | block 7 (130.8 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.01243 | ±5 | ok | 2 lobes; peak vs replay max 0.008 ms |
| T2 | envelope correlation (10 ms RMS) | 1 | 0.999928 | 7.177e-05 | ≥ 0.95 | ok |  |
| T2 | envelope correlation, right (10 ms RMS) | 1 | 0.999928 | 7.178e-05 | ≥ 0.95 | ok |  |
| T3 | RMS change, zero -> Schroeder (dB) | -9.14244e-05 | 6.23131e-06 | 9.766e-05 | ±0.5 | ok | zero 7 periods, Schroeder 7 periods |
| T3 | crest factor, zero phases (dB) | 26.2453 | 26.2556 | 0.01025 | ±1 | ok |  |
| T3 | crest factor, Schroeder (dB) | 5.99543 | 5.99783 | 0.002399 | ±1 | ok |  |
| T4 | B's pulse after A's (ms) | 4000 | 4050 | 50 | ±10 | **FAIL** | tau_B - tau_A 4000.000 ms + first played sweeps +0.000 ms (log); 2 pairs; replay 4000.000 ms |
| T5 | envelope correlation (10 ms RMS) | 1 | 0.998951 | 0.001049 | ≥ 0.9 | ok |  |
| T5 | envelope correlation, right (10 ms RMS) | 1 | 0.998952 | 0.001048 | ≥ 0.9 | ok |  |
| T6 | centroid, p = 0 | 380.019 | 380.02 | 5.229e-05 | ±2 % | ok | 4 periods, 20.0 s held |
| T6 | centroid, p = 0.5 | 400.112 | 400.112 | 3.707e-05 | ±2 % | ok | 4 periods, 20.0 s held |
| T6 | centroid, p = 1 | 420.072 | 420.073 | 4.292e-05 | ±2 % | ok | 4 periods, 20.0 s held |
| T6 | centroid, Raw: start 0 dB, slope -0.4 dB/bin, curvature +0.0035 dB/bin² | 406.852 | 406.851 | 0.0002564 | ±2 % | ok | 4 periods, 20.1 s held |
| T7 | every CLIP read = the replay's sticky clip | 0 | 0 | 0 | exact | ok | 1745 reads, 0 within the host-time error of the first clip skipped; first clip L 340.528 s, R 340.528 s after T1 |
| T7 | CLIP 0 while the indicator < 0 dBFS | 0 | 0 | 0 | exact | ok | G 9: ind -3.06 dBFS, CLIP 0; G 8: ind +2.96 dBFS, CLIP 0; G 7: ind +8.98 dBFS, CLIP None (after the first predicted clip: not judged); G 6: ind +15.00 dBFS, CLIP None (after the first predicted clip: not judged); first predicted clip 340.528 s after T1 |
| T8 | REJECT[0] since connect | 0 | 0 | 0 | exact | ok | 1745 reads |
| T8 | envelope correlation (10 ms RMS) | 1 | 0.999964 | 3.588e-05 | ≥ 0.95 | ok |  |
| T8 | envelope correlation, right (10 ms RMS) | 1 | 0.999964 | 3.591e-05 | ≥ 0.95 | ok |  |
| T8 | stereo part | — | — | — | recorded | — | not played |

T0 lines (recorder): 1250.00 Hz -57.0 dBFS, 250.00 Hz -57.0 dBFS, 2250.00 Hz -57.0 dBFS, 4750.00 Hz -57.0 dBFS, 3750.00 Hz -57.0 dBFS, 4000.00 Hz -57.0 dBFS, 1000.00 Hz -57.0 dBFS, 500.00 Hz -57.0 dBFS, 4500.00 Hz -57.0 dBFS, 1750.00 Hz -57.0 dBFS, 2500.00 Hz -57.0 dBFS, 3250.00 Hz -57.0 dBFS

---

## Self-test: mutant: crest +2 dB (Schroeder phases x 0.62)

Option B. Verdict: **FAIL**

Alignment: T1 onset at recorder sample 1034126.68; clock +20.000 ppm; gain -3.27 dB; polarity +; 43 anchors, residual 0.028 samples.

| Take | Feature | Expected | Measured | Error | Tolerance | Verdict | Note |
|---|---|---|---|---|---|---|---|
| T0 | floor RMS (recorder dBFS) | — | -46.9987 | — | recorded | — | quietest 5.0 s before T1; 20 lines |
| T1 | carrier (Hz, board time) | 997.969 | 997.969 | 8.929e-06 | ±0.02 | ok | recorder time 997.94951 Hz -> clock +19.99 ppm (session fit +20.00 ppm); T1's own delay +0.004 samples against the session's line, taken out (RH004) |
| T1 | envelope null spacing (ms, board time) | 253.624 | 253.623 | 0.0004984 | ±0.5 | ok | 1 chain line(s) near the band taken out; 39 nulls in the first 10 s against the replay's; drift -0.50 +- 0.49 us per null; offset -5 us |
| T1 | main lobe period (s) | 255.653 | — | — | recorded | — | shown, not measured in 60 s |
| T1 | right / left gain (dB) | — | 0.000446555 | — | recorded | — | each against the replay over T1's 0.5 ... 10 s; session gains L -3.27, R -3.27 dB |
| T1 | right - left delay (samples) | — | 3.48549e-05 | — | recorded | — | +0.00 us; correlation 0.9996, polarity + |
| T2 | block 0 (261.6 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.005716 | ±5 | ok | 2 lobes; peak vs replay max 0.005 ms |
| T2 | block 1 (329.6 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.0007484 | ±5 | ok | 2 lobes; peak vs replay max 0.002 ms |
| T2 | block 2 (392.0 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.007306 | ±5 | ok | 2 lobes; peak vs replay max 0.007 ms |
| T2 | block 3 (523.3 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.004758 | ±5 | ok | 2 lobes; peak vs replay max 0.003 ms |
| T2 | block 4 (659.3 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.006259 | ±5 | ok | 2 lobes; peak vs replay max 0.006 ms |
| T2 | block 5 (784.0 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.008298 | ±5 | ok | 2 lobes; peak vs replay max 0.005 ms |
| T2 | block 6 (1046.5 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.001941 | ±5 | ok | 2 lobes; peak vs replay max 0.002 ms |
| T2 | block 7 (130.8 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.005092 | ±5 | ok | 2 lobes; peak vs replay max 0.007 ms |
| T2 | envelope correlation (10 ms RMS) | 1 | 0.999821 | 0.0001787 | ≥ 0.95 | ok |  |
| T2 | envelope correlation, right (10 ms RMS) | 1 | 0.999821 | 0.0001792 | ≥ 0.95 | ok |  |
| T3 | RMS change, zero -> Schroeder (dB) | -9.14244e-05 | 0.000132654 | 0.0002241 | ±0.5 | ok | zero 7 periods, Schroeder 7 periods |
| T3 | crest factor, zero phases (dB) | 26.2453 | 26.2559 | 0.01052 | ±1 | ok |  |
| T3 | crest factor, Schroeder (dB) | 5.99543 | 8.00224 | 2.007 | ±1 | **FAIL** |  |
| T4 | B's pulse after A's (ms) | 4000 | 4000 | 0.0003709 | ±10 | ok | tau_B - tau_A 4000.000 ms + first played sweeps +0.000 ms (log); 2 pairs; replay 4000.000 ms |
| T5 | envelope correlation (10 ms RMS) | 1 | 0.998889 | 0.001111 | ≥ 0.9 | ok |  |
| T5 | envelope correlation, right (10 ms RMS) | 1 | 0.998889 | 0.001111 | ≥ 0.9 | ok |  |
| T6 | centroid, p = 0 | 380.019 | 380.02 | 7.05e-05 | ±2 % | ok | 4 periods, 20.0 s held |
| T6 | centroid, p = 0.5 | 400.112 | 400.112 | 2.552e-05 | ±2 % | ok | 4 periods, 20.0 s held |
| T6 | centroid, p = 1 | 420.072 | 420.072 | 2.118e-05 | ±2 % | ok | 4 periods, 20.0 s held |
| T6 | centroid, Raw: start 0 dB, slope -0.4 dB/bin, curvature +0.0035 dB/bin² | 406.852 | 406.853 | 0.0003325 | ±2 % | ok | 4 periods, 20.1 s held |
| T7 | every CLIP read = the replay's sticky clip | 0 | 0 | 0 | exact | ok | 1745 reads, 0 within the host-time error of the first clip skipped; first clip L 340.528 s, R 340.528 s after T1 |
| T7 | CLIP 0 while the indicator < 0 dBFS | 0 | 0 | 0 | exact | ok | G 9: ind -3.06 dBFS, CLIP 0; G 8: ind +2.96 dBFS, CLIP 0; G 7: ind +8.98 dBFS, CLIP None (after the first predicted clip: not judged); G 6: ind +15.00 dBFS, CLIP None (after the first predicted clip: not judged); first predicted clip 340.528 s after T1 |
| T8 | REJECT[0] since connect | 0 | 0 | 0 | exact | ok | 1745 reads |
| T8 | envelope correlation (10 ms RMS) | 1 | 0.99996 | 4.016e-05 | ≥ 0.95 | ok |  |
| T8 | envelope correlation, right (10 ms RMS) | 1 | 0.99996 | 4.019e-05 | ≥ 0.95 | ok |  |
| T8 | stereo part | — | — | — | recorded | — | not played |

T0 lines (recorder): 2250.00 Hz -57.0 dBFS, 4500.00 Hz -57.0 dBFS, 4250.00 Hz -57.0 dBFS, 1750.00 Hz -57.0 dBFS, 250.00 Hz -57.0 dBFS, 2750.00 Hz -57.0 dBFS, 5000.00 Hz -57.0 dBFS, 4000.00 Hz -57.0 dBFS, 3750.00 Hz -57.0 dBFS, 750.00 Hz -57.0 dBFS, 1500.00 Hz -57.0 dBFS, 1000.00 Hz -57.0 dBFS

---

## Self-test: mutant: centroid +5 % (T6: OM0, OMD1 x 1.05)

Option B. Verdict: **FAIL**

Alignment: T1 onset at recorder sample 1034126.70; clock +19.999 ppm; gain -3.34 dB; polarity +; 51 anchors, residual 0.019 samples.

| Take | Feature | Expected | Measured | Error | Tolerance | Verdict | Note |
|---|---|---|---|---|---|---|---|
| T0 | floor RMS (recorder dBFS) | — | -47.0155 | — | recorded | — | quietest 5.0 s before T1; 21 lines |
| T1 | carrier (Hz, board time) | 997.969 | 997.969 | 1.895e-06 | ±0.02 | ok | recorder time 997.94951 Hz -> clock +20.00 ppm (session fit +20.00 ppm); T1's own delay -0.015 samples against the session's line, taken out (RH004) |
| T1 | envelope null spacing (ms, board time) | 253.624 | 253.623 | 0.001055 | ±0.5 | ok | 1 chain line(s) near the band taken out; 39 nulls in the first 10 s against the replay's; drift -1.06 +- 0.37 us per null; offset +4 us |
| T1 | main lobe period (s) | 255.653 | — | — | recorded | — | shown, not measured in 60 s |
| T1 | right / left gain (dB) | — | 2.01239e-05 | — | recorded | — | each against the replay over T1's 0.5 ... 10 s; session gains L -3.34, R -3.34 dB |
| T1 | right - left delay (samples) | — | -3.2107e-05 | — | recorded | — | -0.00 us; correlation 0.9997, polarity + |
| T2 | block 0 (261.6 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.001435 | ±5 | ok | 2 lobes; peak vs replay max 0.002 ms |
| T2 | block 1 (329.6 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.00465 | ±5 | ok | 2 lobes; peak vs replay max 0.003 ms |
| T2 | block 2 (392.0 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.009527 | ±5 | ok | 2 lobes; peak vs replay max 0.007 ms |
| T2 | block 3 (523.3 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.009627 | ±5 | ok | 2 lobes; peak vs replay max 0.010 ms |
| T2 | block 4 (659.3 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.005133 | ±5 | ok | 2 lobes; peak vs replay max 0.004 ms |
| T2 | block 5 (784.0 Hz) lobe period (ms) | 16001.2 | 16001.1 | 0.01463 | ±5 | ok | 2 lobes; peak vs replay max 0.008 ms |
| T2 | block 6 (1046.5 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.008253 | ±5 | ok | 2 lobes; peak vs replay max 0.008 ms |
| T2 | block 7 (130.8 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.001244 | ±5 | ok | 2 lobes; peak vs replay max 0.003 ms |
| T2 | envelope correlation (10 ms RMS) | 1 | 0.999929 | 7.133e-05 | ≥ 0.95 | ok |  |
| T2 | envelope correlation, right (10 ms RMS) | 1 | 0.999929 | 7.132e-05 | ≥ 0.95 | ok |  |
| T3 | RMS change, zero -> Schroeder (dB) | -9.14244e-05 | -4.92538e-06 | 8.65e-05 | ±0.5 | ok | zero 7 periods, Schroeder 7 periods |
| T3 | crest factor, zero phases (dB) | 26.2453 | 26.2557 | 0.01035 | ±1 | ok |  |
| T3 | crest factor, Schroeder (dB) | 5.99543 | 5.99982 | 0.00439 | ±1 | ok |  |
| T4 | B's pulse after A's (ms) | 4000 | 4000 | 0.0006599 | ±10 | ok | tau_B - tau_A 4000.000 ms + first played sweeps +0.000 ms (log); 2 pairs; replay 4000.000 ms |
| T5 | envelope correlation (10 ms RMS) | 1 | 0.998885 | 0.001115 | ≥ 0.9 | ok |  |
| T5 | envelope correlation, right (10 ms RMS) | 1 | 0.998884 | 0.001116 | ≥ 0.9 | ok |  |
| T6 | centroid, p = 0 | 380.019 | 399.017 | 4.999 | ±2 % | **FAIL** | 4 periods, 20.0 s held |
| T6 | centroid, p = 0.5 | 400.112 | 418.624 | 4.627 | ±2 % | **FAIL** | 4 periods, 20.0 s held |
| T6 | centroid, p = 1 | 420.072 | 432.729 | 3.013 | ±2 % | **FAIL** | 4 periods, 20.0 s held |
| T6 | centroid, Raw: start 0 dB, slope -0.4 dB/bin, curvature +0.0035 dB/bin² | 406.852 | 396.319 | 2.589 | ±2 % | **FAIL** | 4 periods, 20.1 s held |
| T7 | every CLIP read = the replay's sticky clip | 0 | 0 | 0 | exact | ok | 1745 reads, 0 within the host-time error of the first clip skipped; first clip L 340.528 s, R 340.528 s after T1 |
| T7 | CLIP 0 while the indicator < 0 dBFS | 0 | 0 | 0 | exact | ok | G 9: ind -3.06 dBFS, CLIP 0; G 8: ind +2.96 dBFS, CLIP 0; G 7: ind +8.98 dBFS, CLIP None (after the first predicted clip: not judged); G 6: ind +15.00 dBFS, CLIP None (after the first predicted clip: not judged); first predicted clip 340.528 s after T1 |
| T8 | REJECT[0] since connect | 0 | 0 | 0 | exact | ok | 1745 reads |
| T8 | envelope correlation (10 ms RMS) | 1 | 0.999968 | 3.238e-05 | ≥ 0.95 | ok |  |
| T8 | envelope correlation, right (10 ms RMS) | 1 | 0.999968 | 3.238e-05 | ≥ 0.95 | ok |  |
| T8 | stereo part | — | — | — | recorded | — | not played |

T0 lines (recorder): 3250.00 Hz -57.0 dBFS, 4250.00 Hz -57.0 dBFS, 2750.00 Hz -57.0 dBFS, 2500.00 Hz -57.0 dBFS, 3500.00 Hz -57.0 dBFS, 5000.00 Hz -57.0 dBFS, 500.00 Hz -57.0 dBFS, 2000.00 Hz -57.0 dBFS, 2250.00 Hz -57.0 dBFS, 250.00 Hz -57.0 dBFS, 3750.00 Hz -57.0 dBFS, 750.00 Hz -57.0 dBFS

---

## Self-test: mutant: period +11.45 ms (T2: OMD1 5592 -> 5588)

Option B. Verdict: **FAIL**

Alignment: T1 onset at recorder sample 1034126.68; clock +20.000 ppm; gain -3.12 dB; polarity +; 55 anchors, residual 0.031 samples.

| Take | Feature | Expected | Measured | Error | Tolerance | Verdict | Note |
|---|---|---|---|---|---|---|---|
| T0 | floor RMS (recorder dBFS) | — | -47.036 | — | recorded | — | quietest 5.0 s before T1; 21 lines |
| T1 | carrier (Hz, board time) | 997.969 | 997.969 | 2.282e-05 | ±0.02 | ok | recorder time 997.94953 Hz -> clock +19.98 ppm (session fit +20.00 ppm); T1's own delay +0.004 samples against the session's line, taken out (RH004) |
| T1 | envelope null spacing (ms, board time) | 253.624 | 253.624 | 0.0001164 | ±0.5 | ok | 1 chain line(s) near the band taken out; 39 nulls in the first 10 s against the replay's; drift -0.12 +- 0.55 us per null; offset -7 us |
| T1 | main lobe period (s) | 255.653 | — | — | recorded | — | shown, not measured in 60 s |
| T1 | right / left gain (dB) | — | -0.000418033 | — | recorded | — | each against the replay over T1's 0.5 ... 10 s; session gains L -3.12, R -3.12 dB |
| T1 | right - left delay (samples) | — | 9.79052e-05 | — | recorded | — | +0.00 us; correlation 0.9997, polarity + |
| T2 | block 0 (261.6 Hz) lobe period (ms) | 16001.2 | 16012.6 | 11.45 | ±5 | **FAIL** | 2 lobes; peak vs replay max 22.905 ms |
| T2 | block 1 (329.6 Hz) lobe period (ms) | 16001.2 | 16012.6 | 11.45 | ±5 | **FAIL** | 2 lobes; peak vs replay max 22.905 ms |
| T2 | block 2 (392.0 Hz) lobe period (ms) | 16001.2 | 16012.6 | 11.45 | ±5 | **FAIL** | 2 lobes; peak vs replay max 22.902 ms |
| T2 | block 3 (523.3 Hz) lobe period (ms) | 16001.2 | 16012.6 | 11.46 | ±5 | **FAIL** | 2 lobes; peak vs replay max 22.913 ms |
| T2 | block 4 (659.3 Hz) lobe period (ms) | 16001.2 | 16012.6 | 11.46 | ±5 | **FAIL** | 2 lobes; peak vs replay max 22.913 ms |
| T2 | block 5 (784.0 Hz) lobe period (ms) | 16001.2 | 16012.6 | 11.46 | ±5 | **FAIL** | 2 lobes; peak vs replay max 22.909 ms |
| T2 | block 6 (1046.5 Hz) lobe period (ms) | 16001.2 | 16012.6 | 11.45 | ±5 | **FAIL** | 2 lobes; peak vs replay max 22.902 ms |
| T2 | block 7 (130.8 Hz) lobe period (ms) | 16001.2 | 16012.6 | 11.45 | ±5 | **FAIL** | 2 lobes; peak vs replay max 22.901 ms |
| T2 | envelope correlation (10 ms RMS) | 1 | 0.988473 | 0.01153 | ≥ 0.95 | ok |  |
| T2 | envelope correlation, right (10 ms RMS) | 1 | 0.988473 | 0.01153 | ≥ 0.95 | ok |  |
| T3 | RMS change, zero -> Schroeder (dB) | -9.14244e-05 | -0.000133779 | 4.235e-05 | ±0.5 | ok | zero 7 periods, Schroeder 7 periods |
| T3 | crest factor, zero phases (dB) | 26.2453 | 26.2555 | 0.01014 | ±1 | ok |  |
| T3 | crest factor, Schroeder (dB) | 5.99543 | 5.99666 | 0.001237 | ±1 | ok |  |
| T4 | B's pulse after A's (ms) | 4000 | 4000 | 0.0003413 | ±10 | ok | tau_B - tau_A 4000.000 ms + first played sweeps +0.000 ms (log); 2 pairs; replay 4000.000 ms |
| T5 | envelope correlation (10 ms RMS) | 1 | 0.998653 | 0.001347 | ≥ 0.9 | ok |  |
| T5 | envelope correlation, right (10 ms RMS) | 1 | 0.998653 | 0.001347 | ≥ 0.9 | ok |  |
| T6 | centroid, p = 0 | 380.019 | 380.019 | 0.0001413 | ±2 % | ok | 4 periods, 20.0 s held |
| T6 | centroid, p = 0.5 | 400.112 | 400.112 | 4.823e-06 | ±2 % | ok | 4 periods, 20.0 s held |
| T6 | centroid, p = 1 | 420.072 | 420.073 | 4.034e-05 | ±2 % | ok | 4 periods, 20.0 s held |
| T6 | centroid, Raw: start 0 dB, slope -0.4 dB/bin, curvature +0.0035 dB/bin² | 406.852 | 406.851 | 0.0001881 | ±2 % | ok | 4 periods, 20.1 s held |
| T7 | every CLIP read = the replay's sticky clip | 0 | 0 | 0 | exact | ok | 1745 reads, 0 within the host-time error of the first clip skipped; first clip L 340.528 s, R 340.528 s after T1 |
| T7 | CLIP 0 while the indicator < 0 dBFS | 0 | 0 | 0 | exact | ok | G 9: ind -3.06 dBFS, CLIP 0; G 8: ind +2.96 dBFS, CLIP 0; G 7: ind +8.98 dBFS, CLIP None (after the first predicted clip: not judged); G 6: ind +15.00 dBFS, CLIP None (after the first predicted clip: not judged); first predicted clip 340.528 s after T1 |
| T8 | REJECT[0] since connect | 0 | 0 | 0 | exact | ok | 1745 reads |
| T8 | envelope correlation (10 ms RMS) | 1 | 0.999965 | 3.492e-05 | ≥ 0.95 | ok |  |
| T8 | envelope correlation, right (10 ms RMS) | 1 | 0.999965 | 3.492e-05 | ≥ 0.95 | ok |  |
| T8 | stereo part | — | — | — | recorded | — | not played |

T0 lines (recorder): 4250.00 Hz -57.0 dBFS, 750.00 Hz -57.0 dBFS, 3250.00 Hz -57.0 dBFS, 1500.00 Hz -57.0 dBFS, 1250.00 Hz -57.0 dBFS, 3500.00 Hz -57.0 dBFS, 4500.00 Hz -57.0 dBFS, 500.00 Hz -57.0 dBFS, 5000.00 Hz -57.0 dBFS, 4000.00 Hz -57.0 dBFS, 2500.00 Hz -57.0 dBFS, 3000.00 Hz -57.0 dBFS

---

## Self-test: mutant: a missing take (T4 not played)

Option B. Verdict: **FAIL**

Alignment: T1 onset at recorder sample 1005327.11; clock +20.000 ppm; gain -3.10 dB; polarity +; 61 anchors, residual 0.052 samples.
Missing in the log: T4.

| Take | Feature | Expected | Measured | Error | Tolerance | Verdict | Note |
|---|---|---|---|---|---|---|---|
| T4 | T4: found in the log | present | missing | 1 | exact | **FAIL** |  |
| T0 | floor RMS (recorder dBFS) | — | -46.9984 | — | recorded | — | quietest 5.0 s before T1; 20 lines |
| T1 | carrier (Hz, board time) | 997.969 | 997.969 | 4.064e-06 | ±0.02 | ok | recorder time 997.94950 Hz -> clock +20.00 ppm (session fit +20.00 ppm); T1's own delay -0.007 samples against the session's line, taken out (RH004) |
| T1 | envelope null spacing (ms, board time) | 253.624 | 253.623 | 0.0006099 | ±0.5 | ok | 1 chain line(s) near the band taken out; 39 nulls in the first 10 s against the replay's; drift -0.61 +- 0.50 us per null; offset +1 us |
| T1 | main lobe period (s) | 255.653 | — | — | recorded | — | shown, not measured in 60 s |
| T1 | right / left gain (dB) | — | -0.000987864 | — | recorded | — | each against the replay over T1's 0.5 ... 10 s; session gains L -3.10, R -3.10 dB |
| T1 | right - left delay (samples) | — | 0.000309049 | — | recorded | — | +0.01 us; correlation 0.9997, polarity + |
| T2 | block 0 (261.6 Hz) lobe period (ms) | 16001.2 | 16001.1 | 0.01506 | ±5 | ok | 2 lobes; peak vs replay max 0.010 ms |
| T2 | block 1 (329.6 Hz) lobe period (ms) | 16001.2 | 16001.1 | 0.01011 | ±5 | ok | 2 lobes; peak vs replay max 0.008 ms |
| T2 | block 2 (392.0 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.01314 | ±5 | ok | 2 lobes; peak vs replay max 0.010 ms |
| T2 | block 3 (523.3 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.002084 | ±5 | ok | 2 lobes; peak vs replay max 0.001 ms |
| T2 | block 4 (659.3 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.004906 | ±5 | ok | 2 lobes; peak vs replay max 0.013 ms |
| T2 | block 5 (784.0 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.00148 | ±5 | ok | 2 lobes; peak vs replay max 0.005 ms |
| T2 | block 6 (1046.5 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.00593 | ±5 | ok | 2 lobes; peak vs replay max 0.006 ms |
| T2 | block 7 (130.8 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.0005473 | ±5 | ok | 2 lobes; peak vs replay max 0.001 ms |
| T2 | envelope correlation (10 ms RMS) | 1 | 0.999825 | 0.0001747 | ≥ 0.95 | ok |  |
| T2 | envelope correlation, right (10 ms RMS) | 1 | 0.999825 | 0.0001748 | ≥ 0.95 | ok |  |
| T3 | RMS change, zero -> Schroeder (dB) | -9.14244e-05 | -3.04362e-05 | 6.099e-05 | ±0.5 | ok | zero 7 periods, Schroeder 7 periods |
| T3 | crest factor, zero phases (dB) | 26.2453 | 26.254 | 0.008711 | ±1 | ok |  |
| T3 | crest factor, Schroeder (dB) | 5.99543 | 5.99639 | 0.0009601 | ±1 | ok |  |
| T5 | envelope correlation (10 ms RMS) | 1 | 0.998974 | 0.001026 | ≥ 0.9 | ok |  |
| T5 | envelope correlation, right (10 ms RMS) | 1 | 0.998975 | 0.001025 | ≥ 0.9 | ok |  |
| T6 | centroid, p = 0 | 380.019 | 380.02 | 4.705e-05 | ±2 % | ok | 4 periods, 20.0 s held |
| T6 | centroid, p = 0.5 | 400.112 | 400.112 | 2.371e-05 | ±2 % | ok | 4 periods, 20.0 s held |
| T6 | centroid, p = 1 | 420.072 | 420.073 | 3.546e-05 | ±2 % | ok | 4 periods, 20.0 s held |
| T6 | centroid, Raw: start 0 dB, slope -0.4 dB/bin, curvature +0.0035 dB/bin² | 406.852 | 406.852 | 5.1e-05 | ±2 % | ok | 4 periods, 20.1 s held |
| T7 | every CLIP read = the replay's sticky clip | 0 | 0 | 0 | exact | ok | 1585 reads, 0 within the host-time error of the first clip skipped; first clip L 300.529 s, R 300.529 s after T1 |
| T7 | CLIP 0 while the indicator < 0 dBFS | 0 | 0 | 0 | exact | ok | G 9: ind -3.06 dBFS, CLIP 0; G 8: ind +2.96 dBFS, CLIP 0; G 7: ind +8.98 dBFS, CLIP None; G 6: ind +15.00 dBFS, CLIP None (after the first predicted clip: not judged); G 9: ind -3.06 dBFS, CLIP None (after the first predicted clip: not judged); first predicted clip 300.529 s after T1 |
| T8 | REJECT[0] since connect | 0 | 0 | 0 | exact | ok | 1585 reads |
| T8 | envelope correlation (10 ms RMS) | 1 | 0.999763 | 0.0002373 | ≥ 0.95 | ok |  |
| T8 | envelope correlation, right (10 ms RMS) | 1 | 0.999763 | 0.000237 | ≥ 0.95 | ok |  |
| T8 | stereo part | — | — | — | recorded | — | not played |

T0 lines (recorder): 1500.00 Hz -57.0 dBFS, 2750.00 Hz -57.0 dBFS, 3500.00 Hz -57.0 dBFS, 2000.00 Hz -57.0 dBFS, 1750.00 Hz -57.0 dBFS, 4750.00 Hz -57.0 dBFS, 4000.00 Hz -57.0 dBFS, 3250.00 Hz -57.0 dBFS, 2500.00 Hz -57.0 dBFS, 750.00 Hz -57.0 dBFS, 250.00 Hz -57.0 dBFS, 1250.00 Hz -57.0 dBFS

---

## Self-test: nominal, option B, a T6 hold followed by intermediate Raw settings

Option B. Verdict: **PASS** (each feature within 0.1 of its tolerance)

Alignment: T1 onset at recorder sample 1079614.59; clock +20.000 ppm; gain -3.10 dB; polarity +; 72 anchors, residual 0.029 samples.

| Take | Feature | Expected | Measured | Error | Tolerance | Verdict | Note |
|---|---|---|---|---|---|---|---|
| T0 | floor RMS (recorder dBFS) | — | -47.0331 | — | recorded | — | quietest 5.0 s before T1; 21 lines |
| T1 | carrier (Hz, board time) | 997.969 | 997.969 | 1.613e-05 | ±0.002 | ok | recorder time 997.94952 Hz -> clock +19.98 ppm (session fit +20.00 ppm); T1's own delay +0.002 samples against the session's line, taken out (RH004) |
| T1 | envelope null spacing (ms, board time) | 253.624 | 253.624 | 0.0004915 | ±0.05 | ok | 1 chain line(s) near the band taken out; 39 nulls in the first 10 s against the replay's; drift +0.49 +- 0.38 us per null; offset -2 us |
| T1 | main lobe period (s) | 255.653 | — | — | recorded | — | shown, not measured in 60 s |
| T1 | right / left gain (dB) | — | 0.000720202 | — | recorded | — | each against the replay over T1's 0.5 ... 10 s; session gains L -3.10, R -3.10 dB |
| T1 | right - left delay (samples) | — | 2.02367e-05 | — | recorded | — | +0.00 us; correlation 0.9997, polarity + |
| T2 | block 0 (261.6 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.001407 | ±0.5 | ok | 2 lobes; peak vs replay max 0.002 ms |
| T2 | block 1 (329.6 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.002835 | ±0.5 | ok | 2 lobes; peak vs replay max 0.003 ms |
| T2 | block 2 (392.0 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.001581 | ±0.5 | ok | 2 lobes; peak vs replay max 0.008 ms |
| T2 | block 3 (523.3 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.001704 | ±0.5 | ok | 2 lobes; peak vs replay max 0.004 ms |
| T2 | block 4 (659.3 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.009714 | ±0.5 | ok | 2 lobes; peak vs replay max 0.009 ms |
| T2 | block 5 (784.0 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.009635 | ±0.5 | ok | 2 lobes; peak vs replay max 0.009 ms |
| T2 | block 6 (1046.5 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.00661 | ±0.5 | ok | 2 lobes; peak vs replay max 0.005 ms |
| T2 | block 7 (130.8 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.01168 | ±0.5 | ok | 2 lobes; peak vs replay max 0.007 ms |
| T2 | envelope correlation (10 ms RMS) | 1 | 0.99981 | 0.0001897 | ≥ 0.995 | ok |  |
| T2 | envelope correlation, right (10 ms RMS) | 1 | 0.99981 | 0.0001899 | ≥ 0.995 | ok |  |
| T3 | RMS change, zero -> Schroeder (dB) | -9.14244e-05 | -0.000148989 | 5.757e-05 | ±0.05 | ok | zero 7 periods, Schroeder 7 periods |
| T3 | crest factor, zero phases (dB) | 26.2453 | 26.2552 | 0.009876 | ±0.1 | ok |  |
| T3 | crest factor, Schroeder (dB) | 5.99543 | 5.99913 | 0.003699 | ±0.1 | ok |  |
| T4 | B's pulse after A's (ms) | 4000 | 4000 | 0.0005278 | ±1 | ok | tau_B - tau_A 4000.000 ms + first played sweeps +0.000 ms (log); 2 pairs; replay 4000.000 ms |
| T5 | envelope correlation (10 ms RMS) | 1 | 0.998595 | 0.001405 | ≥ 0.99 | ok |  |
| T5 | envelope correlation, right (10 ms RMS) | 1 | 0.998596 | 0.001404 | ≥ 0.99 | ok |  |
| T6 | centroid, p = 0 | 380.019 | 380.019 | 8.082e-05 | ±0.2 % | ok | 4 periods, 20.0 s held |
| T6 | centroid, p = 0.5 | 400.112 | 400.112 | 1.204e-05 | ±0.2 % | ok | 4 periods, 20.0 s held |
| T6 | centroid, p = 1 | 420.072 | 420.072 | 0.0001007 | ±0.2 % | ok | 4 periods, 20.0 s held |
| T6 | centroid, Raw: start 0 dB, slope -0.4 dB/bin, curvature +0.0035 dB/bin² | 406.852 | 406.852 | 1.392e-05 | ±0.2 % | ok | 4 periods, 20.1 s held |
| T7 | every CLIP read = the replay's sticky clip | 0 | 0 | 0 | exact | ok | 1843 reads, 0 within the host-time error of the first clip skipped; first clip L 364.528 s, R 364.528 s after T1 |
| T7 | CLIP 0 while the indicator < 0 dBFS | 0 | 0 | 0 | exact | ok | G 9: ind -3.06 dBFS, CLIP 0; G 8: ind +2.96 dBFS, CLIP 0; G 7: ind +8.98 dBFS, CLIP None (after the first predicted clip: not judged); G 6: ind +15.00 dBFS, CLIP None (after the first predicted clip: not judged); first predicted clip 364.528 s after T1 |
| T8 | REJECT[0] since connect | 0 | 0 | 0 | exact | ok | 1843 reads |
| T8 | envelope correlation (10 ms RMS) | 1 | 0.999987 | 1.344e-05 | ≥ 0.995 | ok |  |
| T8 | envelope correlation, right (10 ms RMS) | 1 | 0.999987 | 1.344e-05 | ≥ 0.995 | ok |  |
| T8 | stereo part | — | — | — | recorded | — | not played |

T0 lines (recorder): 4750.00 Hz -57.0 dBFS, 1500.00 Hz -57.0 dBFS, 1250.00 Hz -57.0 dBFS, 4000.00 Hz -57.0 dBFS, 250.00 Hz -57.0 dBFS, 3250.00 Hz -57.0 dBFS, 3750.00 Hz -57.0 dBFS, 750.00 Hz -57.0 dBFS, 3500.00 Hz -57.0 dBFS, 3000.00 Hz -57.0 dBFS, 2500.00 Hz -57.0 dBFS, 5000.00 Hz -57.0 dBFS

---

## Self-test: nominal, option B, T7 back to G = 9 after the first clip

Option B. Verdict: **PASS** (each feature within 0.1 of its tolerance)

Alignment: T1 onset at recorder sample 1019348.40; clock +19.999 ppm; gain -3.10 dB; polarity +; 55 anchors, residual 0.026 samples.

| Take | Feature | Expected | Measured | Error | Tolerance | Verdict | Note |
|---|---|---|---|---|---|---|---|
| T0 | floor RMS (recorder dBFS) | — | -46.9988 | — | recorded | — | quietest 5.0 s before T1; 20 lines |
| T1 | carrier (Hz, board time) | 997.969 | 997.969 | 5.109e-06 | ±0.002 | ok | recorder time 997.94951 Hz -> clock +19.99 ppm (session fit +20.00 ppm); T1's own delay -0.012 samples against the session's line, taken out (RH004) |
| T1 | envelope null spacing (ms, board time) | 253.624 | 253.624 | 8.184e-05 | ±0.05 | ok | 1 chain line(s) near the band taken out; 39 nulls in the first 10 s against the replay's; drift -0.08 +- 0.41 us per null; offset +5 us |
| T1 | main lobe period (s) | 255.653 | — | — | recorded | — | shown, not measured in 60 s |
| T1 | right / left gain (dB) | — | -0.000334001 | — | recorded | — | each against the replay over T1's 0.5 ... 10 s; session gains L -3.10, R -3.10 dB |
| T1 | right - left delay (samples) | — | 4.75781e-05 | — | recorded | — | +0.00 us; correlation 0.9996, polarity + |
| T2 | block 0 (261.6 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.009395 | ±0.5 | ok | 2 lobes; peak vs replay max 0.009 ms |
| T2 | block 1 (329.6 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.009118 | ±0.5 | ok | 2 lobes; peak vs replay max 0.007 ms |
| T2 | block 2 (392.0 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.005953 | ±0.5 | ok | 2 lobes; peak vs replay max 0.007 ms |
| T2 | block 3 (523.3 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.004529 | ±0.5 | ok | 2 lobes; peak vs replay max 0.007 ms |
| T2 | block 4 (659.3 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.005881 | ±0.5 | ok | 2 lobes; peak vs replay max 0.006 ms |
| T2 | block 5 (784.0 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.008094 | ±0.5 | ok | 2 lobes; peak vs replay max 0.004 ms |
| T2 | block 6 (1046.5 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.003135 | ±0.5 | ok | 2 lobes; peak vs replay max 0.007 ms |
| T2 | block 7 (130.8 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.01193 | ±0.5 | ok | 2 lobes; peak vs replay max 0.008 ms |
| T2 | envelope correlation (10 ms RMS) | 1 | 0.99994 | 6.007e-05 | ≥ 0.995 | ok |  |
| T2 | envelope correlation, right (10 ms RMS) | 1 | 0.99994 | 6.007e-05 | ≥ 0.995 | ok |  |
| T3 | RMS change, zero -> Schroeder (dB) | -9.14244e-05 | 7.63154e-05 | 0.0001677 | ±0.05 | ok | zero 7 periods, Schroeder 7 periods |
| T3 | crest factor, zero phases (dB) | 26.2453 | 26.2546 | 0.009232 | ±0.1 | ok |  |
| T3 | crest factor, Schroeder (dB) | 5.99543 | 5.99796 | 0.002535 | ±0.1 | ok |  |
| T4 | B's pulse after A's (ms) | 4000 | 4000 | 0.001138 | ±1 | ok | tau_B - tau_A 4000.000 ms + first played sweeps +0.000 ms (log); 2 pairs; replay 4000.000 ms |
| T5 | envelope correlation (10 ms RMS) | 1 | 0.998808 | 0.001192 | ≥ 0.99 | ok |  |
| T5 | envelope correlation, right (10 ms RMS) | 1 | 0.998808 | 0.001192 | ≥ 0.99 | ok |  |
| T6 | centroid, p = 0 | 380.019 | 380.019 | 0.0002056 | ±0.2 % | ok | 4 periods, 20.0 s held |
| T6 | centroid, p = 0.5 | 400.112 | 400.111 | 0.000123 | ±0.2 % | ok | 4 periods, 20.0 s held |
| T6 | centroid, p = 1 | 420.072 | 420.073 | 5.158e-05 | ±0.2 % | ok | 4 periods, 20.0 s held |
| T6 | centroid, Raw: start 0 dB, slope -0.4 dB/bin, curvature +0.0035 dB/bin² | 406.852 | 406.85 | 0.0004004 | ±0.2 % | ok | 4 periods, 20.1 s held |
| T7 | every CLIP read = the replay's sticky clip | 0 | 0 | 0 | exact | ok | 1793 reads, 0 within the host-time error of the first clip skipped; first clip L 340.528 s, R 340.528 s after T1 |
| T7 | CLIP 0 while the indicator < 0 dBFS | 0 | 0 | 0 | exact | ok | G 9: ind -3.06 dBFS, CLIP 0; G 8: ind +2.96 dBFS, CLIP 0; G 7: ind +8.98 dBFS, CLIP None (after the first predicted clip: not judged); G 6: ind +15.00 dBFS, CLIP None (after the first predicted clip: not judged); G 9: ind -3.06 dBFS, CLIP None (after the first predicted clip: not judged); first predicted clip 340.528 s after T1 |
| T8 | REJECT[0] since connect | 0 | 0 | 0 | exact | ok | 1793 reads |
| T8 | envelope correlation (10 ms RMS) | 1 | 0.999939 | 6.051e-05 | ≥ 0.995 | ok |  |
| T8 | envelope correlation, right (10 ms RMS) | 1 | 0.999939 | 6.058e-05 | ≥ 0.995 | ok |  |
| T8 | stereo part | — | — | — | recorded | — | not played |

T0 lines (recorder): 1000.00 Hz -57.0 dBFS, 2000.00 Hz -57.0 dBFS, 2250.00 Hz -57.0 dBFS, 1500.00 Hz -57.0 dBFS, 4750.00 Hz -57.0 dBFS, 2750.00 Hz -57.0 dBFS, 5000.00 Hz -57.0 dBFS, 4500.00 Hz -57.0 dBFS, 3000.00 Hz -57.0 dBFS, 3500.00 Hz -57.0 dBFS, 250.00 Hz -57.0 dBFS, 2500.00 Hz -57.0 dBFS
