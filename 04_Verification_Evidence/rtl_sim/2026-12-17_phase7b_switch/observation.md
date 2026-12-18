# Observation — Phase 7b-1: the switch's GO-time checks on the customer's REJECT codes / 観測——Phase 7b-1：顧客の REJECT コードによる GO 時検査

*CC0 · 2026-12-17 · RTL-SIM (Icarus Verilog 12.0, Python 3.13) · `wpms_switch.v` RH004 and its tools · report: `reports/phase7b_switch.md` (expected values committed first at 2f7956d).*

## What was run / 実行したもの

| File | What |
|---|---|
| `logs/run_phase5.txt` | `run_phase5.sh` RH002, `REGRESSION=0` (Phases 2–4 untouched by 7b): the ROM check, the compile, 23 cosimulation runs (today's and the new cases), `check_host_tcl.py`, the 33 mutants, the resource ESTIMATE, the evidence run |
| `logs/cosim_switch.txt` | every cosimulation report, in full |
| `logs/cosim_switch_mutants.log` | 33/33 killed |
| `logs/e1_compare.txt` | E1: each run of today's traffic against the baseline's events (`e1_compare.py`, CONFIG mapped): 10/10 identical |
| `logs/cosim_board.txt`, `logs/e8_compare.txt`, `board/ew6_{50,100}.json` | E8: the board bench at both budgets; the comparison with the baseline; ew6's new result |
| `logs/cosim_gui_replay_board_gui.txt`, `logs/test_gui_bridge.txt`, `logs/check_host_tcl.txt` | E9 |
| `logs/cosim_gui_replay_v_l2_lab.txt`, `logs/test_lab.txt` | E10 |
| `logs/yosys_stat.txt` | the ESTIMATE of E11 (the switch, the bridge, the key pulse) |
| `baseline/` | the same set on main 411ec90 before any change, same container: the reference of E1 and E8 |

## Result / 結果

Every check of §1 E1–E10 is as expected. E11, the Quartus fit, is the architect's; it came as expected on 2026-12-18 (`quartus/2026-12-18_DE10_Nano_wpms_7b/`). The table with the numbers is in the report, §2.

- **E1.** Today's traffic is identical to the baseline event for event, the CONFIG word aside.
- **E2–E5.** 564/564 hand-written expectations met at each budget; `board7b` 20/20; `rom7b` 4/4.
- **E6.** 21,653 random transactions including every code, all equal to the model.
- **E7.** 33/33 mutants killed.
- **E8.** The bench is identical except ew6, which is now refused at GO time, as designed.
- **E9, E10.** The GUI and the Lab replays are as before.

**和文.** 期待値（§1）の E1〜E10 はすべて期待どおり。E11（Quartus のフィット）はアーキテクトによるもので、2026-12-18 に期待どおりの結果が届いた。数値は報告書 §2 に記した。
