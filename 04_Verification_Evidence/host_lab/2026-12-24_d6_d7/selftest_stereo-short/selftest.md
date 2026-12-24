# analyze_lab_recording.py — self-test on synthetic recordings

LAB_BOARD_PLAN_2026-12-16 §5 B0 item 4. The recordings are synthesized from a scripted session of the Lab on a virtual board (lab_session_sim.py): the Lab's own controller, a step log in the real format, then the truth rendered at +20 ppm with a random offset, the 250 Hz comb at −57 dBFS and white noise at −80 dBFS (option B), or the board's PCM (option A). The nominal recordings must give every feature within one tenth of its tolerance; each mutant must be caught by its own feature and by nothing else.

Result: **PASS**

| Case | Verdict of the analysis | Self-test | Detail |
|---|---|---|---|
| nominal, option B, T1 and T8 only (--takes T1,T8) | PASS | ok | all within 0.1 of tolerance; clock error 0.0044 ppm, T1 onset error 0.033 samples |
| option B, T1 and T8 only, a chain like the board session's (no comb, -0.7 dB above 3 kHz, nothing above 22 kHz, floor -77.6 dBFS, right -0.046 dB and +0.3 samples) | PASS | ok | all within 1 of tolerance; clock error 0.0006 ppm, T1 onset error 0.033 samples |
| mutant: right chirp +18 LSB instead of +9 | FAIL | ok | caught by: ['T8 stereo: largest |rho_rec - rho_replay|'] |
| mutant: right channel 400 samples late from step 4 | FAIL | ok | caught by: ['T8 stereo: largest |rho_rec - rho_replay|'] |
| mutant: mono recording (right = left) | FAIL | ok | caught by: ['T8 stereo: largest |rho_rec - rho_replay|'] |
| mutant: L and R exchanged from step 5 | FAIL | ok | caught by: ['T8 stereo: left envelope from step 5', 'T8 stereo: right envelope from step 5'] |

---

## Self-test: nominal, option B, T1 and T8 only (--takes T1,T8)

Option B. Verdict: **PASS** (each feature within 0.1 of its tolerance)

Alignment: T1 onset at recorder sample 1034126.71; clock +20.004 ppm; gain -3.19 dB; polarity +; 23 anchors, residual 0.003 samples.

| Take | Feature | Expected | Measured | Error | Tolerance | Verdict | Note |
|---|---|---|---|---|---|---|---|
| T0 | floor RMS (recorder dBFS) | — | -47.0372 | — | recorded | — | quietest 5.0 s before T1; 21 lines |
| T1 | carrier (Hz, board time) | 997.969 | 997.969 | 1.404e-05 | ±0.002 | ok | recorder time 997.94949 Hz -> clock +20.02 ppm (session fit +20.00 ppm); T1's own delay -0.066 samples against the session's line, taken out (RH004) |
| T1 | envelope null spacing (ms, board time) | 253.624 | 253.624 | 0.0001704 | ±0.05 | ok | 1 chain line(s) near the band taken out; 39 nulls in the first 10 s against the replay's; drift +0.17 +- 0.51 us per null; offset -1 us |
| T1 | main lobe period (s) | 255.653 | — | — | recorded | — | shown, not measured in 60 s |
| T1 | right / left gain (dB) | — | 0.000131214 | — | recorded | — | each against the replay over T1's 0.5 ... 10 s; session gains L -3.19, R -3.19 dB |
| T1 | right - left delay (samples) | — | 0.000107414 | — | recorded | — | +0.00 us; correlation 0.9997, polarity + |
| T7 | every CLIP read = the replay's sticky clip | 0 | 0 | 0 | exact | ok | 566 reads, 0 within the host-time error of the first clip skipped; first clip L none, R none after T1 |
| T8 | REJECT[0] since connect | 0 | 0 | 0 | exact | ok | 566 reads |
| T8 | envelope correlation (10 ms RMS) | 1 | 0.999923 | 7.707e-05 | ≥ 0.995 | ok |  |
| T8 | envelope correlation, right (10 ms RMS) | 1 | 0.999906 | 9.414e-05 | ≥ 0.995 | ok |  |
| T8 | stereo: E1, replay samples with L != R before step 5 | 0 | 0 | 0 | exact | ok | 29.30 s from step 1; the first 0.25 s of step 4 bit for bit; step 4 at 82.006 s, step 5 at 89.308 s after T1, OMD2 +9 LSB |
| T8 | stereo: largest |rho_rec - rho_replay| | 0 | 0.00047266 | 0.0004727 | ±0.015 | ok | at step 5 +14.60 s; mean 0.0001; 272 windows of 0.2 s, 0 below -50 dBFS skipped; 20 comb lines notched; right +0.000 dB, +0.000 samples (T1) taken out |
| T8 | stereo: E3, largest |rho| in 2 s windows, recording | 0 | 0.0329796 | 0.03298 | ≤ 0.1 | ok | 33 windows, from 2 s after step 5 |
| T8 | stereo: E3, largest |rho| in 2 s windows, replay | 0 | 0.0329673 | 0.03297 | ≤ 0.1 | ok | 33 windows, from 2 s after step 5 |
| T8 | stereo: left envelope from step 5 | 1 | 0.999999 | 1.106e-06 | ≥ 0.97 | ok | 20.0 s, 10 ms RMS |
| T8 | stereo: right envelope from step 5 | 1 | 0.999989 | 1.085e-05 | ≥ 0.97 | ok | 20.0 s, 10 ms RMS |

T0 lines (recorder): 4000.00 Hz -57.0 dBFS, 1250.00 Hz -57.0 dBFS, 1750.00 Hz -57.0 dBFS, 2250.00 Hz -57.0 dBFS, 4500.00 Hz -57.0 dBFS, 750.00 Hz -57.0 dBFS, 500.00 Hz -57.0 dBFS, 3000.00 Hz -57.0 dBFS, 250.00 Hz -57.0 dBFS, 2000.00 Hz -57.0 dBFS, 2500.00 Hz -57.0 dBFS, 4750.00 Hz -57.0 dBFS

---

## Self-test: option B, T1 and T8 only, a chain like the board session's (no comb, -0.7 dB above 3 kHz, nothing above 22 kHz, floor -77.6 dBFS, right -0.046 dB and +0.3 samples)

Option B. Verdict: **PASS**

Alignment: T1 onset at recorder sample 1034126.71; clock +20.001 ppm; gain -4.02 dB; polarity +; 23 anchors, residual 0.002 samples.

| Take | Feature | Expected | Measured | Error | Tolerance | Verdict | Note |
|---|---|---|---|---|---|---|---|
| T0 | floor RMS (recorder dBFS) | — | -77.6253 | — | recorded | — | quietest 5.0 s before T1; 0 lines |
| T1 | carrier (Hz, board time) | 997.969 | 997.969 | 2.593e-06 | ±0.02 | ok | recorder time 997.94951 Hz -> clock +20.00 ppm (session fit +20.00 ppm); T1's own delay -0.072 samples against the session's line, taken out (RH004) |
| T1 | envelope null spacing (ms, board time) | 253.624 | 253.623 | 0.000371 | ±0.5 | ok | 0 chain line(s) near the band taken out; 39 nulls in the first 10 s against the replay's; drift -0.37 +- 0.61 us per null; offset +2 us |
| T1 | main lobe period (s) | 255.653 | — | — | recorded | — | shown, not measured in 60 s |
| T1 | right / left gain (dB) | — | -0.0485298 | — | recorded | — | each against the replay over T1's 0.5 ... 10 s; session gains L -4.02, R -4.37 dB |
| T1 | right - left delay (samples) | — | 0.299342 | — | recorded | — | +6.24 us; correlation 0.9973, polarity + |
| T7 | every CLIP read = the replay's sticky clip | 0 | 0 | 0 | exact | ok | 566 reads, 0 within the host-time error of the first clip skipped; first clip L none, R none after T1 |
| T8 | REJECT[0] since connect | 0 | 0 | 0 | exact | ok | 566 reads |
| T8 | envelope correlation (10 ms RMS) | 1 | 0.997822 | 0.002178 | ≥ 0.95 | ok |  |
| T8 | envelope correlation, right (10 ms RMS) | 1 | 0.997052 | 0.002948 | ≥ 0.95 | ok |  |
| T8 | stereo: E1, replay samples with L != R before step 5 | 0 | 0 | 0 | exact | ok | 29.30 s from step 1; the first 0.25 s of step 4 bit for bit; step 4 at 82.006 s, step 5 at 89.308 s after T1, OMD2 +9 LSB |
| T8 | stereo: largest |rho_rec - rho_replay| | 0 | 0.0900248 | 0.09002 | ±0.15 | ok | at step 5 +4.10 s; mean 0.0120; 272 windows of 0.2 s, 0 below -50 dBFS skipped; 0 comb lines notched; right -0.049 dB, +0.299 samples (T1) taken out |
| T8 | stereo: E3, largest |rho| in 2 s windows, recording | 0 | 0.0467982 | 0.0468 | ≤ 0.1 | ok | 33 windows, from 2 s after step 5 |
| T8 | stereo: E3, largest |rho| in 2 s windows, replay | 0 | 0.0329698 | 0.03297 | ≤ 0.1 | ok | 33 windows, from 2 s after step 5 |
| T8 | stereo: left envelope from step 5 | 1 | 0.998918 | 0.001082 | ≥ 0.7 | ok | 20.0 s, 10 ms RMS |
| T8 | stereo: right envelope from step 5 | 1 | 0.964164 | 0.03584 | ≥ 0.7 | ok | 20.0 s, 10 ms RMS |

---

## Self-test: mutant: right chirp +18 LSB instead of +9

Option B. Verdict: **FAIL**

Alignment: T1 onset at recorder sample 1034126.71; clock +20.004 ppm; gain -3.21 dB; polarity +; 23 anchors, residual 0.003 samples.

| Take | Feature | Expected | Measured | Error | Tolerance | Verdict | Note |
|---|---|---|---|---|---|---|---|
| T0 | floor RMS (recorder dBFS) | — | -46.999 | — | recorded | — | quietest 5.0 s before T1; 20 lines |
| T1 | carrier (Hz, board time) | 997.969 | 997.969 | 2.242e-05 | ±0.02 | ok | recorder time 997.94948 Hz -> clock +20.03 ppm (session fit +20.00 ppm); T1's own delay -0.067 samples against the session's line, taken out (RH004) |
| T1 | envelope null spacing (ms, board time) | 253.624 | 253.624 | 0.0001407 | ±0.5 | ok | 1 chain line(s) near the band taken out; 39 nulls in the first 10 s against the replay's; drift +0.14 +- 0.42 us per null; offset -3 us |
| T1 | main lobe period (s) | 255.653 | — | — | recorded | — | shown, not measured in 60 s |
| T1 | right / left gain (dB) | — | 0.00122914 | — | recorded | — | each against the replay over T1's 0.5 ... 10 s; session gains L -3.21, R -7.46 dB |
| T1 | right - left delay (samples) | — | -2.80764e-05 | — | recorded | — | -0.00 us; correlation 0.9997, polarity + |
| T7 | every CLIP read = the replay's sticky clip | 0 | 0 | 0 | exact | ok | 566 reads, 0 within the host-time error of the first clip skipped; first clip L none, R none after T1 |
| T8 | REJECT[0] since connect | 0 | 0 | 0 | exact | ok | 566 reads |
| T8 | envelope correlation (10 ms RMS) | 1 | 0.999828 | 0.0001716 | ≥ 0.95 | ok |  |
| T8 | envelope correlation, right (10 ms RMS) | 1 | 0.982912 | 0.01709 | ≥ 0.95 | ok |  |
| T8 | stereo: E1, replay samples with L != R before step 5 | 0 | 0 | 0 | exact | ok | 29.30 s from step 1; the first 0.25 s of step 4 bit for bit; step 4 at 82.006 s, step 5 at 89.308 s after T1, OMD2 +9 LSB |
| T8 | stereo: largest |rho_rec - rho_replay| | 0 | 0.46792 | 0.4679 | ±0.15 | **FAIL** | at step 5 +0.10 s; mean 0.0367; 272 windows of 0.2 s, 0 below -50 dBFS skipped; 20 comb lines notched; right +0.001 dB, -0.000 samples (T1) taken out |
| T8 | stereo: E3, largest |rho| in 2 s windows, recording | 0 | 0.0305318 | 0.03053 | ≤ 0.1 | ok | 33 windows, from 2 s after step 5 |
| T8 | stereo: E3, largest |rho| in 2 s windows, replay | 0 | 0.0329673 | 0.03297 | ≤ 0.1 | ok | 33 windows, from 2 s after step 5 |
| T8 | stereo: left envelope from step 5 | 1 | 0.999999 | 1.134e-06 | ≥ 0.7 | ok | 20.0 s, 10 ms RMS |
| T8 | stereo: right envelope from step 5 | 1 | 0.428143 | 0.5719 | ≥ 0.7 | **FAIL** | 20.0 s, 10 ms RMS |

T0 lines (recorder): 1250.00 Hz -57.0 dBFS, 250.00 Hz -57.0 dBFS, 2250.00 Hz -57.0 dBFS, 4750.00 Hz -57.0 dBFS, 3750.00 Hz -57.0 dBFS, 4000.00 Hz -57.0 dBFS, 1000.00 Hz -57.0 dBFS, 500.00 Hz -57.0 dBFS, 4500.00 Hz -57.0 dBFS, 1750.00 Hz -57.0 dBFS, 2500.00 Hz -57.0 dBFS, 3250.00 Hz -57.0 dBFS

---

## Self-test: mutant: right channel 400 samples late from step 4

Option B. Verdict: **FAIL**

Alignment: T1 onset at recorder sample 1034126.71; clock +20.004 ppm; gain -3.21 dB; polarity +; 23 anchors, residual 0.003 samples.

| Take | Feature | Expected | Measured | Error | Tolerance | Verdict | Note |
|---|---|---|---|---|---|---|---|
| T0 | floor RMS (recorder dBFS) | — | -46.9987 | — | recorded | — | quietest 5.0 s before T1; 20 lines |
| T1 | carrier (Hz, board time) | 997.969 | 997.969 | 7.894e-07 | ±0.02 | ok | recorder time 997.94950 Hz -> clock +20.01 ppm (session fit +20.00 ppm); T1's own delay -0.067 samples against the session's line, taken out (RH004) |
| T1 | envelope null spacing (ms, board time) | 253.624 | 253.623 | 0.0005771 | ±0.5 | ok | 1 chain line(s) near the band taken out; 39 nulls in the first 10 s against the replay's; drift -0.58 +- 0.44 us per null; offset -2 us |
| T1 | main lobe period (s) | 255.653 | — | — | recorded | — | shown, not measured in 60 s |
| T1 | right / left gain (dB) | — | -0.00109941 | — | recorded | — | each against the replay over T1's 0.5 ... 10 s; session gains L -3.21, R -9.32 dB |
| T1 | right - left delay (samples) | — | 4.35115e-05 | — | recorded | — | +0.00 us; correlation 0.9996, polarity + |
| T7 | every CLIP read = the replay's sticky clip | 0 | 0 | 0 | exact | ok | 566 reads, 0 within the host-time error of the first clip skipped; first clip L none, R none after T1 |
| T8 | REJECT[0] since connect | 0 | 0 | 0 | exact | ok | 566 reads |
| T8 | envelope correlation (10 ms RMS) | 1 | 0.999642 | 0.000358 | ≥ 0.95 | ok |  |
| T8 | envelope correlation, right (10 ms RMS) | 1 | 0.951852 | 0.04815 | ≥ 0.95 | ok |  |
| T8 | stereo: E1, replay samples with L != R before step 5 | 0 | 0 | 0 | exact | ok | 29.30 s from step 1; the first 0.25 s of step 4 bit for bit; step 4 at 82.006 s, step 5 at 89.308 s after T1, OMD2 +9 LSB |
| T8 | stereo: largest |rho_rec - rho_replay| | 0 | 1.1712 | 1.171 | ±0.15 | **FAIL** | at step 5 -4.00 s; mean 0.3092; 272 windows of 0.2 s, 0 below -50 dBFS skipped; 20 comb lines notched; right -0.001 dB, +0.000 samples (T1) taken out |
| T8 | stereo: E3, largest |rho| in 2 s windows, recording | 0 | 0.036152 | 0.03615 | ≤ 0.1 | ok | 33 windows, from 2 s after step 5 |
| T8 | stereo: E3, largest |rho| in 2 s windows, replay | 0 | 0.0329673 | 0.03297 | ≤ 0.1 | ok | 33 windows, from 2 s after step 5 |
| T8 | stereo: left envelope from step 5 | 1 | 0.999999 | 1.091e-06 | ≥ 0.7 | ok | 20.0 s, 10 ms RMS |
| T8 | stereo: right envelope from step 5 | 1 | 0.845109 | 0.1549 | ≥ 0.7 | ok | 20.0 s, 10 ms RMS |

T0 lines (recorder): 2250.00 Hz -57.0 dBFS, 4500.00 Hz -57.0 dBFS, 4250.00 Hz -57.0 dBFS, 1750.00 Hz -57.0 dBFS, 250.00 Hz -57.0 dBFS, 2750.00 Hz -57.0 dBFS, 5000.00 Hz -57.0 dBFS, 4000.00 Hz -57.0 dBFS, 3750.00 Hz -57.0 dBFS, 750.00 Hz -57.0 dBFS, 1500.00 Hz -57.0 dBFS, 1000.00 Hz -57.0 dBFS

---

## Self-test: mutant: mono recording (right = left)

Option B. Verdict: **FAIL**

Alignment: T1 onset at recorder sample 1034126.71; clock +20.004 ppm; gain -3.18 dB; polarity +; 23 anchors, residual 0.003 samples.

| Take | Feature | Expected | Measured | Error | Tolerance | Verdict | Note |
|---|---|---|---|---|---|---|---|
| T0 | floor RMS (recorder dBFS) | — | -47.0155 | — | recorded | — | quietest 5.0 s before T1; 21 lines |
| T1 | carrier (Hz, board time) | 997.969 | 997.969 | 1.483e-05 | ±0.02 | ok | recorder time 997.94951 Hz -> clock +19.99 ppm (session fit +20.00 ppm); T1's own delay -0.066 samples against the session's line, taken out (RH004) |
| T1 | envelope null spacing (ms, board time) | 253.624 | 253.623 | 0.0009056 | ±0.5 | ok | 1 chain line(s) near the band taken out; 39 nulls in the first 10 s against the replay's; drift -0.91 +- 0.35 us per null; offset +3 us |
| T1 | main lobe period (s) | 255.653 | — | — | recorded | — | shown, not measured in 60 s |
| T1 | right / left gain (dB) | — | 0 | — | recorded | — | each against the replay over T1's 0.5 ... 10 s; session gains L -3.18, R -7.47 dB |
| T1 | right - left delay (samples) | — | 6.62318e-07 | — | recorded | — | +0.00 us; correlation 1.0000, polarity + |
| T7 | every CLIP read = the replay's sticky clip | 0 | 0 | 0 | exact | ok | 566 reads, 0 within the host-time error of the first clip skipped; first clip L none, R none after T1 |
| T8 | REJECT[0] since connect | 0 | 0 | 0 | exact | ok | 566 reads |
| T8 | envelope correlation (10 ms RMS) | 1 | 0.999888 | 0.0001115 | ≥ 0.95 | ok |  |
| T8 | envelope correlation, right (10 ms RMS) | 1 | 0.862739 | 0.1373 | ≥ 0.95 | **FAIL** |  |
| T8 | stereo: E1, replay samples with L != R before step 5 | 0 | 0 | 0 | exact | ok | 29.30 s from step 1; the first 0.25 s of step 4 bit for bit; step 4 at 82.006 s, step 5 at 89.308 s after T1, OMD2 +9 LSB |
| T8 | stereo: largest |rho_rec - rho_replay| | 0 | 1.12629 | 1.126 | ±0.15 | **FAIL** | at step 5 +18.10 s; mean 0.7253; 272 windows of 0.2 s, 0 below -50 dBFS skipped; 20 comb lines notched; right +0.000 dB, +0.000 samples (T1) taken out |
| T8 | stereo: E3, largest |rho| in 2 s windows, recording | 0 | 1 | 1 | ≤ 0.1 | **FAIL** | 33 windows, from 2 s after step 5 |
| T8 | stereo: E3, largest |rho| in 2 s windows, replay | 0 | 0.0329673 | 0.03297 | ≤ 0.1 | ok | 33 windows, from 2 s after step 5 |
| T8 | stereo: left envelope from step 5 | 1 | 0.999999 | 1.157e-06 | ≥ 0.7 | ok | 20.0 s, 10 ms RMS |
| T8 | stereo: right envelope from step 5 | 1 | 0.0288624 | 0.9711 | ≥ 0.7 | **FAIL** | 20.0 s, 10 ms RMS |

T0 lines (recorder): 3250.00 Hz -57.0 dBFS, 4250.00 Hz -57.0 dBFS, 2750.00 Hz -57.0 dBFS, 2500.00 Hz -57.0 dBFS, 3500.00 Hz -57.0 dBFS, 5000.00 Hz -57.0 dBFS, 500.00 Hz -57.0 dBFS, 2000.00 Hz -57.0 dBFS, 2250.00 Hz -57.0 dBFS, 250.00 Hz -57.0 dBFS, 3750.00 Hz -57.0 dBFS, 750.00 Hz -57.0 dBFS

---

## Self-test: mutant: L and R exchanged from step 5

Option B. Verdict: **FAIL**

Alignment: T1 onset at recorder sample 1034126.67; clock +20.006 ppm; gain -6.99 dB; polarity +; 8 anchors, residual 0.001 samples.

| Take | Feature | Expected | Measured | Error | Tolerance | Verdict | Note |
|---|---|---|---|---|---|---|---|
| T0 | floor RMS (recorder dBFS) | — | -47.036 | — | recorded | — | quietest 5.0 s before T1; 21 lines |
| T1 | carrier (Hz, board time) | 997.969 | 997.969 | 1.505e-05 | ±0.02 | ok | recorder time 997.94951 Hz -> clock +19.99 ppm (session fit +20.01 ppm); T1's own delay +0.022 samples against the session's line, taken out (RH004) |
| T1 | envelope null spacing (ms, board time) | 253.624 | 253.624 | 0.0001757 | ±0.5 | ok | 1 chain line(s) near the band taken out; 39 nulls in the first 10 s against the replay's; drift +0.18 +- 0.43 us per null; offset -3 us |
| T1 | main lobe period (s) | 255.653 | — | — | recorded | — | shown, not measured in 60 s |
| T1 | right / left gain (dB) | — | -4.34791e-05 | — | recorded | — | each against the replay over T1's 0.5 ... 10 s; session gains L -6.99, R -7.41 dB |
| T1 | right - left delay (samples) | — | 5.21734e-05 | — | recorded | — | +0.00 us; correlation 0.9997, polarity + |
| T7 | every CLIP read = the replay's sticky clip | 0 | 0 | 0 | exact | ok | 566 reads, 0 within the host-time error of the first clip skipped; first clip L none, R none after T1 |
| T8 | REJECT[0] since connect | 0 | 0 | 0 | exact | ok | 566 reads |
| T8 | envelope correlation (10 ms RMS) | 1 | 0.86225 | 0.1377 | ≥ 0.95 | **FAIL** |  |
| T8 | envelope correlation, right (10 ms RMS) | 1 | 0.862706 | 0.1373 | ≥ 0.95 | **FAIL** |  |
| T8 | stereo: E1, replay samples with L != R before step 5 | 0 | 0 | 0 | exact | ok | 29.30 s from step 1; the first 0.25 s of step 4 bit for bit; step 4 at 82.006 s, step 5 at 89.308 s after T1, OMD2 +9 LSB |
| T8 | stereo: largest |rho_rec - rho_replay| | 0 | 0.000458446 | 0.0004584 | ±0.15 | ok | at step 5 +13.90 s; mean 0.0001; 272 windows of 0.2 s, 0 below -50 dBFS skipped; 20 comb lines notched; right -0.000 dB, +0.000 samples (T1) taken out |
| T8 | stereo: E3, largest |rho| in 2 s windows, recording | 0 | 0.0330026 | 0.033 | ≤ 0.1 | ok | 33 windows, from 2 s after step 5 |
| T8 | stereo: E3, largest |rho| in 2 s windows, replay | 0 | 0.0329756 | 0.03298 | ≤ 0.1 | ok | 33 windows, from 2 s after step 5 |
| T8 | stereo: left envelope from step 5 | 1 | 0.0288713 | 0.9711 | ≥ 0.7 | **FAIL** | 20.0 s, 10 ms RMS |
| T8 | stereo: right envelope from step 5 | 1 | 0.0288527 | 0.9711 | ≥ 0.7 | **FAIL** | 20.0 s, 10 ms RMS |

T0 lines (recorder): 4250.00 Hz -57.0 dBFS, 750.00 Hz -57.0 dBFS, 3250.00 Hz -57.0 dBFS, 1500.00 Hz -57.0 dBFS, 1250.00 Hz -57.0 dBFS, 3500.00 Hz -57.0 dBFS, 4500.00 Hz -57.0 dBFS, 500.00 Hz -57.0 dBFS, 5000.00 Hz -57.0 dBFS, 4000.00 Hz -57.0 dBFS, 2500.00 Hz -57.0 dBFS, 3000.00 Hz -57.0 dBFS
