# B2 addendum: the stereo part of T8 / B2 追加依頼：T8 の左右の広がり

*PTSG-WPMS-Formation amanuensis → Claude Code · 2026-12-22 · CC0. OUTSIDE WPMS.*
*Adds to `LAB_BOARD_PLAN_2026-12-16.md` §5 B2 and `host_lab/2026-12-18_b0/README.md`. T1–T7 and their expected values are unchanged.*

## 0. In one page / 一枚で

**JA.** T8 の前半で、二つのブロックを左右に振り、右だけ Chirp を 9 LSB ずらして音場を開きます。現在の `analyze_lab_recording.py` は、包絡の照合に左チャンネルしか使っていません。B2 に、右チャンネルの照合と、左右の相関の時間変化の照合を加えてください。解析の追加と自己検証は、収録の前でも後でも構いません。結果に合わせて許容差を変えないでください。

**EN.** T8 opens with two blocks panned left and right; a 9 LSB chirp difference on the right then opens the image. Today `analyze_lab_recording.py` uses only the left channel for its envelopes. Please add the right channel, and the course of the left–right correlation over time. Do not adjust tolerances to the result.

## 1. What is played / 演奏の手順

| Step | Action | Sound | In the switch |
|---|---|---|---|
| 1 | Load `lab_t8_1_center.json` | pulses, centre | sweep [2]; block 2 to L+R; G back to 9 |
| 2 | Block 2: Chirp **2000** | glass, centre | OMD2 `0AAAAAAB` |
| 3 | Load `lab_t8_2_ready.json` | no change | blocks 0 (L) and 1 (R) seeded while unlisted: frozen (PR-4) |
| 4 | Load `lab_t8_3_start.json` | glass again from its seed, centre | sweep [0, 1] by one GO: both start in the same sample |
| 5 | Block 1: Chirp **2000.0001**, Enter once | the image opens | block 1 OMD2 `0AAAAAB4` (+9 LSB), phase-continuous |
| 6 | Free | — | — |

Repeat = steps 1 to 5 again. **Why three presets:** the controller seeds each block by its own GO. Loading both blocks while they are listed starts them 369 to 439 samples (8 to 9 ms) apart in the simulated session, and the two channels are then uncorrelated from the start.

## 2. Expected, written before the session / 期待値（収録前）

- **E1.** From the GO of step 4 to the GO of step 5, L and R of the replay are **identical, sample for sample**. The same holds in steps 1 to 3.
- **E2.** From step 5, bin k of the right channel runs k(k−1)/2 · 9 LSB faster: 0.72 Hz at k = 120, 2.86 Hz at k = 239 (1 LSB = Fs/2³²).
- **E3.** The zero-lag correlation ρ(t) of L and R leaves 1 at step 5. In 2 s windows starting 2 s or more after it, |ρ| ≤ 0.1.
- **E4.** The exact course of ρ(t) depends on when step 5 lands. It is therefore predicted from the log's replay (plan §1.2).
- **E5.** REJECT[0] + 0.

ρ = Σ L·R / √(Σ L² · Σ R²), over the window.

## 3. To add to `analyze_lab_recording.py`

1. **Right-channel envelopes** for T2, T5 and T8, with the tolerances of the left. T1 to T7 play to both channels, so the right must agree there too.
2. **Channel calibration on T1** (where L = R): gain ratio and inter-channel delay of the recording chain, reported and applied before item 3.
3. **ρ(t) for T8**, recording against replay: 0.2 s windows, 0.1 s hop, from step 4 to 20 s after step 5; both curves in one figure. Find steps 4 and 5 from the log (sweep word [0, 1]; then block 1's OMD2). If either is absent, report "not played", not FAIL.
4. **Remove the 250 Hz comb from both channels before item 3 (option B).** It is common to both, so it biases ρ toward 1. The glass partials (about 400 Hz ± multiples of 2 kHz) do not fall on its lines.
5. **Tolerances:** largest |ρ_rec − ρ_replay| ≤ 0.15 (B), ≤ 0.02 (A); and E3 on the recording. Skip windows whose replay level is below −50 dBFS RMS in either channel, and report how many. The B figure is an estimate: if the self-test shows that the chain cannot support it, file the figure it does support **before** analysing the recording.

## 4. Self-test

Use a synthetic session with the steps of §1 (`lab_session_sim.py`, new option), nominal in options A and B. Mutants, each caught by the new checks:
- right chirp +18 LSB instead of +9;
- right channel delayed by 400 samples from step 4;
- right channel replaced by the left (mono recording);
- L and R exchanged from step 5.

The existing self-test must still PASS.

## 5. Report

In `reports/lab_board.md`: the T8 rows, the ρ(t) figure, and `cosim_gui_replay.py` on the log (steps 3 and 4 exercise PR-4 and the simultaneous start in RTL). The figure is wanted for the video.

## 6. Already checked by the amanuensis / 起草側で確認済み

Host computation only, not RTL and not SILICON. The full session T0 to T8 with the steps of §1 was run on `lab_session_sim.py`'s virtual board (Lab controller unchanged, main `5e54c24`):
- presets loaded with no notes; 0 refused, 0 errors;
- E1: 0 differing samples in the 0.5 s after step 4 (`render_exact`), maximum difference 0 elsewhere (`render_float`);
- correlation 0.39 at 0.2 s after step 5, −0.03 at 0.5 s, 0.006 over 2 to 4 s;
- today's analysis, option B: PASS, including T8.
