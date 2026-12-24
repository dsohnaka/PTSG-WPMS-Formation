# D6 and D7 of the Lab board session, fixed in the analysis / Lab 実機セッションの D6・D7、解析側の修正

*CC0 · 2026-12-24 · Claude for the architect. **OUTSIDE WPMS.** Nothing here is SILICON: host renders of the session's log and synthetic recordings. The WAV of 2026-12-22 is not in the repository, so the committed analysis has not been re-run on it here (§4).*

**JA.** `reports/lab_board.md` の O1(D6)と O2(D7)を解析・描画側で直した。D7 は `render_float` の一行の修正で、12/22 のログでも T1 + 915 s の無音が消えた。D6 は T1 だけを T1 自身の遅れで判定するようにした（12/23 の補足解析 `t1_local` と同じ考え方を、確定版の解析に入れたもの）。許容差と期待値は変えていない。12/22 の WAV での再解析は、WAV のある大中さんの PC で行う必要がある。

## 1. D7: `render_float` at MG mute (`lab_render.py` RH002)

The separable path's reference level now includes MG only when MG is constant over the segment; otherwise the per-sample factor carries all of MG. `d7_check.log` (`d7_check.py`, no WAV):

| Render | the self-test's new case: peak | max \|float − exact\| | the 2026-12-22 log, T1 + 915.5 s, from T1 + 880 s |
|---|---|---|---|
| before (main `2d6d332`) | 0.0 LSB (silence) | 17,145 LSB | −240.00 dBFS (silence) |
| this branch | 17,145.2 LSB | 0.500 LSB | −25.36 dBFS (`render_exact` −25.36; max 0.51 LSB) |

`lab_render.py --selftest`: **PASS** (`lab_render_selftest.log`), with case 4 added: a landing in a mute, MG rising after it. `render_exact` and the RTL replays were never affected.

## 2. D6: T1 judged with its own delay (`analyze_lab_recording.py` RH004)

Before the carrier and the nulls, T1's own delay against the session's straight line is measured (the phase of the in-band product of recording and replay over T1's first 10 s, within half a period of 998 Hz) and the recording is read that much later for T1 only. Repeated with the chain's lines taken out until it no longer moves. T2 to T8 are unchanged (they do not depend on phase at 1 kHz: `lab_board.md` D6). `T1_LOCAL = False` restores RH003.

`lab_session_sim.synthesize(drift=(amp, tau))` (RH004) makes a recorder clock that drifts beyond a straight line, rendered in pieces of 5 s on straight lines through the curve (no interpolation of the sound). With 14 exp(−t / 120 s) samples, the session's line leaves T1 6.8 samples off, about as on 2026-12-22 (10.24).

| Case (`--cases drift`, `selftest_drift/`) | Result |
|---|---|
| the drifting clock, judged at the tolerance (as RH003's chain case) | **ok**: every row within tolerance; T1 carrier error 0.0011 Hz (±0.02); T1's onset 0.013 samples off (the line alone: 6.838) |
| the same without T1's own delay (RH003) | **ok**: T1 fails as on 2026-12-22 (carrier 0.051 Hz off, no usable null), nothing else fails |

Not reached: within a tenth of the tolerance. In the drifting case the null spacing reads 253.528 ms (0.096 ms off; ±0.5 ms, a tenth 0.05), with only 8 usable nulls (39 in the nominal cases). On 2026-12-22 the supplementary T1 also had only 3 usable nulls (`t1_local.md`: a weak pass). The nulls are the weak estimator of T1 when the clock is not a straight line; the carrier is not.

## 3. No change elsewhere

| Part | Result |
|---|---|
| `--cases base` (the nine cases of RH002: nominal B and A with E-BIT, five mutants, two RH002 sessions) | **PASS**, every case as before (`selftest_base/`) |
| `--cases stereo-short` (T1 and T8 only, RH003: nominal, the board-like chain, four mutants) | **PASS**, 7 cases (`selftest_stereo-short/`) |

In the nominal cases T1's own delay is 0.005 samples or less, so their numbers move in the last digits only. `base` and `stereo-short` ran before a last tidy-up of the T1 code that changes no result (a helper's arguments); `drift` ran on the final code.

## 4. Not done here / ここではしていないこと

- **Re-running the committed analysis on the WAV of 2026-12-22**, so that `reports/lab_board.md` D6 and D7 can be closed from the recording itself. The WAV (about 286 MB) is on the architect's PC:
  `python analyze_lab_recording.py ../../../../../04_Verification_Evidence/host_lab/2026-12-22_board/wpms_gui_20261222_221042_with_origin.json REC.wav --out DIR`
  Expected from the supplementary runs: T1 carrier near 997.9627 Hz, T8 envelope near 0.9985 / 0.9986.
- `reports/lab_board.md` is not edited: its D6 and D7 stay as filed until that run.
- `--cases stereo-full` (whole sessions with the stereo part, options A and B) was not re-run.
