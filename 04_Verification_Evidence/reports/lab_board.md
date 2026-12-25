# WPMS Lab — on the board / WPMS Lab——実機収録

*CC0 · prepared 2026-12-23 by Claude Code (O3 closed the same day with the architect's answers) for the architect, per `LAB_B2_BRIEF_2026-12-22` and `LAB_BOARD_PLAN_2026-12-16.md` §5 B2. **OUTSIDE WPMS** (Layer 3 tooling). Expected values: `host_lab/expected_2026-12-18.json`, committed in B0 (`efc3d2e`) before the session, unchanged. Folder of this session: `host_lab/2026-12-22_board/`.*

*State: **recorded on 2026-12-22, analysed on 2026-12-23.** The analysis was changed as asked, self-tested and committed before the WAV was read (`61c175e`). Both RTL replays pass. The committed analysis then gives **every row within tolerance except the two T1 rows.** T1 fails for a reason found in the recording chain's clock, not in the board (D6): with T1's own delay taken out, both T1 rows pass. A renderer bug was also found (D7). It lowers T8's envelope correlation to 0.9507 (tolerance ≥ 0.95); a patched copy gives 0.9985. Neither D6 nor D7 is fixed here: both are filed. Evidence class of the measured column: **SILICON** (option B: the analog chain), except the R rows (**RTL-SIM**) and the C row (host renders of the log).*

*状態：**2026-12-22 収録、2026-12-23 解析。** 依頼どおり解析スクリプトを直し、自己検証を通して、WAV を読む前にコミットした（`61c175e`）。RTL 再生は 2 本とも PASS。確定済みの解析では、**T1 の 2 行を除き全行が許容差内**。T1 の不合格の原因は収録系のクロックにあり、ボードではない（D6）。T1 自身の遅延を除くと T1 の 2 行も合格する。レンダラーの不具合も一つ見つかった（D7）。T8 の包絡相関はこのため 0.9507（許容 ≥ 0.95）に下がっていて、直した写しでは 0.9985。D6・D7 はどちらも直さず、逸脱として記録する。*

*Supplement of 2026-12-24 (§10): the WAV analysed here is a WaveLab render of the recording, not the recording itself (D10). The render only applied one gain of +0.001078 dB. The corrected analysis passes every row on both files, and **D6 and D7 are closed**. The verdicts and expected values of §3 stay as filed.*

*2026-12-24 の補足（§10）：ここで解析した WAV は録音そのものではなく、WaveLab でレンダリングしたファイルだった（D10）。レンダリングがしたことは +0.001078 dB の利得一つだけ。直した解析はどちらのファイルでも全行合格し、**D6・D7 を閉じた**。§3 の判定と期待値は変えていない。*

---

## 0. Order of work (brief §0) / 作業の順序

| Step | What | Commit / file |
|---|---|---|
| 1 | `analyze_lab_recording.py` RH002 (brief §3: T6 hold ends at the next GO on its block; T7 judged before the first predicted clip; T2/T5/T8 envelopes for the right channel, T1's R/L gain and delay). `lab_session_sim.py` RH002 (two session options, off by default). Self-test PASS, 9 cases. **Committed and pushed before the WAV was downloaded.** | `61c175e`; `selftest_rh002/` |
| 2 | RTL replays of the original log and of the reconstructed log | `replay_original.log`, `replay_with_origin.log` |
| 3 | The first CLIP in `render_float` and `render_exact` (brief §5) | `clip_prediction.log` |
| 4 | The WAV, analysed with `--option B` | `analysis/` |
| 5 | Diagnosis of T1 (D6) and of T8's margin (D7); media | `t1_local/`, `render_float_mute/`, `media/` |

Steps 4 and 5 came after the WAV was read. Nothing in step 5 changes a verdict of step 4: its numbers are marked **supplementary**.

## 1. Inputs / 入力

| Item | Value |
|---|---|
| Original step log (the evidence) | `wpms_gui_20261222_221042.json`: 40,040 steps; CONFIG `2003F081` (7b image RH004, 50 MHz, NMAX 1,008); 1,639 GOs by the host, 0 refused, 0 errors; 4,312 status reads |
| Reconstructed log (analysis only) | `wpms_gui_20261222_221042_with_origin.json`: two steps inserted at index 1202 for the second board press (GO_SEQ read 2, TEST_ORIGIN), as its `reconstructed` field says. T1's landing is exact: APPLIED_SAMPLE 3,313,365 |
| Transaction times | `wpms_times_20261222_221057.csv` |
| Recording | **`WPMS LAB 02.wav`**, 286,398,800 bytes, SHA-256 `e039420592c7c3df515e99bbfc9d21c0dd3da8933176f6889bd4a7e1956bd05e`. Header: PCM (format 1), **48,000 Hz, 24 bit, 2 channels**, 47,733,120 frames = **994.44 s**, as the size predicted. Read from the architect's copy on Google Drive (same size as the original in Dropbox). **Not in the repository** |
| Recording chain | **option B (analog), confirmed by the architect (2026-12-23):** the HDMI splitter's analog audio output (its analog audio is known to be modest) → the audio interface of a **Maschine MK3** (reasonable quality) |

T1's onset is at recorder sample 3,207,715.15 (66.83 s into the file). The earlier test origin sounds 19.64 s before it (`t1_local/t1_phase.log`, `media/spectrogram_T1.png`). **The alignment locked to the second press**, as the brief requires.

## 2. RTL replays (brief §4) / RTL 再生

| | Original log (evidence) | Reconstructed log |
|---|---|---|
| Verdict | **PASS** (949 s) | **PASS** (955 s) |
| Started at the test origin | yes (connect at the origin) | yes |
| Host writes refused by the RTL | **0** (0 expected) | 0 |
| Go-now GOs in the log / accepted by the RTL | **1,639 / 1,639** | 1,639 / 1,639 |
| Switch answers equal to `switch_model` | 49,353 / 49,353 | 49,377 / 49,377 |
| ROM plays (port 3) | 2 (reset 1, TEST_ORIGIN 1) | 3 (reset 1, TEST_ORIGIN 2) |
| Samples equal to `sweep_sim.Reference` → `l1_model` (customer's oracle) | 13,862 / 13,862 | 13,862 / 13,862 |
| GO → first sweep playing it | 1.456 … 1.942 periods (≤ 2, Ch.5 §5.4.3) | same |

The replays do not compare GO_SEQ with the board's reads. The two board presses explain why the board's GO_SEQ runs 2 above the original replay's (brief §4); this offset is not tested here.

## 3. Takes: expected, measured / テイク：期待値と実測

The plan's §3 table, in its order, with the Measured column. "Expected" is `expected_2026-12-18.json` as committed in B0, or the replay of the log where the plan says so. Tolerances are option B's. **Verdicts are those of the committed analysis** (`analysis/analysis.md`). Supplementary numbers are in *italics* with their source.

| Take | Feature | Expected | Measured | Error | Tolerance | Verdict |
|---|---|---|---|---|---|---|
| T0 | floor of the chain, quietest 5 s before T1 | recorded only | **−77.58 dBFS** RMS; lines at multiples of ≈ 48.97 Hz (strongest 48.97 Hz −80.9, 146.93 Hz −82.9, 97.95 Hz −84.0 dBFS); **no 250 Hz comb** | — | recorded | — |
| T1 | carrier (board time) | **997.9695 Hz** | 998.1386 Hz · *supplementary, T1's own delay taken out: 997.9627 Hz* | 0.169 Hz · *0.0068 Hz* | ±0.02 Hz | **FAIL** (D6) · *ok* |
| T1 | envelope null spacing | **253.6238 ms** | no usable null · *supplementary: 253.6242 ms (3 nulls, ± 0.13 ms)* | — · *0.0004 ms* | ±0.5 ms | **FAIL** (D6) · *ok, weak* |
| T1 | main-lobe period | 255.653 s | shown, not measured in 60 s | — | — | — |
| T1 | clock (recorder against board) | recorded, applied to T2–T8 | **−23.793 ppm** (199 / 208 anchors, residual 1.21 samples rms) | — | recorded | — |
| T1 | right / left (L = R here) | recorded (brief §3) | gain **−0.046 dB**; delay **+0.003 samples** (+0.07 µs); correlation 0.9997 | — | recorded | — |
| T2 | lobe period, each of 8 blocks | **16,001.160 ms** | 16,001.148 … 16,001.190 ms (4 lobes each; every block within 0.031 ms) | ≤ 0.031 ms | ±5 ms | ok (8/8) |
| T2 | envelope, left / right | from the replay | **0.99990 / 0.99990** | — | ≥ 0.95 | ok |
| T3 | RMS, zero → Schroeder | **−0.000 dB** | +0.0004 dB (zero 8 periods, Schroeder 11) | 0.0005 dB | ±0.5 dB | ok |
| T3 | crest factor, zero phases | **26.245 dB** | 26.256 dB | 0.011 dB | ±1.0 dB | ok |
| T3 | crest factor, Schroeder | **5.995 dB** | 6.020 dB | 0.024 dB | ±1.0 dB | ok |
| T4 | B's pulse after A's | **4,000.000 ms** (τ_B − τ_A 4,000.000 ms + first played sweeps +0.000 ms, from the log) | 3,999.976 ms (4 pairs; replay 4,000.000 ms) | 0.024 ms | ±10 ms | ok |
| T5 | envelope, left / right | from the replay (at G = 8, D3) | **0.99995 / 0.99995** | — | ≥ 0.90 | ok |
| T6 | centroid, p = 0 | **380.019 Hz** | 380.022 Hz (4 periods, 20.3 s held) | 0.0007 % | ±2 % | ok |
| T6 | centroid, p = 0.5 | **400.112 Hz** | 400.110 Hz (5 periods, 24.1 s) | 0.0004 % | ±2 % | ok |
| T6 | centroid, p = 1 | **420.072 Hz** | 420.071 Hz (6 periods, 27.4 s, ending at the first Raw step, RH002) | 0.0002 % | ±2 % | ok |
| T6 | centroid, Raw (0 dB, −0.4 dB/bin, +0.0035 dB/bin²) | **406.852 Hz** | 406.850 Hz (12 periods, 48.8 s) | 0.0004 % | ±2 % | ok |
| T7 | every CLIP read = the replay's sticky clip | 0 mismatches | **0** of 4,312 reads (none skipped) | 0 | exact | ok |
| T7 | CLIP 0 while the indicator < 0 dBFS | 0 violations | **0**. G 9 (−3.06 dBFS): CLIP 0; G 8 (+2.96 dBFS): CLIP 0 until the first clip; later steps not judged (sticky, RH002) | 0 | exact | ok |
| **C** | **first CLIP (brief §5), predicted** | **575.596 s after T1, both channels**; 16 samples at full scale in T7's G = 8 step | `render_float` **575.595750 s** L and R, 16 samples each; `render_exact` **575.595750 s** L and R, CLIP flags 16 L, 16 R (sweep 30,941,961). Board: CLIP 0 at **575.388 s**, 3 at **575.643 s** | both figures equal | exact | ok |
| T8 | REJECT[0] since connect | **0** | **0** (4,312 reads) | 0 | exact | ok |
| T8 | envelope, left / right | from the replay | **0.95070 / 0.95072** · *supplementary, renderer patched (D7): 0.9985 / 0.9986* | — | ≥ 0.95 | ok (by 0.0007; D7) |

The replay's peaks per take, from the same log (`clip_prediction.log`): T1 −12.44, **T2 −5.37, T3 −10.03, T4 −8.04, T5 −8.47**, T6 −6.58, T7 0.00, T8 −5.86 dBFS. The brief's figures (T2 −5.4, T3 −10.0, T4 −8.0, T5 −8.5) are confirmed.

**In one line.** The board played what the log says: lobe periods to 0.03 ms in 16 s, a 4 s offset to 0.024 ms, Schroeder's crest fall (26.26 → 6.02 dB at unchanged RMS) to 0.02 dB, every window centroid to 0.001 %, every CLIP read, and REJECT[0] 0 throughout.

**一行で。** ボードはログどおりに鳴った。16 s のローブ周期は 0.03 ms 以内、4 s のずれは 0.024 ms 以内。Schroeder の波高率低下（RMS 不変で 26.26 → 6.02 dB）は 0.02 dB 以内、窓の重心はすべて 0.001 % 以内。CLIP の読みはすべて予測どおりで、REJECT[0] は全期間 0。

## 4. The chain, measured against the replay / 収録系（再生との比較）

From `t1_local/chain_phase.log` and `t1_local/t8_chain.log` (diagnostics, after the WAV):

- **Gain.** The chain is flat: −12.60 … −12.71 dB in every band from 130 Hz to 1,046 Hz (T1–T7). Over T8 it reads −12.6 dB below 1 kHz and −13.1 to −13.4 dB from 3 kHz to 22 kHz. The analysis's "gain −14.72 dB" is a broadband projection on the replay, lowered by the residual misalignment of D6; it is not the chain's gain.
- **Phase.** A delay against the straight-line alignment that **drifts through the session**: +0.213 ms at T1, +0.12 ms at T2, +0.05 ms at T3, +0.01 ms at T4, −0.02 ms at T7. Below 200 Hz there is also a small phase lead, a high-pass of a few hertz. The recorder's clock is therefore not one constant ppm against the board's: it moves by a few tenths of a ppm over the 16 minutes.
- **Right against left** (T1, where L = R): −0.046 dB, +0.003 samples.

## 5. Deviations / 逸脱

Filed, not adjusted. None of them changes a tolerance or an expected value.

| # | Deviation | Effect | Status |
|---|---|---|---|
| D1 | **The test origin of T1 was pressed on the board**, twice, 19.64 s apart (KEY[1]: **confirmed by the architect**, 2026-12-23). It is not in the log, so the log was reconstructed for the analysis: two steps inserted, nothing else. | T1's landing is exact anyway (APPLIED_SAMPLE). The original log replays PASS as the evidence for the switch; the reconstruction replays PASS too. The alignment locked to the second press. | recorded |
| D2 | **T8 lasted about 4.5 min** (643.0 → 914.15 s after T1: 271 s) instead of 2–3 min. The recording stops at T1 + 927.6 s, 13.5 s into the final test origin; the log runs on to T1 + 1,058.8 s (status polls). | T8's rows use T8 up to the end of the recording. | recorded |
| D3 | **T5 at G = 8**, the preset's own, not G = 9 like the B0 presets. | The expected envelope is the replay's, which plays G = 8 from the log. | recorded |
| D4 | **T6: Raw typed in steps** (465.0 and 477.8 s) between the p = 1 hold and the Raw hold. | Handled by RH002 item 1 before the WAV: the p = 1 hold ends at 465.0 s. | handled before the WAV |
| D5 | **T7 went back to G = 9** at 628.8 s (via 7 and 8) after the first clip. | Handled by RH002 item 2 before the WAV: steps after the first predicted clip are not judged for "CLIP 0". | handled before the WAV |
| D6 | **The recorder's clock drifts against the board's** (§4): the analysis fits one straight line (offset + one clock) to the whole session. That line leaves T1, at the start, **10.24 samples (−76.7° at 998 Hz)** out of phase. T1's two estimators need the recording and the replay in phase: the carrier by the phase slope of their product, and the nulls by zero crossings. With 77° they fail. The chain's "lines" near the band are then fitted to T1 itself, and the carrier reads +0.169 Hz, with no usable null. T2–T8 do not depend on phase at 1 kHz and are unaffected. *Supplementary* (`t1_local/t1_local.md`): one number was measured, T1's delay in its own band (+10.244 samples), and the recording before T2 was advanced by it. The committed analysis, unchanged, then gives **carrier 997.9627 Hz (error 0.0068 Hz) and null spacing 253.6242 ms**. Only 3 nulls are usable, ± 0.13 ms, so the null spacing is a weak pass. Alignment-free checks agree: over T1 the transfer is flat (−12.62 dB, ± 0.13 dB p10–p90), and from 10 to 64 s the recording's spectral centroid is the replay's to +0.0003 Hz (`t1_local/t1_spec.log`). | **T1 carrier and null spacing FAIL** in the committed analysis. They are a limit of the analysis (the plan's error, not the board's): a straight-line clock was assumed for 16 minutes. | **closed 2026-12-24** (O1; §10.3). Was: open |
| D7 | **`lab_render.render_float` (B0, RH001) renders silence** for a segment that starts at MG mute (−2³¹) when MG rises inside it. The separable path's `amp0 = exp2_q131(win + LP·16 + MG(start)·16)` underflows to integer 0, and the per-sample MG factor then multiplies 0. In this session only one segment is affected: the Lab's final test origin at T1 + 914.15 s, which lands during the mute of 908.58 s. `render_exact` and the RTL replays are not affected. *Supplementary* (`render_float_mute/`): a patched copy, with the separable path's reference level taken without MG, equals `render_exact` to 0.5 LSB. With it, T8's envelope correlation is **0.9985 / 0.9986** instead of 0.9507 / 0.9507. | T8's envelope row passes by 0.0007 in the committed analysis; the margin is the renderer's, not the board's. `media/envelope_T8.png` shows the committed prediction; `media/envelope_T8_end_render_float_mute.png` shows both. | **closed 2026-12-24** (O2; §10.3). Was: open |
| D8 | T0's floor carries a family of lines at ≈ 48.97 Hz multiples (−80.9 dBFS and below). The 250 Hz splitter comb of 2026-10-18 (−57 dBFS) is absent. The chain is not that of 2026-10-18: the splitter's analog audio output went to a Maschine MK3 audio interface (architect, 2026-12-23). | The floor and the drifting clock of D6 belong to the chain; outside WPMS. | recorded |
| D9 | **The left–right image of T8 was not played**: it will be a separate take. | No row. | separate take |
| D10 | **The analysis's input is a file rendered by WaveLab**, not the recording itself (architect, 2026-12-24). §1 calls `WPMS LAB 02.wav` the recording. The recording before the render is `WPMS LAB 02 orgn.wav` (§10.1). | None on any verdict: every rendered sample is the original times one gain (+0.001078 dB), rounded to 24 bits (§10.2). The corrected analysis gives the same verdicts on both files (§10.3). | recorded 2026-12-24 |

**The practice session of 2026-12-20** (an older image, no log saved) is not evidence and is not used here.

**S0.** B0's expected values were committed in `efc3d2e` (2026-12-18 11:37 UTC, "B0 of the Lab board session: expected values, presets, analysis, self-test"). **The architect did not write a hash down at S0** (2026-12-23): S0 rests on that commit, which precedes the session.

## 6. Media for the video (plan §5 B2 item 4) / 動画用の素材

In `host_lab/2026-12-22_board/media/`, made by `lab/lab_board_media.py` (RH001, figures only) from the recording, the log and `analysis/analysis.json`:

| File | Content |
|---|---|
| `spectrogram_T1.png` … `spectrogram_T8.png` | the recording, left channel, each take in its own band; T8 over 0–24 kHz with the chirp overflows marked (100 Hz/bin at T1 + 686 s, 1000 at 707 s, 2000.001 at 771 s, 20000 at 854 s) |
| `envelope_T2.png`, `envelope_T5.png`, `envelope_T8.png` | predicted (the replay of the log, through the alignment, gain and floor of the analysis) against recorded, 10 ms RMS, left and right |
| `envelope_T8_end_render_float_mute.png` | T8's last 48 s: the committed prediction and the patched renderer's (D7) |
| `first_clip.png` | T7, G = 8: the replay's samples (`render_exact`) around the first clip at 575.595750 s, with the board's reads 0 at 575.388 s and 3 at 575.643 s; the samples at full scale |

No MP4 was made.

## 7. Self-test of the changed analysis (before the WAV) / 変更した解析の自己検証

`selftest_rh002/selftest.md`: **PASS**, 9 cases, 1,765 s. These are the seven of B0: nominal B and A within a tenth of every tolerance, and five mutants each caught by its own feature alone. Two new cases follow (brief §3): a T6 hold followed by intermediate Raw settings, and T7 returning to G = 9 after the first clip. Both are within a tenth of every tolerance. On the B0 analysis (RH001) the same two recordings give the T6 p = 1 centroid outside a tenth of its tolerance and a T7 "CLIP 0" FAIL (`selftest_rh002/old_vs_new.log`).

## 8. Open points / 未決事項

- **O1 (D6).** The analysis's alignment for a long session: fit the offset locally per take (from the anchors near it), or fit a smooth clock instead of a straight line. Then re-run, and T1 would be judged by the committed rule. Not done here (brief: stop after the report). *Closed 2026-12-24: `analyze_lab_recording.py` RH004 (`host_lab/2026-12-24_d6_d7/`), re-run on the recording (§10.3).*
- **O2 (D7).** Fix `render_float`'s separable path (the one-line change of `render_float_mute.py`), and add a case to `lab_render.py`'s self-test: a landing in a mute, MG rising after it. Not done here. *Closed 2026-12-24: `lab_render.py` RH002 (`host_lab/2026-12-24_d6_d7/`), re-run on the recording (§10.3).*
- **O3.** *Closed 2026-12-23.* The architect confirmed option B (HDMI splitter analog output → Maschine MK3, D8) and the two KEY[1] presses (D1); no hash was written down at S0.

## 9. Files / ファイル

`host_lab/2026-12-22_board/`:

| Path | What |
|---|---|
| `wpms_gui_20261222_221042.json`, `…_with_origin.json`, `wpms_times_20261222_221057.csv` | the inputs (§1) |
| `selftest_rh002/` | the self-test of RH002 (§7), committed before the WAV |
| `replay_original.log`, `replay_with_origin.log` | the RTL replays (§2) |
| `clip_prediction.log` | the takes found in the log, the first CLIP in both renders, the replay's peaks |
| `analysis/analysis.md`, `.json`, `analysis_run.log` | **the committed analysis on the WAV** (option B) |
| `t1_local/` | D6: `chain_phase.*`, `t1_spec.*`, `t1_phase.*`, `t8_chain.*` (diagnostics) and `t1_local.*` (supplementary T1) |
| `render_float_mute/` | D7: the bug shown, the affected segment, the patched copy, T8 supplementary |
| `media/` | §6 |

## 10. Supplement of 2026-12-24: before and after WaveLab's render / 補足：WaveLab のレンダリング前と後

*Supplementary. No verdict of §3, no tolerance and no expected value is changed. Evidence: `host_lab/2026-12-24_render_compare/`.*

**JA.** 12/22 の解析の入力は、WaveLab でレンダリングしたファイルだった（D10）。元の録音と全 95,466,240 サンプルで比べた結果、レンダリング後は「元の録音 × 1.000124097 を 24 bit に丸めたもの」と 1 サンプルの例外もなく一致した。サンプルレート変換、先頭のずれ、ディザー、途中の変化は無い。そこで main の解析（RH004、D6・D7 の修正入り）を両方のファイルに通したところ、どちらも全行が許容差内だった。これで D6・D7 を閉じる。ただし T1 のヌル間隔は、使えるヌルが 3 個だけの弱い合格である。

### 10.1 The two files / 二つのファイル

| | Before the render | After the render (the input of §3) |
|---|---|---|
| File | `WPMS LAB 02 orgn.wav` | `WPMS LAB 02.wav` |
| SHA-256 | `b63d00672d3e9105486a78037b04974e02877de75f7d7b31dab2ef67dfc22f64` | `e039420592c7c3df515e99bbfc9d21c0dd3da8933176f6889bd4a7e1956bd05e`: **equal to §1's**, checked first |
| Bytes | 286,398,800 | 286,398,800 |
| Header | PCM, 48,000 Hz, 24 bit, 2 channels | the same |
| Length | 47,733,120 frames = 994.44 s | the same |

Both were read from the architect's copies on Google Drive. Neither is in the repository. WaveLab's settings: §10.4.

### 10.2 What the render did / レンダリングがしたこと

| Question | Result |
|---|---|
| Sample rate conversion | **none**: rate and frame count are equal, clock slope 0.0000 ppm |
| Offset at the start | **0 samples**, and 0.0000 samples in every take, T1 to T8, both channels |
| Gain | **+0.001078 dB** (× 1.000124097), the same in both channels |
| Dither, filter, automation | **none**: rendered = round(original × that gain) for all 95,466,240 samples, 0 exceptions |
| Residual after the gain | −150.5 dBFS RMS (0.25 LSB), peak −142.6 dBFS: the rounding. The recording's floor is −77.6 dBFS |
| Change along the file | none: +0.001071 to +0.001078 dB by take, from every sample. The small differences are the rounding of quiet samples |

The render did not change the sound beyond that one gain. Every feature of §3 is a frequency, a time, a ratio or a correlation, so the gain does not enter them; T0's floor moves by 0.0001 dB.

### 10.3 The corrected analysis on both files / 直した解析を両方に

`analyze_lab_recording.py` RH004 of main (`d03c4d4`), `--option B`, the `_with_origin.json` log. **Verdict: PASS on both files**, every row within its tolerance.

| Take | Feature | Expected | §3 (committed) | Before the render | After the render | Tolerance |
|---|---|---|---|---|---|---|
| T1 | carrier | 997.9695 Hz | 998.1386 Hz, **FAIL** | **997.9657 Hz** (error 0.0038) | 997.9657 Hz | ±0.02 Hz |
| T1 | envelope null spacing | 253.6238 ms | no usable null, **FAIL** | **253.736 ms** (error 0.112; 3 nulls, ± 0.14 ms) | 253.736 ms | ±0.5 ms |
| T1 | its own delay against the session's line | — | — | +10.175 samples | +10.175 samples | recorded |
| T8 | envelope, left / right | from the replay | 0.95070 / 0.95072 | **0.99855 / 0.99856** | 0.99855 / 0.99856 | ≥ 0.95 |

- Every other row is within tolerance on both files and moves only in the last digits against §3.
- **D6 is closed**: T1 passes by the analysis itself. The null spacing is a weak pass, as in the supplementary run of §3: only 3 nulls are usable, and their uncertainty (0.14 ms) is as large as the error.
- The carrier reads 3.0 mHz higher than in `t1_local/` (997.9627 Hz). The two runs take out T1's delay differently (10.175 against 10.244 samples); the exact cause was not looked into. Both are well inside ±0.02 Hz.
- **D7 is closed**: T8's margin is no longer the renderer's.

### 10.4 WaveLab's settings / WaveLab の設定

From the architect's two screenshots of 2026-12-24 (20:30 and 20:31; not in the repository). **They were taken two days after the recording, with the original file open**: they show the settings of that day, not a record of the render itself.

| Setting | Shown |
|---|---|
| File properties of `WPMS LAB 02 orgn.wav` | 273.13 MB, 2026-12-22 22:31:11, stereo, 48,000 Hz, 24 bit: agrees with §10.1 |
| Render | whole file; Wave, PCM; channels and sample rate as the input stream, bit resolution as the source file (24 bit) |
| Options | "bypass the master section" **not ticked**; no fades at the boundaries, no reverb tail |
| Master section | **on**. MasterRig greyed out (off); RX 8 Voice De-noise, Neoverb, Ozone 11 and Tonal Balance Control 2 loaded, each with its orange button lit, read here as "bypassed" |
| Master level | +0.0 / +0.0 dB (one decimal shown) |
| Resampling, final effects / dithering | nothing shown as active |

- **These settings agree with §10.2**: same format, no conversion, no dither. A working noise reducer, reverb or limiter cannot give one gain for every sample, so the measurement itself shows that no effect altered the sound of the rendered file, however the orange buttons are read.
- **The source of +0.001078 dB is not identified.** The signal did pass through the master section. A fader a thousandth of a dB off zero would still read "+0.0", which would fit, but the screenshots cannot show it.
- **Added 2026-12-25, the architect's account: the gain is most likely the master fader, set by hand.** After starting the render the architect noticed the master fader at about −24 dB and quickly raised it by hand to near 0, not exactly to 0. A fader left +0.001 dB off zero fits the measurement. The move was in time for the file: its very first samples are already at the final level (the first frame is −276 / −268 LSB in both files; at −24 dB it would be about −17), and the one gain holds to the last sample. How WaveLab applied a move made after the start is not known.
- **For the next take** (T8's image, D9): analyse the recording itself, or tick "bypass the master section" when rendering.

**JA.** 画像は 12/24 のもので、12/22 のレンダリング時の記録ではない。形式の設定は §10.2 の実測と合う。マスターセクションは有効で、ノイズ除去・リバーブ・Ozone が読み込まれていた（オレンジのボタンは「バイパス中」と読んだ）。全サンプルが単一の利得で一致したので、これらは音に効いていない。+0.001078 dB の出所は特定できない。フェーダーがごくわずかに 0 からずれていても表示は「+0.0」になるので、候補ではあるが、画像からは確かめられない。**（2026-12-25 追記）** 大中さんの証言：書き出しを始めてからマスターフェーダーが −24 dB 付近にあるのに気づき、慌てて手で 0 付近まで上げた。正確に 0 には合わせていない。+0.001078 dB の出所は、このフェーダーの位置と考えるのが最も自然である。ファイルは最初のサンプルから最終の音量なので、持ち上げは間に合っている。次のテイク（D9）は、録音そのものを解析に使うか、「マスターセクションをバイパス」を有効にしてレンダリングするのがよい。
