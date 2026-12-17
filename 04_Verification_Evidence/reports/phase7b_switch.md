# Phase 7b-1 — GO-time data checks in the switch, on the customer's REJECT codes (W-R33) / スイッチの GO 時データ検査（顧客の REJECT コード）

*CC0 · opened 2026-12-17 by Claude Code for the architect, per `PHASE7B_BRIEF_GO_Time_Checks_2026-12-16.md` (the amanuensis, 2026-12-16). Build: the 50 MHz revision, NMAX 1,008 (the architect, 2026-12-17: "従来の50MHz、NMAX1008版に対して"). Normative: Register W v0.9.1 (W-R32, W-R33, W-R34); the customer's reply of 2026-12-15 §2.1; customer Ch.5 (`FPGA_Spectrum_Engine_OpenPrompt` @ 891fce6) §5.4–§5.6; Register Map v0.4 §7.*

*State: **expected written (§0, §1); no RTL changed yet.** §0 and §1 are committed before any change to `hw/` and are left as written; deviations found later go to §5.*

*状態：**期待値を記入（§0、§1）。RTL は未変更。** §0 と §1 は `hw/` を変える前にコミットし、そのまま残す。後で見つかった逸脱は §5 に書く。*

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

*(after the change)*

## 3. What changed / 変更内容

*(after the change)*

## 4. Board check (the architect, about 5 minutes) / 実機確認

*(after the change)*

## 5. Deviations / 逸脱

*(after the change)*

## 6. Questions to carry to the customer / 顧客への質問

Not waited for.

1. **Q1.** 0x04 for writes to read-only, reserved or unmapped words: accept, or another code?
2. **Q2.** Does a same-value OWNER write count as "changing an owner", and so disarm? If not, what is the writer's way out of a refused GO while its items stay armed?
3. **Q3.** The precedence of codes when one GO fails several checks: 0x15/3 → 0x15/1 → 0x12 → 0x15/2 → 0x16. Accept?
4. **Q4 (D1).** The ROM's list now writes OWNER before it stages and arms block 0, so that its own OWNER write does not disarm what it armed. A KEY[1] replay therefore disarms the host's armed, unfired items. Is that the intended meaning of "test origin"?
