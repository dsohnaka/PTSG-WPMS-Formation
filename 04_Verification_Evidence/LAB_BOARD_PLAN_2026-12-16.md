# WPMS Lab on the board: verification plan for Build Log #6 (expected first, then the take)
# WPMS Lab 実機検証計画——Build Log #6 のために（期待値を先に、撮影は後に）

*PTSG-WPMS-Formation amanuensis · 2026-12-16 · CC0. For the architect, and as a brief for Claude Code (Phases B0 and B2).*
*Place: `04_Verification_Evidence/LAB_BOARD_PLAN_2026-12-16.md`. Supersedes the procedure of `reports/lab_v1.md` §2 (B-L1 … B-L6), which it absorbs.*
*OUTSIDE WPMS: WPMS Lab is an L4 tool. What is verified here is the Lab and the chain from the host to the sound.*

---

## 0. In one page / 一枚で

**JA.** WPMS Lab は実機で常用され、安定して動いています。Log #6 に要るのは、それを「期待値を先に書き、測って照合した」正式な記録にすることと、その様子を見せる動画です。

本計画は四段で進めます。
- **B0（Claude Code、収録前）**：期待値を計算して先にコミットします。プリセットと解析スクリプトを用意し、合成録音で自己検証しておきます。
- **B1（アーキテクト、収録）**：決まった順の 8 テイクと自由演奏を、音声と画面で同時に収録します。
- **B2（Claude Code、収録後）**：セッションログを RTL で再生し、録音と予測を照合して報告書にまとめます。
- **B3（祐筆）**：Log #6 を起草します。

合格の芯は三つです。
1. 全セッションで REJECT[0] = 0。
2. ログの RTL 再生が PASS。
3. 録音の特徴量（零点間隔、ローブ周期、波高率、ローブの時間差、スペクトル重心）が、先に書いた期待値と許容差内で一致すること。

**EN.** WPMS Lab is in regular, stable use on the board. Log #6 needs that turned into a formal record, written as expected first and then measured and compared, together with a video that shows it.

The plan has four phases:
- **B0 (Claude Code, before the take):** compute the expected values and commit them first; prepare the presets and the analysis script, self-tested on synthetic recordings.
- **B1 (architect):** eight scripted takes and one free performance, audio and screen recorded together.
- **B2 (Claude Code, after):** replay the session log in RTL, compare the recording with the prediction, and write the report.
- **B3 (amanuensis):** draft Log #6.

The core of acceptance has three parts:
1. REJECT[0] = 0 throughout the session.
2. The log's RTL replay PASSES.
3. The recording's features (null spacing, lobe period, crest factor, lobe time offset, spectral centroid) match the pre-written expected values within tolerance.

---

## 1. Principles / 原則

1. **Expected first, provably.** B0's expected tables are committed before the session, and the commit hash is written into the session sheet (§4, S0). The report quotes that hash.
2. **The replay is the prediction.** The Lab's saved log, replayed by `gui/cosim_gui_replay.py`, gives the exact samples WPMS should have produced. Features that depend on GO timing (lobe positions after a seed, chirp envelopes, the free performance) are therefore predicted from the replay, while timing-free features (periods, null spacing, crest, centroid) are written before the session from the realized integers.
3. **Realized integers, not knob values.** Every expected value is computed from the words actually sent (`slots`), not from the knob's nominal value. Example: Δf = 0.0625 Hz on the knob is OMD1 = 5,592, realized as 0.0624955 Hz, so the lobe period is **16.0012 s**, not 16 s.
4. **The recording chain is measured, not assumed.** Take T0 records the chain's own floor, and T1 calibrates its clock (the analog chain read +20 ppm on 2026-10-18).
5. **Own risk stays own risk.** Lab's guards are indicators (ruling 2026-10-19). Only the switch's rules refuse, and REJECT[0] = 0 is the session's requirement.

---

## 2. Recording chain / 収録系

| | Option A, preferred if available | Option B, existing chain |
|---|---|---|
| Audio | HDMI → USB capture device with **digital** audio (UAC, 48 kHz PCM) → OBS | HDMI → audio splitter → Zoom H4n Pro analog in → USB → Cubase (24 bit / 48 kHz) |
| Known issue | the device may scale or resample; T1 tells | 250 Hz comb from the splitter, −57 dBFS at 750 Hz (`reports/gui_board.md` §4.5) |
| Extra check possible | **E-BIT**: if the capture is transparent, the recorded PCM equals the replay sample for sample after alignment | none; tolerances of §3 apply |
| Video | OBS: screen 1080p (Lab window plus status), audio from the same device | OBS screen capture; audio from Cubase aligned afterwards on T1's onset |

**Common settings.**
- WAV 48 kHz / 24 bit, stereo; no normalization, no limiter, no EQ in the recorder.
- One continuous recording for the whole session if possible: one file is easier to align than many.
- B-roll (optional): the board, the oscilloscope and the speaker, filmed on a phone for the video's opening.

**同期。** 収録はセッション全体で 1 本にするのが理想です。T1 の「Test origin」の立ち上がりが、ログの GO 時刻と録音を結ぶ基準点になります。

---

## 3. Takes and expected values / テイクと期待値

Each expected value is computed in B0 by `lab_expected.py` from the presets' slots and the customer's oracle. The numbers below are those already known. Rows marked "B0" are to be filled by the generator before the session.

| Take | Content | Duration | Feature measured | Expected | Tolerance (B / A) |
|---|---|---|---|---|---|
| **T0** | Floor: SW[3] = 1 (soft mute), nothing changes | 10 s | level and spectrum of the chain alone | WPMS output exactly 0 (Ch.4 C4-D6). Option B: the splitter comb as on 10-18 (≤ −57 dBFS) | recorded only |
| **T1** | **Test origin** (the log must start here) | 60 s | carrier frequency; envelope null spacing; chain clock | 997.97 Hz; nulls every **253.62 ms** (N = 1,008); main lobe period **255.65 s** (shown on screen, not measured in 60 s) | ±0.02 Hz after ppm correction; ±0.5 ms. Clock offset recorded and applied to T2–T8 |
| **T2** | Preset **Dirichlet scale** (8 blocks, N = 126) | 40 s (≥ 2 periods) | each block's lobe period (band-filtered); overall envelope | **16.0012 s** per block; envelope from the replay | ±5 ms; envelope correlation ≥ 0.95 / ≥ 0.99 |
| **T3** | **Schroeder, single block**: new preset `lab_t3_single.json` (one block, N = 240, Gaussian window). Zero phases for 2 periods, then Phases → Schroeder → **Seed**, 2 periods | 70 s | RMS and crest factor (peak / RMS) over whole periods, before and after Seed | **RMS unchanged** (same slots, Parseval); crest from CF_zero to CF_schr, both B0 (V-L1 for N = 240, flat window: 26.81 → 5.60 dB) | RMS ±0.5 dB; crest ±1.0 dB / ±0.2 dB |
| **T4** | **Lobe offset pair**: new preset `lab_t4_pair.json`, two blocks in separate bands, τ_A = 0, τ_B = 4 s, loaded once | 40 s | time from A's pulse to B's pulse (band-filtered peaks) | **4.000 s** plus the GO-time difference between A's and B's seeds, taken from the log (a few ms) | ±10 ms / ±1 ms |
| **T5** | Preset **Chirp bloom** (3 blocks, N = 240, chirp ±0.0005, +0.001 Hz/bin) | 40 s | envelope; spectrogram (each 16 s pulse blooms into a sweep) | envelope from the replay | correlation ≥ 0.90 / ≥ 0.99 |
| **T6** | **Window sweep**, one block of T3's preset: peak position p = 0, 0.5, 1 (20 s each), then Raw mode with a positive curvature (inverted window, 20 s) | 80 s | spectral centroid of each hold (power spectrum over whole periods) | centroid Σ f_k A_k² / Σ A_k² for each hold (B0) | ±2 % / ±0.5 % |
| **T7** | **Headroom against CLIP** (own risk): raise G by steps with T2's preset until the headroom line turns red; read CLIP (0x016) at each step | 40 s | CLIP count against the indicator | CLIP stays 0 while the indicator is below 0 dBFS; above, it may count (the indicator is a conservative upper bound, `lab_v1.md` D3) | exact (counter read) |
| **T8** | **Free performance** (the video's main piece): any presets, knobs, seeds | 2–3 min | REJECT[0]; envelope | REJECT[0] 0; envelope from the replay | correlation ≥ 0.95 / ≥ 0.99; **E-BIT** with option A |

**A correction to `lab_v1.md` B-L2.** The earlier expectation, "the RMS rises by about the crest-factor difference", holds only if the peak is held fixed. In the Lab the amplitude slots do not change when the phase preset changes. The RMS therefore stays the same, and it is the **peak** that falls by CF_zero − CF_schr. T3 tests the corrected statement.

**lab_v1.md B-L2 の訂正。** 位相を変えても振幅スロットは変わらないので、RMS は不変です。下がるのはピークで、その量は波高率の差になります。T3 はこの訂正後の命題を検証します。

---

## 4. Session sheet (B1, the architect) / 収録シート

| Step | Action | Note |
|---|---|---|
| **S0** | Write down B0's commit hash; load the Phase 6 image (50 MHz); SW[1:0] = 11, SW[2] = 0, SW[3] = 0; **GUI and ISSP editor closed**; SignalTap closed | the hash is what makes "expected first" provable |
| S1 | Start the recorder (one file) and OBS | levels: peaks of T2 around −12 dBFS on the recorder |
| S2 | `start_lab.bat` (bridge plus Lab, connected) | — |
| S3 | **T0**: SW[3] = 1 for 10 s, then SW[3] = 0 | say "T0" aloud or type a marker in OBS, if convenient |
| S4 | **T1**: press **Test origin**, 60 s | the replay requires the log to start here |
| S5 | **T2** … **T7** in order, as in §3 | load presets with **Load preset…**; the new presets of B0 are in `presets/` |
| S6 | **T8**: free performance | this is the video's main piece |
| S7 | Status: REJECT[0] "+0 since connect"; errors 0; read CLIP | screenshot |
| S8 | **Save log**; stop OBS and the recorder | — |
| S9 | Send back: the Lab log (.json) and its times (CSV); the WAV; the OBS video; the screenshot; one line per take (what you heard, anything unexpected) | to `04_Verification_Evidence/host_lab/<date>_board/` |

Time: about 15 min of takes, plus setup. An extra free take can follow S8 in a new log, if wanted.

---

## 5. Brief for Claude Code / Claude Code への依頼

### B0 — before the session (commit before S0)

1. `hw/tools/host/lab/lab_expected.py`: from the presets' slots and the customer's oracle, writes `04_Verification_Evidence/host_lab/expected_<date>.md` / `.json` with every "B0" value of §3 and the known ones re-derived from the integers (T1's 253.62 ms and 997.97 Hz; T2's 16.0012 s).
2. Presets `lab_t3_single.json` and `lab_t4_pair.json` (format as the three starters). For T4, place the two blocks at least an octave apart, so that band filters separate them.
3. `hw/tools/host/lab/analyze_lab_recording.py`:
   - align the recording with the replay on T1's onset and correct the clock offset measured in T1;
   - find the take boundaries from the log's GO times;
   - measure every feature of §3;
   - compare the envelope with the replay (RMS in 10 ms frames, normalized correlation);
   - attempt E-BIT when given option A's capture.
4. **Self-test** of the analysis on synthetic recordings. Each synthetic input is the replay of the V-L2 log, then a +20 ppm clock, a random offset, the 250 Hz comb at −57 dBFS, and white noise at −80 dBFS. Every feature must be recovered within one tenth of its tolerance. Five mutants must be caught: τ wrong by 50 ms, crest by 2 dB, centroid by 5 %, period by 10 ms, a missing take.

### B2 — after the session

1. `cosim_gui_replay.py` on the session log: PASS required.
2. `analyze_lab_recording.py` on the WAV: the table of §3 with a Measured column.
3. `reports/lab_board.md`, written expected first in the style of `gui_board.md`. Deviations are filed, not adjusted; if one is the plan's error, it is recorded as such.
4. Media for the video: a spectrogram strip of each take, and one figure of "predicted (replay) against recorded" envelopes for T2, T5 and T8 (PNG, plus a short MP4 if convenient).

---

## 6. The video / 動画

| Part | Length | Picture | Sound |
|---|---|---|---|
| Opening | 15 s | B-roll: board, oscilloscope, speaker | T1 (test origin) |
| Dirichlet scale | 30 s | Lab screen | T2 |
| Schroeder | 30 s | Lab screen, then the crest numbers overlaid (B2) | T3: the pulse turning into a sustained tone |
| Lobe offset | 20 s | spectrogram strip with the 4 s offset marked | T4 |
| Chirp bloom | 30 s | Lab screen plus spectrogram | T5 |
| Window | 20 s | Lab screen; centroid marker on the spectrum | T6 |
| Free performance | 60–90 s | Lab screen | T8 |
| Closing | 10 s | the "predicted against recorded" figure | — |

Total about 4–5 min. The figures come from B2, so editing waits for the report.

---

## 7. What Log #6 can claim, if everything passes / 合格したときに Log #6 が言えること

- A sound-design tool driving a 1,008-oscillator engine over JTAG, refused nothing across the whole session (REJECT[0] = 0).
- Every sound in the recording was predicted before it was made: the timing-free features from the integers, written first, and the rest from the session's own log, replayed through the RTL.
- Schroeder phases lowered the peak by about 20 dB at an unchanged RMS, as Parseval requires.
- With option A and E-BIT passing: **the recording equals the simulation, sample for sample.**

---

## 8. Open points for the architect / アーキテクトへの確認事項

1. Recording option: A (digital capture device), B (existing chain), or both at once.
2. T7 (CLIP) included, or left out of the formal session.
3. Whether the opening B-roll is wanted.
