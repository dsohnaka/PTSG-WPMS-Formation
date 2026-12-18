# B0 of the Lab board session: expected values, presets, analysis, written before the take
# Lab 実機収録の B0：期待値・プリセット・解析を収録前に

*2026-12-18 · Claude Code · CC0. Executes `04_Verification_Evidence/LAB_BOARD_PLAN_2026-12-16.md` §5 B0. Evidence class: host computation (ORACLE-derived values, a self-tested analysis); nothing here is SILICON yet.*
*OUTSIDE WPMS: WPMS Lab is an L4 tool.*

**S0: the hash to write down is the hash of the commit that adds this folder** (the same commit adds `../expected_2026-12-18.md`).

**S0 で書き留めるハッシュは、このフォルダを追加したコミットのハッシュです**（同じコミットに `../expected_2026-12-18.md` も含まれます）。

---

## 1. What B0 delivers / 成果物

| Item (plan §5 B0) | Where | |
|---|---|---|
| 1. Expected values | `../expected_2026-12-18.md` / `.json`, written by `hw/tools/host/lab/lab_expected.py` | T1's 997.9695 Hz and 253.6238 ms, T2's 16.00116 s re-derived from the integers; every "B0" value of plan §3 |
| 2. Presets | `hw/tools/host/lab/presets/lab_t3_single.json`, `lab_t4_pair.json`, and `lab_t2_scale_g9.json` (D1) | starters' format; T4's blocks two octaves apart (220 Hz, 880 Hz) |
| 3. Analysis | `hw/tools/host/lab/analyze_lab_recording.py` | alignment on T1's onset with the clock offset, takes from the log, every feature of §3, envelopes (10 ms RMS, normalized correlation), E-BIT for option A |
| 4. Self-test | `selftest.md` / `.json` here (`selftest_run.log`: its console) | synthetic recordings, five mutants |
| Under it | `hw/tools/host/lab/lab_render.py` | the board's sound from the log at its real time: exact (bit for bit) and float (any clock) |
| | `hw/tools/host/lab/lab_session_sim.py` | the scripted session T0 … T8 of the Lab's own controller on a virtual board, and the synthetic recording |
| | `hw/tools/host/lab/wpms_lab_ctl.py` RH002 | the Lab reads APPLIED_SAMPLE after each of its GOs is applied, so that the log names the sweep each GO landed on |

## 2. Checks / 検証

| Check | Result | Log |
|---|---|---|
| `lab_render.py --selftest`: render_exact against sweep_sim.Reference → l1_model on 40 random timelines and the four presets; render_float against render_exact | **PASS**: every sample equal; float within 1.43 LSB of 24 bits | `lab_render_selftest.log` |
| `test_lab.py --v2` (V-L1, V-L2) with Lab RH002 | **PASS** (2,615 steps, 175 GOs, REJECT0 0) | `v_l2.log` |
| V-L3: `cosim_gui_replay.py` on that log (switch RTL, RH004) | **PASS**: 4,526/4,526 transactions, 175/175 GOs accepted, 533/533 samples equal to the oracle chain | `v_l3_replay.log` |
| `analyze_lab_recording.py --selftest` | see `selftest.md` (summary in §2.1) | `selftest_run.log` |

### 2.1 The self-test / 自己検証

**PASS** (432 s; `selftest.md` has every case's full table). The scripted session: 11,863 steps, 447 s, every GO landing exact (RH002).

| Case | Result |
|---|---|
| Nominal, option B: +20 ppm, random offset, the 250 Hz comb (20 lines at −57 dBFS), white noise −80 dBFS, gain −3.1 dB | every feature within **one tenth** of its tolerance. The largest share of that tenth: T3 zero-phase crest 0.010 dB of 0.1 dB (10 %); T2 periods ≤ 0.017 ms of 0.5 ms; T1 null spacing 0.00003 ms of 0.05 ms; T4 0.0001 ms of 1 ms; T6 ≤ 0.00015 % of 0.2 %; envelopes 0.99994 (T2), 0.99875 (T5), 0.99997 (T8). Clock recovered to 0.0004 ppm, T1's onset to 0.001 sample |
| Nominal, option A: the board's PCM | every feature within one tenth of the A tolerances (largest: T3 zero-phase crest 0.009 dB of 0.02 dB); T0 exactly zero; **E-BIT: 8 windows, 192,000 samples, 0 different** |
| Mutant τ_B + 50 ms (T4's block B, PHD1) | caught by T4 alone (50 ms against ±10 ms) |
| Mutant crest + 2 dB (Schroeder words × 0.62: crest 8.00 dB) | caught by T3's Schroeder crest alone |
| Mutant centroid + 5 % (T6: OM0, OMD1 × 1.05) | caught by the four T6 centroids alone |
| Mutant period + 11.45 ms (T2: OMD1 5592 → 5588, the nearest integer step at or above 10 ms; 5589 would be +8.6 ms) | caught by the eight T2 periods alone |
| Mutant a missing take (the session played without T4) | caught: "T4 not found in the log"; nothing else fails |

"Caught alone" is part of the criterion: a mutant that also failed an unrelated feature would not count.

## 3. Deviations from the plan, filed / 計画からの逸脱（記録のみ、調整なし）

- **D1. T2 and T7 use `lab_t2_scale_g9`, not *Dirichlet scale* at its own G = 8.** At G = 8 the eight blocks' lobes, which start within milliseconds of each other, reach 0 dBFS (the indicator says +2.96 dBFS). CLIP is sticky and the Lab has no clear, so T2 would set it before T7. The G9 preset is the same eight blocks, bit for bit, at G override 9 (indicator −3.06 dBFS).
- **D2. T3, T4 and T6 run at G = 9 with the level at 0 dB** (not G = 7 at −6 dB). The Lab writes the master knobs before the blocks' GOs (`wpms_ctl.step`, step 1). Loading a preset with a lower G would therefore first play the blocks still sounding louder; in the scripted session T2's blocks at G = 7 clipped at T3's load. With every session preset at G = 9, CLIP first counts in T7. Peaks: T3 −10.0 dBFS with zero phases, Schroeder RMS −36.3 dBFS.
- **D3. T7 starts at G = 9** and steps G = 8, 7, 6, 8 s each (plan: "raise G by steps until red"). The check is now twofold: CLIP stays 0 while the indicator is below 0 dBFS, and every CLIP read of the log equals the replay's sticky clip (rendered bit for bit). The indicator is an upper bound, so where CLIP first counts is the replay's to say: in the synthetic session it first counts at G = 7, not at G = 8.
- **D4. T3's crest factors are those of its Gaussian window**: 26.25 → 6.00 dB, RMS change 0.000 dB. The plan quoted the flat window of V-L1 (26.81 → 5.60 dB). Both are measured over whole periods, after the 60 ms level glide.
- **D5. T3 period 4 s** (Δf = 1/4 Hz, N = 240, 370 … 430 Hz). The band is wide enough for T6's centroid holds to separate (380.0, 400.1, 420.1, 406.9 Hz), and each part of T3 holds several whole periods.
- **D6. Wait at least 5 s after SW[3] = 0 before Test origin.** The replay assumes MG at its target when the log starts (MG's recovery is not in the log).
- **D7. S0's image.** The plan says "the Phase 6 image (50 MHz)". Since then the board carries the Phase 7b image (switch RH004, `board/2026-12-18_phase7b_check`, 9/9). V-L3 replays the log against the current RTL (RH004). **Proposed: the RH004 image now on the board** (open point O1).
- **D8. The Lab must be the B0 commit's** (RH002). An older Lab's log replays too, but its landings are estimated from the host's time (a few sweeps rms), and T4's first played sweeps and E-BIT need them exact.
- **D9. The synthetic input is a scripted session, not the V-L2 log** (plan §5 B0 item 4). The V-L2 log has no test origin and no takes, and its stand-in timing lasts seconds. `lab_session_sim.py` drives the Lab's own controller, unchanged, through T0 … T8 on a virtual board whose clock runs 37 ppm from the host's; the log is a real Lab log.
- **D10. Takes are found from the state the log's GOs leave in the switch** (preset signatures; Schroeder seed; window holds; G writes), in the sheet's order. A take not found is a FAIL. T0 (SW[3]) is not in the log: it is the quietest 5 s before T1, recorded only.
- **D11. T1's null spacing is measured over the first 10 s, against the replay's nulls.** After 10 s the sidelobes fall below the chain's comb. Recording and replay pass through the same band, and the comb line at 1000 Hz (0.06 Hz above the top bin) is measured in the residual and taken out.
- **D12. E-BIT windows:** 0.25 s at each take's start + 2 s, eight windows, both channels.
- **D13. REJECT[0]** is the last read of the log minus the first (the Lab's "since connect").

## 4. Session sheet with the knob values / 収録シート（つまみの値）

Plan §4 unchanged except as marked (D1 … D7). Times are minimums; longer is fine.

| Step | Action |
|---|---|
| S0 | Write down this commit's hash. Image: RH004 (D7, O1). SW[1:0] = 11, SW[2] = 0, SW[3] = 0. GUI, ISSP editor, SignalTap closed. Start the Lab from this commit (D8). |
| S1–S2 | Recorder and OBS; `start_lab.bat`. |
| S3 **T0** | SW[3] = 1 for 10 s, SW[3] = 0, **then wait ≥ 5 s** (D6). |
| S4 **T1** | **Test origin**. 60 s. |
| S5 **T2** | Load preset… `lab_t2_scale_g9.json`. 40 s. |
| **T3** | Load preset… `lab_t3_single.json`. 30 s (zero phases, 4 s pulses). Then block 0's tab: Phases preset **Schroeder** → **Seed phases**. 30 s (a steady tone). |
| **T4** | Load preset… `lab_t4_pair.json`. 40 s (A at 220 Hz, B at 880 Hz 4 s later, every 16 s). |
| **T5** | Load preset… `chirp_bloom.json`. 40 s. |
| **T6** | Load preset… `lab_t3_single.json`. Block 0, window **Gaussian**: peak position **p = 0**, 20 s; **p = 0.5**, 20 s; **p = 1**, 20 s. Then window **Raw**: start **0 dB**, slope **−0.4 dB/bin**, curvature **+0.0035 dB/bin²**, 20 s. |
| **T7** | Load preset… `lab_t2_scale_g9.json` (G override 9), 8 s. Then G override **8**, 8 s; **7**, 8 s; **6**, 8 s. Read CLIP at each step (the step log reads it too). |
| S6 **T8** | Free performance, 2–3 min. |
| S7–S9 | As plan §4. |

## 5. Open points for the architect / アーキテクトへの確認事項

- **O1.** The image for the session: the RH004 image now on the board (proposed), or the Phase 6 image.
- **O2.** T7's steps: G = 9 → 8 → 7 → 6 as above, or stop at the first red indicator (G = 8). The analysis takes either.
- **O3.** The plan's own open points (§8: option A or B; T7 in or out; B-roll) stand.

---

**和文要約。** B0 として、期待値（`expected_2026-12-18`）、T3・T4 のプリセット、解析スクリプト、その自己検証を収録前にそろえました。

計画からの逸脱は七点あり、記録として残します（調整はしていません）。
- T2 と T7 は G = 9 版プリセットを使います。G = 8 ではローブが 0 dBFS に達し、粘着する CLIP が T7 の前に立ってしまうためです。
- T3・T4・T6 も G = 9（レベル 0 dB）にしました。Lab はマスターを先に書くので、G の低いプリセットを読むと、鳴っている音が一瞬大きくなりクリップするためです。
- T7 は G 9 から始めます。
- T3 の波高率はガウス窓の値（26.25 → 6.00 dB）です。
- ミュート解除から Test origin まで 5 秒以上待ちます。
- 収録には現在の RH004 イメージを提案します。
- Lab はこのコミット版（RH002）を使ってください。

自己検証の結果は §2.1 のとおりです。
