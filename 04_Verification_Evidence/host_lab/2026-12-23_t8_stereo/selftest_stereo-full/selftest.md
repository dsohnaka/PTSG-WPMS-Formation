# analyze_lab_recording.py — self-test on synthetic recordings

LAB_BOARD_PLAN_2026-12-16 §5 B0 item 4. The recordings are synthesized from a scripted session of the Lab on a virtual board (lab_session_sim.py): the Lab's own controller, a step log in the real format, then the truth rendered at +20 ppm with a random offset, the 250 Hz comb at −57 dBFS and white noise at −80 dBFS (option B), or the board's PCM (option A). The nominal recordings must give every feature within one tenth of its tolerance; each mutant must be caught by its own feature and by nothing else.

Result: **PASS**

| Case | Verdict of the analysis | Self-test | Detail |
|---|---|---|---|
| nominal, option B, whole session with the stereo part | PASS | ok | all within 0.1 of tolerance; clock error 0.0004 ppm, T1 onset error 0.000 samples |
| nominal, option A, whole session with the stereo part (E-BIT) | PASS | ok | all within 0.1 of tolerance; clock error 0.0000 ppm, T1 onset error 0.000 samples |

---

## Self-test: nominal, option B, whole session with the stereo part

Option B. Verdict: **PASS** (each feature within 0.1 of its tolerance)

Alignment: T1 onset at recorder sample 1034126.68; clock +20.000 ppm; gain -3.10 dB; polarity +; 78 anchors, residual 0.036 samples.

| Take | Feature | Expected | Measured | Error | Tolerance | Verdict | Note |
|---|---|---|---|---|---|---|---|
| T0 | floor RMS (recorder dBFS) | — | -47.0372 | — | recorded | — | quietest 5.0 s before T1; 21 lines |
| T1 | carrier (Hz, board time) | 997.969 | 997.969 | 6.182e-06 | ±0.002 | ok | recorder time 997.94951 Hz -> clock +19.99 ppm (session fit +20.00 ppm) |
| T1 | envelope null spacing (ms, board time) | 253.624 | 253.624 | 1.649e-05 | ±0.05 | ok | 1 chain line(s) near the band taken out; 39 nulls in the first 10 s against the replay's; drift +0.02 +- 0.63 us per null; offset -6 us |
| T1 | main lobe period (s) | 255.653 | — | — | recorded | — | shown, not measured in 60 s |
| T1 | right / left gain (dB) | — | -0.000133483 | — | recorded | — | each against the replay over T1's 0.5 ... 10 s; session gains L -3.10, R -3.10 dB |
| T1 | right - left delay (samples) | — | 4.03335e-05 | — | recorded | — | +0.00 us; correlation 0.9997, polarity + |
| T2 | block 0 (261.6 Hz) lobe period (ms) | 16001.2 | 16001.1 | 0.01201 | ±0.5 | ok | 2 lobes; peak vs replay max 0.008 ms |
| T2 | block 1 (329.6 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.003417 | ±0.5 | ok | 2 lobes; peak vs replay max 0.002 ms |
| T2 | block 2 (392.0 Hz) lobe period (ms) | 16001.2 | 16001.1 | 0.01666 | ±0.5 | ok | 2 lobes; peak vs replay max 0.010 ms |
| T2 | block 3 (523.3 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.003387 | ±0.5 | ok | 2 lobes; peak vs replay max 0.003 ms |
| T2 | block 4 (659.3 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.004897 | ±0.5 | ok | 2 lobes; peak vs replay max 0.002 ms |
| T2 | block 5 (784.0 Hz) lobe period (ms) | 16001.2 | 16001.1 | 0.0173 | ±0.5 | ok | 2 lobes; peak vs replay max 0.013 ms |
| T2 | block 6 (1046.5 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.00113 | ±0.5 | ok | 2 lobes; peak vs replay max 0.001 ms |
| T2 | block 7 (130.8 Hz) lobe period (ms) | 16001.2 | 16001.2 | 0.008957 | ±0.5 | ok | 2 lobes; peak vs replay max 0.006 ms |
| T2 | envelope correlation (10 ms RMS) | 1 | 0.999943 | 5.732e-05 | ≥ 0.995 | ok |  |
| T2 | envelope correlation, right (10 ms RMS) | 1 | 0.999943 | 5.741e-05 | ≥ 0.995 | ok |  |
| T3 | RMS change, zero -> Schroeder (dB) | -9.14244e-05 | 0.000124202 | 0.0002156 | ±0.05 | ok | zero 7 periods, Schroeder 7 periods |
| T3 | crest factor, zero phases (dB) | 26.2453 | 26.2554 | 0.0101 | ±0.1 | ok |  |
| T3 | crest factor, Schroeder (dB) | 5.99543 | 5.99973 | 0.004302 | ±0.1 | ok |  |
| T4 | B's pulse after A's (ms) | 4000 | 4000 | 0.0001029 | ±1 | ok | tau_B - tau_A 4000.000 ms + first played sweeps +0.000 ms (log); 2 pairs; replay 4000.000 ms |
| T5 | envelope correlation (10 ms RMS) | 1 | 0.99875 | 0.00125 | ≥ 0.99 | ok |  |
| T5 | envelope correlation, right (10 ms RMS) | 1 | 0.998748 | 0.001252 | ≥ 0.99 | ok |  |
| T6 | centroid, p = 0 | 380.019 | 380.02 | 0.0001458 | ±0.2 % | ok | 4 periods, 20.0 s held |
| T6 | centroid, p = 0.5 | 400.112 | 400.112 | 3.339e-05 | ±0.2 % | ok | 4 periods, 20.0 s held |
| T6 | centroid, p = 1 | 420.072 | 420.072 | 9.715e-05 | ±0.2 % | ok | 4 periods, 20.0 s held |
| T6 | centroid, Raw: start 0 dB, slope -0.4 dB/bin, curvature +0.0035 dB/bin² | 406.852 | 406.851 | 4.586e-05 | ±0.2 % | ok | 4 periods, 20.1 s held |
| T7 | every CLIP read = the replay's sticky clip | 0 | 0 | 0 | exact | ok | 1950 reads, 0 within the host-time error of the first clip skipped; first clip L 340.528 s, R 340.528 s after T1 |
| T7 | CLIP 0 while the indicator < 0 dBFS | 0 | 0 | 0 | exact | ok | G 9: ind -3.06 dBFS, CLIP 0; G 8: ind +2.96 dBFS, CLIP 0; G 7: ind +8.98 dBFS, CLIP None (after the first predicted clip: not judged); G 6: ind +15.00 dBFS, CLIP None (after the first predicted clip: not judged); G 9: ind -3.06 dBFS, CLIP None (after the first predicted clip: not judged); first predicted clip 340.528 s after T1 |
| T8 | REJECT[0] since connect | 0 | 0 | 0 | exact | ok | 1950 reads |
| T8 | envelope correlation (10 ms RMS) | 1 | 0.999673 | 0.0003267 | ≥ 0.995 | ok |  |
| T8 | envelope correlation, right (10 ms RMS) | 1 | 0.999652 | 0.0003478 | ≥ 0.995 | ok |  |
| T8 | stereo: E1, replay samples with L != R before step 5 | 0 | 0 | 0 | exact | ok | 29.31 s from step 1; the first 0.25 s of step 4 bit for bit; step 4 at 378.535 s, step 5 at 385.837 s after T1, OMD2 +9 LSB |
| T8 | stereo: largest |rho_rec - rho_replay| | 0 | 0.000430201 | 0.0004302 | ±0.015 | ok | at step 5 +1.80 s; mean 0.0001; 272 windows of 0.2 s, 0 below -50 dBFS skipped; 20 comb lines notched; right -0.000 dB, +0.000 samples (T1) taken out |
| T8 | stereo: E3, largest |rho| in 2 s windows, recording | 0 | 0.0331267 | 0.03313 | ≤ 0.1 | ok | 33 windows, from 2 s after step 5 |
| T8 | stereo: E3, largest |rho| in 2 s windows, replay | 0 | 0.0330716 | 0.03307 | ≤ 0.1 | ok | 33 windows, from 2 s after step 5 |
| T8 | stereo: left envelope from step 5 | 1 | 1 | 3.097e-07 | ≥ 0.97 | ok | 20.0 s, 10 ms RMS |
| T8 | stereo: right envelope from step 5 | 1 | 0.999996 | 3.503e-06 | ≥ 0.97 | ok | 20.0 s, 10 ms RMS |

T0 lines (recorder): 4000.00 Hz -57.0 dBFS, 1250.00 Hz -57.0 dBFS, 1750.00 Hz -57.0 dBFS, 2250.00 Hz -57.0 dBFS, 4500.00 Hz -57.0 dBFS, 750.00 Hz -57.0 dBFS, 500.00 Hz -57.0 dBFS, 3000.00 Hz -57.0 dBFS, 250.00 Hz -57.0 dBFS, 2000.00 Hz -57.0 dBFS, 2500.00 Hz -57.0 dBFS, 4750.00 Hz -57.0 dBFS

---

## Self-test: nominal, option A, whole session with the stereo part (E-BIT)

Option A. Verdict: **PASS** (each feature within 0.1 of its tolerance)

Alignment: T1 onset at recorder sample 1034106.00; clock +0.000 ppm; gain -0.00 dB; polarity +; 89 anchors, residual 0.031 samples.

| Take | Feature | Expected | Measured | Error | Tolerance | Verdict | Note |
|---|---|---|---|---|---|---|---|
| T0 | floor RMS (recorder dBFS) | — | -240 | — | recorded | — | quietest 5.0 s before T1; 0 lines |
| T0 | WPMS output exactly 0 (C4-D6) | True | True | 0 | exact | ok |  |
| T1 | carrier (Hz, board time) | 997.969 | 997.969 | 4.047e-09 | ±0.002 | ok | recorder time 997.96946 Hz -> clock -0.00 ppm (session fit +0.00 ppm) |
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
| T2 | envelope correlation, right (10 ms RMS) | 1 | 1 | 5.551e-15 | ≥ 0.999 | ok |  |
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
| T7 | every CLIP read = the replay's sticky clip | 0 | 0 | 0 | exact | ok | 1950 reads, 0 within the host-time error of the first clip skipped; first clip L 340.528 s, R 340.528 s after T1 |
| T7 | CLIP 0 while the indicator < 0 dBFS | 0 | 0 | 0 | exact | ok | G 9: ind -3.06 dBFS, CLIP 0; G 8: ind +2.96 dBFS, CLIP 0; G 7: ind +8.98 dBFS, CLIP None (after the first predicted clip: not judged); G 6: ind +15.00 dBFS, CLIP None (after the first predicted clip: not judged); G 9: ind -3.06 dBFS, CLIP None (after the first predicted clip: not judged); first predicted clip 340.528 s after T1 |
| T8 | REJECT[0] since connect | 0 | 0 | 0 | exact | ok | 1950 reads |
| T8 | envelope correlation (10 ms RMS) | 1 | 1 | 4.273e-09 | ≥ 0.999 | ok |  |
| T8 | envelope correlation, right (10 ms RMS) | 1 | 1 | 4.524e-09 | ≥ 0.999 | ok |  |
| T8 | stereo: E1, replay samples with L != R before step 5 | 0 | 0 | 0 | exact | ok | 29.31 s from step 1; the first 0.25 s of step 4 bit for bit; step 4 at 378.535 s, step 5 at 385.837 s after T1, OMD2 +9 LSB |
| T8 | stereo: largest |rho_rec - rho_replay| | 0 | 5.45994e-06 | 5.46e-06 | ±0.002 | ok | at step 5 +4.50 s; mean 0.0000; 272 windows of 0.2 s, 0 below -50 dBFS skipped; 0 comb lines notched; right +0.000 dB, +0.000 samples (T1) taken out |
| T8 | stereo: E3, largest |rho| in 2 s windows, recording | 0 | 0.0330229 | 0.03302 | ≤ 0.1 | ok | 33 windows, from 2 s after step 5 |
| T8 | stereo: E3, largest |rho| in 2 s windows, replay | 0 | 0.0330223 | 0.03302 | ≤ 0.1 | ok | 33 windows, from 2 s after step 5 |
| T8 | stereo: left envelope from step 5 | 1 | 1 | 1.854e-14 | ≥ 0.999 | ok | 20.0 s, 10 ms RMS |
| T8 | stereo: right envelope from step 5 | 1 | 1 | 2.548e-13 | ≥ 0.999 | ok | 20.0 s, 10 ms RMS |
| T8 | E-BIT: 8 windows of 0.25 s at take start + 2 s, both channels | 0 | 0 | 0 | exact | ok | 192000 samples compared (24-bit capture) |
