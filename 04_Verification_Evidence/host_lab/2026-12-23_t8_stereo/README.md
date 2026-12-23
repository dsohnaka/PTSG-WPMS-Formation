# T8's stereo part: the analysis, ready before the recording / T8 の左右の広がり：収録前の準備

*CC0 · 2026-12-23 · Claude Code for the architect, per `LAB_B2_ADDENDUM_T8_STEREO_2026-12-22.md`. **OUTSIDE WPMS.** Nothing here is SILICON: host renders and RTL-SIM of a synthetic session. The recording has not been made (`reports/lab_board.md` D9: a separate take).*

**JA.** 追加依頼 §3・§4 を実装し、合成収録で自己検証した。収録はまだ行われていない。依頼書の許容差（B 0.15、A 0.02、E3 0.1）は変えていない。12 月 22 日の本編にはこの演奏がないので、T1 と T8 だけの短い収録を `--takes T1,T8` で解析できるようにした。

## 1. The take / 収録の手順

Close the GUI; press **Test origin in the Lab**, not KEY[1] (on 2026-12-22 the key was not in the log: D1). Same recorder settings as on 2026-12-22 (48 kHz, 24 bit, stereo, no processing).

| # | Do | Hold |
|---|---|---|
| 0 | Start the recorder. SW[3] = 1 (mute) for 10 s, then SW[3] = 0 | 6 s |
| 1 | **T1**: Test origin | 60 s |
| 2 | Load `lab_t8_1_center.json` | about 9 s |
| 3 | Block 2: Chirp `2000`, Enter | about 9 s |
| 4 | Load `lab_t8_2_ready.json` (the sound must not change) | at least 3 s |
| 5 | Load `lab_t8_3_start.json` | about 7 s |
| 6 | Block 1: Chirp `2000.0001`, Enter **once**: the image opens | **at least 22 s, touch nothing** |
| 7 | Free, or repeat 2 to 6 | — |
| 8 | Save the log, then stop the recorder | — |

Then:

```
python analyze_lab_recording.py LOG.json REC.wav --takes T1,T8 --out DIR
python lab_board_media.py --stereo-only DIR/analysis.json --out DIR
python ../gui/cosim_gui_replay.py LOG.json
```

Every pass of steps 2 to 6 gets its own rows and its own figure. In a whole session T0 to T8, leave `--takes` out.

## 2. What the analysis judges / 判定する項目

| Row | Expected | Tolerance |
|---|---|---|
| E1: samples with L ≠ R in the replay, from step 1 to step 5 of the addendum | 0 | exact |
| largest \|ρ_rec − ρ_replay\|, 0.2 s windows, to 20 s after step 5 | 0 | 0.15 (B), 0.02 (A) |
| E3: largest \|ρ\| in 2 s windows, from 2 s after step 5, recording and replay | — | ≤ 0.1 |
| left and right envelope, each against its own replay, from step 5 | 1 | ≥ 0.7 (B), ≥ 0.99 (A): §5 no. 6 |

Not played → "not played", no verdict. The next move on blocks 0, 1 or the sweep ends E3's windows.

## 3. Results / 結果

**Self-test: PASS**, 17 cases, in three parts.

| Case | Verdict | Largest \|Δρ\| |
|---|---|---|
| whole session T0 to T8 with the stereo part, option B | every feature within a tenth of its tolerance | 0.0004 |
| the same, option A (E-BIT) | the same | 0.000005 |
| T1 and T8 only (`--takes T1,T8`), option B | the same | 0.0005 |
| the same, through a chain like the board session's (no comb, −0.7 dB from 3 kHz, cut at 22 kHz, −77.6 dBFS noise, right −0.046 dB and +0.3 samples) | within tolerance | 0.090 |
| mutant: right chirp +18 LSB | caught by ρ(t) | 0.468 |
| mutant: right channel 400 samples late from step 4 | caught by ρ(t) | 1.171 |
| mutant: mono recording | caught by ρ(t) | 1.126 |
| mutant: L and R exchanged from step 5 | caught by both envelopes (ρ does not see it) | 0.0005 |
| the nine older cases (`base`) | as before: 4 nominal, 5 mutants | — |

`base` ran on the analysis before the last edit, which sets only `ST_ENV` (§5 no. 6) and is reached only when the stereo part is played; `base` does not play it.

**RTL-SIM.** The synthetic session's log (`synthetic_t1_t8.json`: T1, then the addendum's steps) through the switch RTL, `rtl_replay_synthetic.log`: **PASS**, 9 GOs, 0 refused, 1,176 of 1,176 output samples equal to the oracle's model. The seeding of unlisted blocks (PR-4) and the start of both by one GO are in it. The pauses are shortened there, so this is not a test of E1 over seconds; E1 is judged on the host renders, whose first 0.25 s after step 4 are bit for bit (`render_exact`).

## 4. Does the chain support 0.15? / 許容差 0.15 は妥当か

`tolerance_study.py`, 32 random moments of step 5 (`tolerance_study.log`). Largest \|ρ difference\| made by the chain's bandwidth alone:

| Chain | median | worst |
|---|---|---|
| passes to 22 kHz, −0.7 dB from 3 kHz (**as measured on 2026-12-22**: flat to 22 kHz) | 0.081 | 0.113 |
| cut at 20 kHz | 0.106 | 0.142 |
| cut at 16 kHz | 0.149 | 0.204 |

**0.15 stands for the chain of 2026-12-22.** It would not for one that stops at 16 kHz (an MP3 or Bluetooth path). A right chirp of +18 LSB instead of +9 differs by at least 0.307. E3's bound: largest 0.042.

## 5. Choices and differences from the addendum / 依頼書との違い

1. **No 250 Hz comb in the chain of 2026-12-22** (T0: multiples of 48.97 Hz, −77.6 dBFS in all). The comb is notched only where T0 shows its lines, from the replay as well. The mains lines stay: about 29 dB below the glass (−77.6 against about −49 dBFS in the recorder), they move ρ by a few 10⁻³ at most.
2. **ρ cannot see L and R exchanged** (it is symmetric). The envelope rows from step 5 catch that mutant; the two envelopes are uncorrelated there (≤ 0.08).
3. **Right-left delay on T1**: T1 is a tone near 998 Hz, so its correlation repeats every 48 samples. The peak nearest zero is taken (was: the largest within ±96).
4. **`--takes`** is new. With few anchors, T1's (a tone, pulled up to 2 samples by a comb line at 1000 Hz) would tilt the clock line, so with `--takes` the anchors are weighted by the sharpness of their lag and the fit starts from those that agree on a line. A whole session keeps the old fit, except that it may take more than two passes; every session so far converged within two.
5. Not touched: O1 and O2 of `reports/lab_board.md` (clock drift in a long session; `render_float` at MG mute). Do not use PANIC in this take: a landing in the mute would meet O2.
6. **The envelope rows from step 5 are added here, with their own tolerance**, filed before the recording: ≥ 0.7 in option B. T8's 0.95 would not be right for them: a good chain cut at 20 kHz gives as little as 0.930 on the right channel over these 20 s, exchanged channels at most 0.08, a +18 LSB chirp at most 0.49 (`tolerance_study.log`). The addendum's own T8 envelope rows (§3.1) were already in RH002 and keep ≥ 0.95; through the chain above they read 0.998 and 0.997.

## 6. Files / ファイル

`selftest_*/` the three parts of the self-test (`--cases base | stereo-full | stereo-short`, run side by side); `stereo_rho_synthetic.png` the figure on a synthetic recording through a chain like the board session's; the rest as named above.
