# Phase 7b-1 — GO-time data checks in the switch, on the customer's REJECT codes (W-R33) / スイッチの GO 時データ検査（顧客の REJECT コード）

*CC0 · opened 2026-12-17 by Claude Code for the architect, per `PHASE7B_BRIEF_GO_Time_Checks_2026-12-16.md` (the amanuensis, 2026-12-16). Build: the 50 MHz revision, NMAX 1,008 (the architect, 2026-12-17: "従来の50MHz、NMAX1008版に対して"). Normative: Register W v0.9.1 (W-R32, W-R33, W-R34); the customer's reply of 2026-12-15 §2.1; customer Ch.5 (`FPGA_Spectrum_Engine_OpenPrompt` @ 891fce6) §5.4–§5.6; Register Map v0.4 §7.*

*State (2026-12-18, final): **done in RTL-SIM, E1–E10 as expected (§2); E11, the architect's 50 MHz fit of 2026-12-18, as expected: timing met, the switch +37 ALMs (§2). The board check (§4), 2026-12-18: 9/9 ok.** Phase 7b-1 is complete; 7b-2 and 7c are not started (brief). §0 and §1 were committed before any change to `hw/`, at **2f7956d**, and are left as written; the deviations are in §5. The main one: §0 D1's remedy was replaced by SD-20's existing ruling (§5 D1′).*

*状態（2026-12-18）：**RTL-SIM で完了。E1〜E10 は期待どおり（§2）。E11（アーキテクトの 50 MHz フィット、2026-12-18）も期待どおり：タイミング充足、スイッチ +37 ALM。実機確認（§4、2026-12-18）も 9/9 ok。** Phase 7b-1 は完了。7b-2・7c には着手していない（ブリーフどおり）。 §0・§1 は `hw/` を変える前に 2f7956d でコミットし、そのまま残した。逸脱は §5 に記す。主なものは、§0 D1 の対処を既存の SD-20 の裁定に置き換えたこと（§5 D1′）。*

**和文要旨.**
- スイッチの GO 時検査を、顧客の REJECT コード（W-R33）に揃えた（`wpms_switch.v` RH004）。
  - LE0 の符号の影を持ち、LE0 < 0 のブロックを掲載する GO を 0x16 で拒否する。
  - 拒否の理由は LAST_REJECT（0x038、W1C）に入る。
  - 拒否された GO の項目は構えたまま残る。OWNER への書込みで解除できる（ROM が構えた項目は除く。SD-20）。
  - CONFIG[31:24] に N_MIN を入れた。
- 今日の正常な交通は、CONFIG を除き事象単位で以前と同一だった。
  - 手書きの期待値はすべて満たし、21,653 件の乱数トランザクション（全コードを含む）もモデルと一致した。
  - 変異体は 33/33 を検出した。
  - 基板ベンチは ew6 以外すべて同一。ew6 は設計どおり GO の時点で拒否される。
  - GUI と Lab の再生も以前どおり。

---

## 0. Readings decided before any code / コードの前に決めた読み方

Six points the brief does not settle, or settles in a way that collides with the code as it stands. Each was found by reading the code; none is a design change outside the switch's scope.

1. **D1 — the ROM writes OWNER after arming; it would disarm itself.**
   - The ROM's list today (`gen_switch_rom.py`): the slots of block 0, RTOUT[0], COMMIT[0] with the arm bit, SWEEP, SWEEP_COMMIT arm, MG_TARGET, **OWNER[0] = 0**, GO_ALL.
   - Brief §2.4: a write to OWNER from port 0 or 3 disarms every armed, unfired item, even when the value is unchanged. The ROM is port 3, so its OWNER write would disarm block 0 and the sweep word, and its GO_ALL would fire nothing. The test origin, the only source of the first sound (Ch.5 §5.8), would not play.
   - **Chosen:** the ROM writes OWNER **first**, before the slots: owners, then stage, arm, GO. That is the order of Ch.5 §5.4–§5.5; §5.8 lists the ROM's content without an order. The 22 writes and their values are unchanged. GO_ALL stays the last write, so its EXEC clock and everything after it are unchanged. `gen_switch_rom.py` RH002; the four ROM images (`wpms_rom_origin_{1008,2048}.{hex,mif}`) are regenerated.
   - **Side effect, by design:** a KEY[1] or TEST_ORIGIN replay now disarms the host's armed, unfired items before it stages block 0. Today those items were fired by the ROM's GO_ALL, and an armed block 0 refused the ROM's writes. Question Q4 (§6).
2. **D2 — the bench's EW6 case is now refused at GO time.**
   - `cosim_board.py` case `ew6` (Phase 6 capture C4) writes LE0 = −1 into block 0, which the sweep lists, and GOs. With the LE0 shadow that GO is refused with 0x16: that is the purpose of 7b. The Formation's EW6 is therefore no longer reached, and E8 cannot be bit-identical for this one case.
   - **Expected now (E8):** the GO refused, code 0x16, block 0, port 0; GO_SEQ unchanged; no error flag; the test origin plays on, every sample as the model. The case's checks are changed to this; every other case of the bench stays as today.
   - The Formation's EW6 stays as the backstop. Through the switch it is now reached only from the reset edge of D6. An injected image (the C5 path) can also reach it.
3. **D3 — two of today's switch cases contain refused GOs.**
   - `cosim_switch.py` case `reject` re-stages block 2 after each refused GO; that relies on the old disarm. Case `random` writes N, P and OWNER at random, so some GOs are refused and some OWNER writes fall between an arm and its GO.
   - E1's "today's traffic (all valid GOs)" therefore means the cases with no refusal: `origin`, `music`, `timing`, `bridge`, `evidence`, at both budgets.
   - `reject` is rewritten to the new rule, with an OWNER write after each refusal. `random` keeps its generator and seeds 1–4, so its stimulus is today's, but its outcomes now follow the new rule. It is checked against the model in every clock (E6), not against today's run.
4. **D4 — codes where the brief is silent.**
   - **TEST_ORIGIN written from port 3.** Refused today ("the ROM cannot restart itself"); code **0x04**.
   - **Slot +0xD or +0xE of a frozen block.** **0x04**: the address is checked before the freeze.
   - **A GO with bits [1:0] = 00** is no GO. It is accepted and fires nothing, as today.
   - **OWNER.** A write is accepted from ports 0 and 3, the only ports built (0x03 is never produced).
5. **D5 — a refused go-now, and the OWNER write.**
   - **"Its own item stays armed".** For COMMIT[b] with bit 31, the write's mask is staged and the block armed, exactly as COMMIT with bit 30 would do: the mask goes to the Formation with its flag 0, and the arming port is noted. For SWEEP_COMMIT with bit 31, the sweep item is armed.
   - **OWNER.** One word holds all nine owner fields, so every OWNER write writes every field. It therefore disarms **every** armed, unfired item, whichever port armed it. Fired items are already handed over and are not touched.
6. **D6 — the LE0 shadow after a reset.**
   - The brief: every bit 0 after reset. The switch's inbox copy (a RAM) is not cleared by a reset, so a block staged with LE0 < 0 before a reset and fired after it, without LE0 being written again, passes the switch with LE0 < 0. The Formation's EW6 catches it.
   - For N the switch counts "unknown" after a reset and refuses (0x12). LE0 has no such state; the brief's choice is kept and stated.

## 1. Expected / 期待値

Written before any change to `hw/`. Evidence class RTL-SIM (Icarus Verilog 12.0) unless marked.

**LAST_REJECT encoding used below:** `code | detail << 8 | port << 12 | module << 14 | block << 18`. For example, 0x15/3 from port 0 is 0x0000_0315, and 0x16 on block 4 is 0x0010_0016.

### E1 — today's traffic, all GOs valid

`cosim_switch.py` cases `origin`, `music`, `timing`, `bridge` at 50 and 100 MHz, and `evidence` at 50 MHz, plus `origin` with the test ROM image (`--rom-extra`).

| Quantity | Expected |
|---|---|
| Pass/fail | PASS, as today |
| Every hand-over (clock, items, GO_SEQ carried), every apply step, APPLIED_SEQ, APPLIED_SAMPLE, REJECT[0/3], every bundle latched, every output sample | **identical to today's run**, event for event (the bench's `res.txt` compared with the baseline's) |
| Port-0 answers | identical to today's |
| Port 3 | the same 22 writes and answers in the new order (D1); its staging writes reach the Formation one ROM transaction later than today; the GO_ALL's EXEC clock unchanged |
| LAST_REJECT | 0 throughout, except with `--rom-extra`: the ROM's TEST_ORIGIN refused, **0x0000_3004** (code 0x04, port 3), REJECT[3] = 1 |

### E2 — directed negative set (new case `codes`, both budgets)

Blocks 1–4 are staged by the host. Block 0 is the test origin; it fills NMAX alone at 50 MHz. Each refused GO is followed by the same checks:
- LAST_REJECT read equals the value below;
- REJECT[0] has risen by exactly one;
- GO_SEQ is unchanged;
- no hand-over is presented (no write to inbox port 0x9F at that EXEC);
- COMMIT / SWEEP_COMMIT of the GO's items read armed;
- a write to one of them is refused with **0x0000_0002**;
- a same-value OWNER write then disarms them (read back unarmed), and LAST_REJECT is cleared with a write of 0xFFFF_FFFF.

The values are hand-written, not taken from the model.

| # | Situation | Expected LAST_REJECT |
|---|---|---|
| a | SWEEP P = 9 | 0x0000_0315 (0x15/3) |
| b | sweep [1, 2, 1], blocks 1 and 2 valid | 0x0004_0115 (0x15/1, block 1: the first repeated entry, q = 2) |
| c | sweep [1, 3], block 3's N never written | 0x000C_0012 (0x12, block 3) |
| d | block 2's N = 31, then NMAX + 1, then 0x8000_0020 (each: sweep [1, 2]) | 0x0008_0012 each |
| e | N of blocks 1 and 2 = NMAX/2 + 16 each, sweep [1, 2] | 0x0000_0215 (0x15/2) |
| f | LE0 = −1 in block 4, fired while unlisted; then sweep [4] | first GO **accepted**; second refused **0x0010_0016** (0x16, block 4) |
| g | precedence: P = 9 and a repeat | 0x0000_0315 |
| h | precedence: a repeat and an unknown N (sweep [3, 3], block 3 unknown) | 0x000C_0115 (0x15/1 before 0x12) |
| i | precedence: an invalid N and ΣN > NMAX | 0x12 (the invalid block) |
| j | precedence: ΣN > NMAX and LE0 < 0 | 0x0000_0215 |
| k | precedence: an invalid N and LE0 < 0 | 0x12 |
| l | the lowest q: sweep [2, 5, 6], blocks 5 and 6 unknown | 0x0014_0012 (block 5) |
| m | a refused go-now of a block: COMMIT[2] bit 31 with N invalid while the sweep in effect lists 2 | 0x0008_0012; COMMIT[2] then reads armed with the written mask; a write to block 2 → 0x0000_0002 |
| n | a refused go-now of the sweep word: SWEEP_COMMIT bit 31 with P = 9 staged | 0x0000_0315; SWEEP_COMMIT reads armed |
| o | write to a frozen slot (block 1 armed) | 0x0000_0002 |
| p | 0x04: writes to GO_SEQ (0x009), to unmapped 0x100, to slot 0x20D | 0x0000_0004 each; nothing else changes |
| q | LAST_REJECT W1C: write 0x0000_00FF over 0x0010_0016 | reads 0x0010_0000; a write to 0x038 is never refused (REJECT[0] unchanged) |
| r | CONFIG | 0x2003_F081 at 50 MHz (N_MIN 32 in [31:24], NMAX 1,008, 8 blocks, M = 1); 0x2008_0081 at 100 MHz |
| s | after (f): OWNER disarm, LE0 = 0 written, COMMIT[4] bit 5 armed, sweep [4] armed, GO | accepted; GO_SEQ + 1; block 4 plays |

The case ends with legal GOs, and every bundle and sample is compared with the Reference and `l1_model`, as every case is. Nothing refused may reach the page.

### E3 — the LE0 shadow

Covered by E2 f and s. In words:
- LE0 < 0 written and fired on an **unlisted** block is accepted;
- the later GO listing it is refused with 0x16 and that block;
- after an OWNER disarm, LE0 is rewritten ≥ 0 and fired together with the listing: accepted.

### E4 — the OWNER disarm

Covered by E2 after each refusal. In words:
- a same-value OWNER write disarms exactly the armed, unfired items;
- the staged values are kept: INBOX, RTOUT and the COMMIT mask read as before;
- a re-arm and GO then succeeds.

Also, a fired but not yet applied item is **not** disarmed. Case `codes` writes OWNER between a GO and its apply step; the item is applied as usual.

### E5 — 0x04

E2 p, and the ROM image of E1 (port 3).

### E6 — model against RTL, random traffic with invalid GOs

| Run | Expected |
|---|---|
| `random`, seeds 1–3 at 50 MHz and seed 4 at 100 MHz (today's generator) | PASS: every answer, every inbox write and every sample equal to the model's |
| `random7b` (new): the same generator, plus LE0 < 0 in a quarter of the LE0 writes, more OWNER writes and reads of 0x038; **≥ 20,000 transactions**, seed recorded, 50 MHz | PASS. Refusals of every data code (0x12, 0x15/1, 0x15/2, 0x15/3, 0x16), 0x02 and 0x04 all occur; the run reports their counts |

### E7 — mutants

`cosim_switch_mutants.py`: today's W1–W23 stay. A mutant whose text moves with RH004 is restated with the same defect. W16, today "a refused GO leaves its items armed", is now the rule; it is replaced by its inverse. New mutants:

| Id | Defect | Caught by |
|---|---|---|
| W24 | the LE0 check dropped | `codes` |
| W25 | two codes swapped (0x12 ↔ 0x16) | `codes` |
| W26 | the precedence broken (ΣN before 0x12) | `codes` |
| W27 | a refused GO counted in GO_SEQ | `codes` |
| W28 | disarm on refusal (the old behaviour; replaces W16) | `codes` |
| W29 | an OWNER write without the disarm | `codes` |
| W30 | the block field from the highest q, not the lowest | `codes` |
| W31 | LAST_REJECT written, not cleared, by a write (no W1C) | `codes` |
| W32 | a refused go-now not armed | `codes` |
| W33 | CONFIG without N_MIN | `origin` |

Expected: **every mutant killed**, none stale.

### E8 — the board bench, `cosim_board.py`, both budgets

| Case | Expected |
|---|---|
| origin, first_go, full8, ew2, ew3, ew4, ew5, pcm | **as today**: every measured value and the JSON's observed section identical to the baseline run of 2026-12-17, made on main 411ec90 before any change |
| ew6 | **changed (D2):** the GO refused, code 0x16, block 0; GO_SEQ unchanged; no error flag; the origin plays on, every sample as the model |

### E9 — the GUI

| Check | Expected |
|---|---|
| `test_gui_bridge.py` | PASS, 9/9 mutants |
| `check_host_tcl.py` | PASS |
| replay of `board_gui.json` (the step log `wpms_gui_20261015_195411.json.gz`, 2026-10-15) | PASS, the same numbers: 2,808 GOs, 0 refused, 2,809 / 2,809 APPLY, 9,571 / 9,571 samples |

### E10 — the Lab

`test_lab.py --v2`: PASS. Replay of `v_l2_lab.json`: PASS, 0 refused, 533 / 533 samples.

### E11 — Quartus, 50 MHz revision (the architect's compile)

- Timing met at all corners; SYS_DUTY as today.
- The switch's ALMs reported with the delta: expected **tens of ALMs**. The new state is 8 + 8 FF of LE0 shadow, 21 FF of LAST_REJECT, and the code selection.
- Before the board: the yowasp-yosys ESTIMATE of `wpms_switch` before and after.
- Fit risk: the GO check was the switch's longest path (SD-22). If timing tightens, the LE0 lookup is registered as RH003 did for N; the check's meaning is not changed to make timing.

## 2. Results / 結果

Evidence: `rtl_sim/2026-12-17_phase7b_switch/` (`observation.md`, `logs/`, `board/`, `baseline/`, `e1_compare.py`). The baseline is the same set run on main 411ec90 before any change, in the same container (Icarus 12.0). Its logs are in `baseline/`.

| # | Check | Expected (§1) | Result |
|---|---|---|---|
| E1 | today's traffic: `origin`, `music`, `timing`, `bridge` at 50 and 100 MHz, `evidence`, `origin --rom-extra` | identical to today's run | **identical, event for event**: 10/10 runs, every event of `res.txt` (transactions on both ports, inbox writes, hand-overs, apply steps, strobes, knobs, bundles, samples). The one exception is the CONFIG word, which now carries N_MIN (§5 item 3). PASS in every run. `logs/e1_compare.txt` |
| E2 | `codes`, both budgets: every code, each precedence pair, the lowest q, refused go-nows, 0x02, 0x04, W1C, CONFIG | the hand-written values of §1 | **564/564 expectations met** at 50 and at 100 MHz. Refusals 0x02 ×17, 0x04 ×3, 0x12 ×8, 0x15/1 ×2, 0x15/2 ×2, 0x15/3 ×3, 0x16 ×1. 974/974 answers equal to the model; the sound equal (48/48 and 43/43 samples) |
| E3 | the LE0 shadow | (f), (s) | met (part of E2): LE0 < 0 fired on an unlisted block is accepted; the GO listing it is refused with 0x0010_0016; after the OWNER disarm and LE0 = 0, accepted and played |
| E4 | the OWNER disarm | after each refusal; a fired item untouched | met (part of E2): after every refusal the items read unarmed, the masks and INBOX values kept, and a re-arm and GO accepted. An OWNER write between a GO and its apply step leaves the fired block to be applied (APPLIED_SEQ = GO_SEQ) |
| E5 | 0x04 | E2 p; port 3 | met: 0x0000_0004 for GO_SEQ, 0x100 and 0x20D. `rom7b`: the ROM's TEST_ORIGIN reads 0x0000_3004 (port 3), REJECT[3] = 1, 4/4 |
| E6 | model against RTL, random traffic with invalid GOs | `random` seeds 1–4 PASS; `random7b` ≥ 20,000 transactions, every code | `random` 1–3 at 50 MHz and 4 at 100 MHz: **PASS**; seed 1 has 3,589 transactions and 644 refusals. **`random7b`, seed 7, 50 MHz: 21,653 transactions, 3,953 refused, all 21,653 answers equal to the model's**. Every code occurs: 0x02 ×2,834, 0x04 ×411, 0x12 ×601, 0x15/1 ×35, 0x15/2 ×35, 0x15/3 ×30, 0x16 ×7. 6,412 inbox writes equal; 1,783 / 1,783 samples equal |
| E7 | mutants | every one killed | **33/33 killed**: W1–W23 (W3 restated, W16 replaced by W28) and W24–W34. W2 now runs on the new case `goall7b` (§5 item 6). `logs/cosim_switch_mutants.log` |
| E8 | `cosim_board.py`, both budgets | as today; ew6 refused (D2) | **PASS, 18 runs**. The JSON observed sections and expected captures of origin, first_go, full8, ew2–ew5 and pcm are **identical to the baseline** at both budgets. **ew6**: the GO refused, LAST_REJECT 0x16; GO_SEQ stays 1; no error; bundles 63/63 and banks 64/64 equal to the model (the origin playing on); C4's trigger never fires. `logs/e8_compare.txt`, `board/ew6_*.json` |
| E9 | the GUI | 9/9; PASS; 2,808 GOs, 0 refused, 9,571 / 9,571 | `test_gui_bridge.py` **PASS, 9/9**; `check_host_tcl.py` **PASS**; replay of `wpms_gui_20261015_195411.json.gz`: **PASS, the numbers of 2026-10-15**: 2,808 GOs, 0 refused, 2,809 / 2,809 APPLY, 36,178 transactions equal to the model, 9,571 / 9,571 samples; the report is identical to the baseline's, run time aside |
| E10 | the Lab | PASS; 0 refused, 533 / 533 | `test_lab.py --v2` **PASS**; replay of `v_l2_lab.json` **PASS**: 4,351 transactions, 0 refused, 533 / 533 samples |
| E11 | Quartus, 50 MHz | timing met; tens of ALMs | **met** (the architect's compile of main 8c62a83, 2026-12-18, SignalTap in; STA + Fitter). Every clock meets at every corner, TNS 0; clk_sys **+0.425 ns** setup (Slow 0 °C), +0.054 ns hold, MPW +4.540 ns as before (SYS_DUTY unchanged). Against the like-for-like SignalTap build of 2026-10-04 (RH003): −0.132 ns of setup slack; no path list in the report. `wpms_switch` **1,697.0 ALMs, +37.3** against the third fit (1,659.7); +71 ALUTs, +17 registers, M10K unchanged. The Yosys ESTIMATE was 2,794 → 3,016 6-LUTs, 1,275 → 1,312 FF. `quartus/2026-12-18_DE10_Nano_wpms_7b/` |

Also run:
- `board7b`, the board check's own transactions: 20/20 expectations at both budgets, the sound unchanged.
- `goall7b`: a host GO_ALL or GO swept across the ROM's play; 675/675.
- `reject`, rewritten to the new rule: PASS at both budgets.
- `gen_switch_rom.py --check`: identical (the ROM is unchanged).
- `make_quartus_project.py --check --mutants`: PASS, 7/7; the new Tcl is copied into `build/quartus/host/`.
- `iverilog -Wall`: nothing from `hw/switch`.

## 3. What changed / 変更内容

**`hw/switch/wpms_switch.v` RH004** (the header's REFUSALS and CHOICES rewritten):
- **The LE0 shadow.** `le0n_st[7:0]` holds the staged sign of INBOX[b][+0x5], written with the slot. `le0n_fu[7:0]` holds the sign once every fired item has landed. Both are kept exactly like the N shadow:
  - a GO that fires block b with COMMIT bit 5 lands the staged sign (`go_land5`, like `go_land` for bit 0); a go-now uses its own bit 5;
  - both are 0 after reset.
- **The check, split per entry.** The loop of RH002/RH003 is kept. Beside it, per entry q < P, three flags: a repeat of an earlier entry, N not valid, LE0 < 0.
  - `go_bad` = the old check (unchanged), or any listed LE0 < 0.
  - The code is chosen in the order 0x15/3 → 0x15/1 → 0x12 → 0x15/2 → 0x16, with the block of the lowest flagged q. It feeds only LAST_REJECT, not the path into the fire.
- **LAST_REJECT** (0x038, 21 bits, R/W1C): set with every refusal (code, detail, port, module 0, block); cleared bit by bit by a write, which is never refused. REJECT[p] counts as before.
- **A refused GO** applies nothing, is not counted in GO_SEQ, and **leaves its items armed**.
  - A refused go-now of a block stages its mask and arms the block, as COMMIT bit 30 would.
  - A refused go-now of the sweep word arms it.
- **OWNER** (0x020): a write disarms every armed, unfired item **but those port 3 armed** (§5 D1′, SD-20).
- **CONFIG[31:24] = N_MIN** (0x20). VERSION unchanged (0x0001_0000).
- **Codes** at every refusal site: 0x02 frozen; 0x04 read-only, reserved or unmapped, slot +0xD/+0xE, TEST_ORIGIN from port 3; the GO check's code.

**Tools:**
- `switch_model.py` RH002 — the same rules, written from the brief and §0, not from the RTL.
- `cosim_switch.py` RH002:
  - case `reject` follows the new rule;
  - new case `codes` (E2–E5, with hand-written expectations), `rom7b` (port 3's 0x04), `board7b` (the transactions of the board check, §4) and `random7b` (E6);
  - every run reports its refusals by code.
- `cosim_switch_mutants.py` RH004 — W3 restated; W16 gives way to W28; W24–W34 added.
- `cosim_board.py` RH002 — case `ew6` expects the GO-time refusal (D2).
- `run_phase5.sh` RH002 — runs the new cases.
- New: `hw/tools/host/wpms_phase7b_check.tcl`, the board check of §4.

**Not changed:**
- the Formation, the L1, the Core, the sequencer;
- the ROM's list and its images (§5 D1′);
- the host tools `gui/` and `lab/`, and `wpms_issp_host.tcl`.

## 4. Board check (the architect, about 5 minutes) / 実機確認

On the new 50 MHz image, right after programming:

1. **The test origin** plays as before.
2. **Run the check script.** From `build/quartus`:
   ```
   quartus_stp -t host/wpms_phase7b_check.tcl > check_7b.log
   ```
   Rerun `make_quartus_project.py` first, or copy `hw/tools/host/wpms_phase7b_check.tcl` into `build/quartus/host/`. The script:
   - reads CONFIG (expected `2003F081`: N_MIN 32);
   - stages SWEEP with P = 9, arms it and GOs. Expected: LAST_REJECT `00000315` (code 0x15, detail 3, port 0), REJECT[0] + 1, GO_SEQ + 0, SWEEP_COMMIT armed;
   - writes OWNER with its own value. SWEEP_COMMIT then reads `00000000` (disarmed);
   - puts the staged sweep word back, and clears LAST_REJECT and REJECT[0] with 0xFFFF_FFFF.

   Every line it prints ends in `ok`. **The sound does not change.**
3. **The GUI** opened briefly: REJECT[0] shows "+0 since connect".

The same transactions run in RTL-SIM as case `board7b`: 20/20 expectations, the sound unchanged, at both budgets (§2).

**Result (the architect, 2026-12-18): passed, 9/9 `ok`.** On the image of the fit of §2 E11, after the architect heard the test origin's Dirichlet kernel as normal. CONFIG `2003F081`; the GO refused (the write answered REFUSED); LAST_REJECT `00000315`; REJECT[0] 0 → 1; GO_SEQ 3 → 3; SWEEP_COMMIT `40000000`, then `00000000` after the same-value OWNER write; everything cleared; SWEEP_ACTIVE `00000001` throughout. 7 writes and 13 reads, as in `board7b`. Step 3 (the GUI) was not reported. Evidence: `board/2026-12-18_phase7b_check/` (`check_7b.log`, `observation.md`). The console's one `TBBmalloc: …` line is an information message of Quartus's TBB memory allocator on Windows, not an error.

**結果（2026-12-18）：合格、9/9 ok。**

**和文.** 新しい 50 MHz イメージを書き込んだら、次の順に確認してほしい（約 5 分）。
- 試験原点が鳴ることを確かめる。
- `host/wpms_phase7b_check.tcl` を実行する。意図的に 1 回拒否させ（P = 9）、コード 0x15/3 を読み、OWNER で解除し、最後にすべて消す。各行が `ok` で終われば合格で、音は変わらない。
- GUI を開き、REJECT[0] が「+0 since connect」であることを見る。

## 5. Deviations / 逸脱

1. **D1′ — D1's remedy replaced, after rereading SD-20.**
   - §0 D1 chose to move OWNER to the front of the ROM's list. That was built and passed, then withdrawn before this report.
   - The discrepancy log already holds the architect's ruling on SD-20 (2026-10-01): "**a change of owner does not disarm the ROM's own items**".
   - **Realized instead:** an OWNER write disarms every armed, unfired item except those port 3 armed. The ROM's list and its four images are **unchanged** (`gen_switch_rom.py --check`: identical).
   - Two consequences:
     - E1 holds without D1's exception: even the ROM's transactions and their inbox writes are identical to today's (§2).
     - A KEY[1] or TEST_ORIGIN replay disarms the host's armed, unfired items when its OWNER write executes. That write comes after the ROM's arms, and its GO_ALL then fires only the ROM's items. Today, GO_ALL fired the host's armed items too.
   - Mutant W34 (the ROM's items disarmed too) is caught by `origin`. §6 Q4 is reworded.
2. **The ROM's list has 21 writes, not 22** (§0 D1). 22 is the test image's, with its extra TEST_ORIGIN.
3. **E1: CONFIG differs, by design.** E1 said "port-0 answers identical to today's". The one exception is CONFIG, which now carries N_MIN in [31:24] (brief §2.3; E2 r). The comparison maps the baseline's CONFIG reads (0x0003_F081 → 0x2003_F081, 0x0008_0081 → 0x2008_0081) before comparing; nothing else differs.
4. **A wrong expectation of my own, caught by the first run.** In case `codes`, steps (i) and (k) first used block 3 as "N never written". The E4 step before them had written and fired block 3, so the switch and the model answered correctly (0x15/2 and 0x16), and my expectation was wrong. The steps use block 7 (never written) since. The §1 table names no block for (i) and (k), so it is unchanged.
5. **E11's "tens of ALMs"** cannot be checked here. The Yosys ESTIMATE for `wpms_switch` is +222 6-LUTs (2,794 → 3,016) and +37 FF (1,275 → 1,312; 16 for the LE0 shadow, 21 for LAST_REJECT). On the third fit Yosys's LUT count overstated the Fitter's ALMs by far (fit-3 observation, H7), so the Fitter's number is the one to record. *Recorded 2026-12-18:* the Fitter's delta is **+37 ALMs** (+71 ALUTs, +17 registers), inside "tens of ALMs" (§2 E11).
6. **W2 lost its bite through D1′, and got it back.**
   - W2 ("GO_ALL fires only the issuing port's items") was killed by `random`, when the ROM's GO_ALL met items the host had armed.
   - With SD-20's exception, the ROM's own OWNER write now disarms those items first, so `random` no longer reaches the defect: the first final run reported 32/33.
   - The new case `goall7b` restores it. It sweeps a host GO_ALL (and GO) across the ROM's play after 27 resets, so that some land between the ROM's arms and its GO_ALL. W2 runs on it and is killed.

## 6. Questions to carry to the customer / 顧客への質問

Not waited for.

1. **Q1.** 0x04 for writes to read-only, reserved or unmapped words: accept, or another code?
2. **Q2.** Does a same-value OWNER write count as "changing an owner", and so disarm? If not, what is the writer's way out of a refused GO while its items stay armed?
3. **Q3.** The precedence of codes when one GO fails several checks: 0x15/3 → 0x15/1 → 0x12 → 0x15/2 → 0x16. Accept?
4. **Q4 (D1′, SD-20).** An OWNER write spares the items port 3 armed, so the ROM's list works as written. A KEY[1] or TEST_ORIGIN replay, through the ROM's OWNER write, disarms the host's armed, unfired items before its GO_ALL. Is that the intended meaning of "test origin"? (§0 D1 had first proposed reordering the ROM's list; it was withdrawn under SD-20's ruling, §5.)
