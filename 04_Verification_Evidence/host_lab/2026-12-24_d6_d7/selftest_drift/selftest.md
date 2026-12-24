# analyze_lab_recording.py — self-test on synthetic recordings

LAB_BOARD_PLAN_2026-12-16 §5 B0 item 4. The recordings are synthesized from a scripted session of the Lab on a virtual board (lab_session_sim.py): the Lab's own controller, a step log in the real format, then the truth rendered at +20 ppm with a random offset, the 250 Hz comb at −57 dBFS and white noise at −80 dBFS (option B), or the board's PCM (option A). The nominal recordings must give every feature within one tenth of its tolerance; each mutant must be caught by its own feature and by nothing else.

Result: **PASS**

| Case | Verdict of the analysis | Self-test | Detail |
|---|---|---|---|
| option B, the recorder's clock drifting (14 exp(-t / 120 s) samples beyond +20 ppm) | PASS | ok | all within 1 of tolerance; clock error 0.0000 ppm, T1 onset error 0.013 samples (with T1's own delay; the session's line alone: 6.838) |
| the same without T1's own delay (the analysis of 2026-12-23): T1 must fail | FAIL | ok | caught by: ['T1 carrier (Hz, board time)', 'T1 envelope null spacing (ms, board time)'] |

---

## Self-test: option B, the recorder's clock drifting (14 exp(-t / 120 s) samples beyond +20 ppm)

Option B. Verdict: **PASS**

Alignment: T1 onset at recorder sample 1034131.54; clock +19.750 ppm; gain -3.13 dB; polarity +; 55 anchors, residual 0.346 samples.

| Take | Feature | Expected | Measured | Error | Tolerance | Verdict | Note |
|---|---|---|---|---|---|---|---|
| T0 | floor RMS (recorder dBFS) | — | -47.0008 | — | recorded | — | quietest 5.0 s before T1; 20 lines |
| T1 | carrier (Hz, board time) | 997.969 | 997.971 | 0.001078 | ±0.02 | ok | recorder time 997.95083 Hz -> clock +18.67 ppm (session fit +19.75 ppm); T1's own delay +6.825 samples against the session's line, taken out (RH004) |
| T1 | envelope null spacing (ms, board time) | 253.624 | 253.528 | 0.09624 | ±0.5 | ok | 2 chain line(s) near the band taken out; 8 nulls in the first 10 s against the replay's; drift -96.24 +- 33.18 us per null; offset -114 us |
| T1 | main lobe period (s) | 255.653 | — | — | recorded | — | shown, not measured in 60 s |
| T1 | right / left gain (dB) | — | 0.000397656 | — | recorded | — | each against the replay over T1's 0.5 ... 10 s; session gains L -3.13, R -3.13 dB |
| T1 | right - left delay (samples) | — | 5.43123e-06 | — | recorded | — | +0.00 us; correlation 0.9996, polarity + |
| T2 | block 0 (261.6 Hz) lobe period (ms) | 16001.2 | 16001.1 | 0.02433 | ±5 | ok | 2 lobes; peak vs replay max 0.055 ms |
| T2 | block 1 (329.6 Hz) lobe period (ms) | 16001.2 | 16001.1 | 0.01111 | ±5 | ok | 2 lobes; peak vs replay max 0.046 ms |
| T2 | block 2 (392.0 Hz) lobe period (ms) | 16001.2 | 16001.1 | 0.02768 | ±5 | ok | 2 lobes; peak vs replay max 0.054 ms |
| T2 | block 3 (523.3 Hz) lobe period (ms) | 16001.2 | 16001.1 | 0.01688 | ±5 | ok | 2 lobes; peak vs replay max 0.048 ms |
| T2 | block 4 (659.3 Hz) lobe period (ms) | 16001.2 | 16001.1 | 0.01616 | ±5 | ok | 2 lobes; peak vs replay max 0.046 ms |
| T2 | block 5 (784.0 Hz) lobe period (ms) | 16001.2 | 16001.1 | 0.02534 | ±5 | ok | 2 lobes; peak vs replay max 0.049 ms |
| T2 | block 6 (1046.5 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.008714 | ±5 | ok | 2 lobes; peak vs replay max 0.043 ms |
| T2 | block 7 (130.8 Hz) lobe period (ms) | 16001.2 | 16001.1 | 0.02062 | ±5 | ok | 2 lobes; peak vs replay max 0.050 ms |
| T2 | envelope correlation (10 ms RMS) | 1 | 0.999924 | 7.597e-05 | ≥ 0.95 | ok |  |
| T2 | envelope correlation, right (10 ms RMS) | 1 | 0.999924 | 7.6e-05 | ≥ 0.95 | ok |  |
| T3 | RMS change, zero -> Schroeder (dB) | -9.14244e-05 | 0.000173366 | 0.0002648 | ±0.5 | ok | zero 7 periods, Schroeder 7 periods |
| T3 | crest factor, zero phases (dB) | 26.2453 | 26.2554 | 0.01012 | ±1 | ok |  |
| T3 | crest factor, Schroeder (dB) | 5.99543 | 5.99897 | 0.003548 | ±1 | ok |  |
| T4 | B's pulse after A's (ms) | 4000 | 4000 | 0.0009623 | ±10 | ok | tau_B - tau_A 4000.000 ms + first played sweeps +0.000 ms (log); 2 pairs; replay 4000.000 ms |
| T5 | envelope correlation (10 ms RMS) | 1 | 0.99875 | 0.00125 | ≥ 0.9 | ok |  |
| T5 | envelope correlation, right (10 ms RMS) | 1 | 0.99875 | 0.00125 | ≥ 0.9 | ok |  |
| T6 | centroid, p = 0 | 380.019 | 380.02 | 0.0001436 | ±2 % | ok | 4 periods, 20.0 s held |
| T6 | centroid, p = 0.5 | 400.112 | 400.112 | 2.566e-05 | ±2 % | ok | 4 periods, 20.0 s held |
| T6 | centroid, p = 1 | 420.072 | 420.072 | 0.0001013 | ±2 % | ok | 4 periods, 20.0 s held |
| T6 | centroid, Raw: start 0 dB, slope -0.4 dB/bin, curvature +0.0035 dB/bin² | 406.852 | 406.851 | 4.004e-05 | ±2 % | ok | 4 periods, 20.1 s held |
| T7 | every CLIP read = the replay's sticky clip | 0 | 0 | 0 | exact | ok | 1745 reads, 0 within the host-time error of the first clip skipped; first clip L 340.528 s, R 340.528 s after T1 |
| T7 | CLIP 0 while the indicator < 0 dBFS | 0 | 0 | 0 | exact | ok | G 9: ind -3.06 dBFS, CLIP 0; G 8: ind +2.96 dBFS, CLIP 0; G 7: ind +8.98 dBFS, CLIP None (after the first predicted clip: not judged); G 6: ind +15.00 dBFS, CLIP None (after the first predicted clip: not judged); first predicted clip 340.528 s after T1 |
| T8 | REJECT[0] since connect | 0 | 0 | 0 | exact | ok | 1745 reads |
| T8 | envelope correlation (10 ms RMS) | 1 | 0.999968 | 3.212e-05 | ≥ 0.95 | ok |  |
| T8 | envelope correlation, right (10 ms RMS) | 1 | 0.999968 | 3.211e-05 | ≥ 0.95 | ok |  |
| T8 | stereo part | — | — | — | recorded | — | not played |

T0 lines (recorder): 4500.00 Hz -57.0 dBFS, 500.00 Hz -57.0 dBFS, 250.00 Hz -57.0 dBFS, 4000.00 Hz -57.0 dBFS, 1500.00 Hz -57.0 dBFS, 3000.00 Hz -57.0 dBFS, 3250.00 Hz -57.0 dBFS, 750.00 Hz -57.0 dBFS, 1250.00 Hz -57.0 dBFS, 5000.00 Hz -57.0 dBFS, 3500.00 Hz -57.0 dBFS, 4750.00 Hz -57.0 dBFS

---

## Self-test: the same without T1's own delay (the analysis of 2026-12-23): T1 must fail

Option B. Verdict: **FAIL**

Alignment: T1 onset at recorder sample 1034131.54; clock +19.751 ppm; gain -3.13 dB; polarity +; 55 anchors, residual 0.347 samples.

| Take | Feature | Expected | Measured | Error | Tolerance | Verdict | Note |
|---|---|---|---|---|---|---|---|
| T0 | floor RMS (recorder dBFS) | — | -47.0358 | — | recorded | — | quietest 5.0 s before T1; 21 lines |
| T1 | carrier (Hz, board time) | 997.969 | 998.02 | 0.05102 | ±0.02 | **FAIL** | recorder time 998.00077 Hz -> clock -31.37 ppm (session fit +19.75 ppm); T1's own delay +0.000 samples against the session's line, taken out (RH004) |
| T1 | envelope null spacing (ms, board time) | 253.624 | — | — | ±0.5 | **FAIL** | 0 usable nulls |
| T1 | main lobe period (s) | 255.653 | — | — | recorded | — | shown, not measured in 60 s |
| T1 | right / left gain (dB) | — | -0.000949491 | — | recorded | — | each against the replay over T1's 0.5 ... 10 s; session gains L -3.13, R -3.13 dB |
| T1 | right - left delay (samples) | — | -2.04203e-05 | — | recorded | — | -0.00 us; correlation 0.9997, polarity + |
| T2 | block 0 (261.6 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.004591 | ±5 | ok | 2 lobes; peak vs replay max 0.040 ms |
| T2 | block 1 (329.6 Hz) lobe period (ms) | 16001.2 | 16001.1 | 0.01573 | ±5 | ok | 2 lobes; peak vs replay max 0.044 ms |
| T2 | block 2 (392.0 Hz) lobe period (ms) | 16001.2 | 16001.1 | 0.01479 | ±5 | ok | 2 lobes; peak vs replay max 0.056 ms |
| T2 | block 3 (523.3 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.003022 | ±5 | ok | 2 lobes; peak vs replay max 0.042 ms |
| T2 | block 4 (659.3 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.006623 | ±5 | ok | 2 lobes; peak vs replay max 0.039 ms |
| T2 | block 5 (784.0 Hz) lobe period (ms) | 16001.2 | 16001.1 | 0.01004 | ±5 | ok | 2 lobes; peak vs replay max 0.046 ms |
| T2 | block 6 (1046.5 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.003785 | ±5 | ok | 2 lobes; peak vs replay max 0.041 ms |
| T2 | block 7 (130.8 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.001917 | ±5 | ok | 2 lobes; peak vs replay max 0.047 ms |
| T2 | envelope correlation (10 ms RMS) | 1 | 0.999908 | 9.205e-05 | ≥ 0.95 | ok |  |
| T2 | envelope correlation, right (10 ms RMS) | 1 | 0.999908 | 9.226e-05 | ≥ 0.95 | ok |  |
| T3 | RMS change, zero -> Schroeder (dB) | -9.14244e-05 | -6.11299e-06 | 8.531e-05 | ±0.5 | ok | zero 7 periods, Schroeder 7 periods |
| T3 | crest factor, zero phases (dB) | 26.2453 | 26.2556 | 0.01028 | ±1 | ok |  |
| T3 | crest factor, Schroeder (dB) | 5.99543 | 5.99907 | 0.003642 | ±1 | ok |  |
| T4 | B's pulse after A's (ms) | 4000 | 4000 | 0.0006798 | ±10 | ok | tau_B - tau_A 4000.000 ms + first played sweeps +0.000 ms (log); 2 pairs; replay 4000.000 ms |
| T5 | envelope correlation (10 ms RMS) | 1 | 0.998692 | 0.001308 | ≥ 0.9 | ok |  |
| T5 | envelope correlation, right (10 ms RMS) | 1 | 0.998692 | 0.001308 | ≥ 0.9 | ok |  |
| T6 | centroid, p = 0 | 380.019 | 380.02 | 8.524e-05 | ±2 % | ok | 4 periods, 20.0 s held |
| T6 | centroid, p = 0.5 | 400.112 | 400.112 | 5.511e-07 | ±2 % | ok | 4 periods, 20.0 s held |
| T6 | centroid, p = 1 | 420.072 | 420.072 | 5.355e-05 | ±2 % | ok | 4 periods, 20.0 s held |
| T6 | centroid, Raw: start 0 dB, slope -0.4 dB/bin, curvature +0.0035 dB/bin² | 406.852 | 406.852 | 8.858e-05 | ±2 % | ok | 4 periods, 20.1 s held |
| T7 | every CLIP read = the replay's sticky clip | 0 | 0 | 0 | exact | ok | 1745 reads, 0 within the host-time error of the first clip skipped; first clip L 340.528 s, R 340.528 s after T1 |
| T7 | CLIP 0 while the indicator < 0 dBFS | 0 | 0 | 0 | exact | ok | G 9: ind -3.06 dBFS, CLIP 0; G 8: ind +2.96 dBFS, CLIP 0; G 7: ind +8.98 dBFS, CLIP None (after the first predicted clip: not judged); G 6: ind +15.00 dBFS, CLIP None (after the first predicted clip: not judged); first predicted clip 340.528 s after T1 |
| T8 | REJECT[0] since connect | 0 | 0 | 0 | exact | ok | 1745 reads |
| T8 | envelope correlation (10 ms RMS) | 1 | 0.999969 | 3.123e-05 | ≥ 0.95 | ok |  |
| T8 | envelope correlation, right (10 ms RMS) | 1 | 0.999969 | 3.122e-05 | ≥ 0.95 | ok |  |
| T8 | stereo part | — | — | — | recorded | — | not played |

T0 lines (recorder): 2750.00 Hz -57.0 dBFS, 250.00 Hz -57.0 dBFS, 4500.00 Hz -57.0 dBFS, 4750.00 Hz -57.0 dBFS, 3000.00 Hz -57.0 dBFS, 3250.00 Hz -57.0 dBFS, 1750.00 Hz -57.0 dBFS, 1500.00 Hz -57.0 dBFS, 1250.00 Hz -57.0 dBFS, 4250.00 Hz -57.0 dBFS, 750.00 Hz -57.0 dBFS, 4000.00 Hz -57.0 dBFS
