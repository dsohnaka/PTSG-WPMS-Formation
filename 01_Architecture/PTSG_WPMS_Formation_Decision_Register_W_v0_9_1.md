# PTSG-WPMS-Formation — Decision Register W
# PTSG-WPMS-Formation — 決定台帳 W

*v0.9.1 · WPMS-Formation amanuensis · 2026-12-16 · CC0 · Layer 1. (v0.9 of 2026-12-14 with errata and the customer's reply of 2026-12-15.)*
*Status: **charter and harvest.** The group's charter (§0.5) and the Harvest Ledger (§11) enter the Register; rulings through 2026-12-14 recorded; the L2 Formation is complete as the **50 MHz reference implementation**. Companion documents unchanged: Register Map v0.4, Deliverable 2 v0.2, Deliverable 3 v0.2; Verification Scenario V-K v0.1; Layer 2 traces 2026-09-27 and 2026-12-14.*

*v0.9 · 職掌と収穫の版。本グループの職掌（§0.5）と知見収穫台帳（§11）を台帳に入れ、2026-12-14 までの裁定を記帳する。L2 Formation は 50 MHz のリファレンス実装として完成。*

---

## Changelog v0.9 → v0.9.1 (errata, 2026-12-16)

- **M and NMAX.** v0.9 wrote "M = 2,048" for the rotors (bins) per module. In the customer's Layer 1 (Ch.5) **M is the number of modules**; rotors per module per sweep are **NMAX**. Corrected to "NMAX = 2,048" throughout, and the customer's symbol table entered in §1. The confusion was shared (the architect, 2026-12-16), and the error in this Register was the amanuensis's.
- **255.65 s, not 256 s.** v0.9 wrote Customer B's silicon check as "envelope 125 ms = 256/2,048 s; main lobe every 256 s = 1/Δf". Those were readings rounded for explanation (the architect, 2026-12-16). Customer B uses the same ROM generator (`hw/tools/gen_switch_rom.py`, which asserts OMD1 = 350 for both the 1,008 and the 2,048 image). Its Δf is therefore the test origin's 350 · Fs / 2³² = 0.0039116 Hz: main lobe **255.65 s**, envelope nulls at N = 2,048 every **124.83 ms**. No deviation from Ch.3 §3.10; no discrepancy row.
- **The customer's reply of 2026-12-15** recorded (PR-11): it accepts 100 MHz on its side, consents to the L1 changes and asks that they enter the reference L1 (H-16), asks for the class-K harvest, and defers L3 requirements while the architect consolidates L3's design philosophy by experiment. It proposes REJECT codes and a LAST_REJECT register for GO-time refusals, which become **W-R33** (open), the basis of Phase 7b.

**要旨:** M（モジュール数）と NMAX（モジュールあたり回転子数）の取り違えを訂正。256 秒／125 ms は説明用の丸めで、実現値は 255.65 秒／124.83 ms（同じ ROM 整数、逸脱なし）。顧客の返書（12-15）を記帳し、REJECT コード案を W-R33 として 7b の土台に置く。

---

## Changelog v0.8 → v0.9

- **Charter (§0.5, W-R28).** The architect's five tenets of 2026-12-14: customers will multiply; they use the profile freely; their behaviour is our feedback; we improve the profile for them; we feed improvements upstream. Corollaries C-1 … C-5: a customer's target is the customer's work; the profile improves within the ISA discipline; we deliver the specification, the reference and the means of conformance; general tools for customers are in scope; feedback passes a confidentiality filter.
- **Harvest Ledger (§11, W-R29).** A second customer, **Customer B** (a private derivative), reached Fmax 112.42 MHz and NMAX = 2,048 (rotors per module) on DE10-nano by leaving the ISA discipline at its last step. Its techniques are entered as rows H-01 … H-18, each classed K / S / U / L / T / V by destination. Finding **F-ACC** (W-R31): within the discipline the walk stopped at about 91–92 MHz, bound by the single accumulator.
- **Withdrawn: W-R18 / W-F37** (half-rate Stay) as a goal of the profile; kept on file as a customer-requestable option. PR-7 withdrawn; W-V7 closed as moot.
- **Phase 7 re-scoped (W-R32)** as harvest integration, with the GO-time data checks (7b) first: H-05 shows that a build without the ΣN lookahead has no run-time backstop until 7b exists.
- **Conformance kit (W-R30)** named as a deliverable.
- **L3 Formation**: the customer is asked for its requirements (PR-9); a general L3 Formation is offered.
- **Since v0.8, outside WPMS:** the host control GUI (L4's first face, 2026-10-15) and WPMS Lab Phase A (2026-10-19) recorded in §9; WPMS Lab is in regular use on the board, and its formal board session (B-L) is to come.
- **W-R27** (Avalon host path; ISMCE retirement in the Core's next revision) entered as open.

**要旨:** 職掌（§0.5）と収穫台帳（§11）を新設。第二顧客 Customer B の 112.42 MHz 到達から 18 行を収穫し、規律内の天井（F-ACC、約 91〜92 MHz）を知見として記帳。半速 Stay（W-R18）はプロファイルの目標から撤回。Phase 7 は「収穫の統合と 7b を先に」へ組み替え。

---

## Changelog v0.7 → v0.8

- **SILICON.** DE10-nano, Cyclone V 5CSEBA6U23I7, the 50 MHz revision (clk_sys 30 % high), third fit 2026-10-04: every clock meets (clk_sys setup +0.978 ns, TNS 0). First sound 2026-10-03; the test origin's Dirichlet kernel observed with its predicted period (255.65 s). Captures C1–C5 on 2026-10-04: **every value measured on the board equals the RTL-SIM value written before the capture** — g = 0, T_wake 2, packet floor 30, BCP 10, full-load sweep 1,023 of 1,041 clocks, 45 bundles and 12 banks equal, EW2–EW6 each once with the pipeline silent and the Core halted after.
- **Rulings 2026-09-28 … 10-04** recorded from the Layer 4 ledger (§2.1).
- **SD-01 … SD-23 absorbed** (§3, §4, §8): I is 16 bits; E8 covers SFT as well; the Condition lane's select is taken from the word before a foreground Branch; the L1 face is one clock after Stay Set, uniformly; the take-set is the set *handed over* by a GO; the dispatch form is the standard score and a data-driven gap-free R2 does not exist in the Core as built; the error strobe rides the Core's insertion port; the issue port carries no band and SSS is substituted by the sequencer.
- **SD-08 fixed**: the stray "open" table fragment of v0.7 §2.2 is gone.
- **Architect's direction of 2026-10-05** entered as proposed rows for ruling: half-rate Stay (W-F37), packet output table (W-F38), PTSG at 50 MHz with L1 at 100 MHz. **V-K (Kuramoto Mode)** rows W-F31 … W-F36 referenced for ruling (W-R20).
- Public wording: "2,048 per module" is the 100 MHz-L1 number; the first silicon plays 1,008 at 50 MHz.

**要旨:** 実機で測った数（T_wake 2、床 30、BCP 10、満載 1,023/1,041）と、09-28〜10-04 の裁定、SD-01〜SD-23 の帰結を行へ。10-05 の方針二件（半速 Stay、パケット出力表）と V-K は裁定待ちの提案行として記帳。

---

## 0. Pins / 釘付け

| Repository | Pinned at | Content relied on |
|---|---|---|
| PTSG-CPU-Formation (master) | `ad43cc2` | Layer 1 Ch.1–5; `isa_table.json` |
| PTSG-Core | `1b58ebc` (frozen `ptsg_core.v` RH030 as built; RH031 provisional applied on the profile's copy `ptsg_core_rh031p.v`) | Ch.2, Ch.3, Ch.5; CHANGES stay-value 2026-09-26; `stay_value_reference_sketch.md` |
| FPGA_Spectrum_Engine_OpenPrompt (customer) | `891fce6` | Layer 1 Ch.1–5, Appendix 5.A/5.B; oracle |
| PTSG-WPMS-Formation (this repository) | `75e5345` | Layer 3 `hw/` (incl. `hw/tools/host/`), Layer 4 reports, ledger SD-01 … SD-23 |
| Customer B (private) | not pinned publicly | techniques and measured numbers only, through the architect (C-5) |

---

## 0.5 Charter of the Formation group / フォーメーション・グループの職掌

### 0.5.1 The five tenets / 五つの認識（architect, 2026-12-14）

1. **Customers will multiply.** / 顧客は増えていく。
2. **Customers use the profile freely** — including deriving from it, specializing it and leaving its discipline. / 顧客は自由に利用する（派生・専用化・規律からの逸脱を含む）。
3. **Customer behaviour is our feedback.** / 顧客の行動をフィードバックとする。
4. **We improve the profile so that customers can use it more easily.** / 顧客が利用しやすいように改良を加えていく。
5. **We feed improvements upstream.** / 改良を上流にフィードバックする。

The group's position therefore shifts from building one machine toward **developing PTSG** through its customers.
すなわち本グループの位置づけは、一台の機械を作る仕事から、顧客を通じて **PTSG を発展させる** 仕事へと重心が移る。

### 0.5.2 Corollaries / 帰結

- **C-1 — A customer's target is the customer's work.** A performance target set by one customer (for example 100 MHz or 200 MHz) is reached by that customer. The Formation group does not adopt such a target as a goal of the profile. It studies how the customer reached it and harvests what generalizes (§11).
  **顧客の目標は顧客の仕事。** 個別顧客の性能目標（100 MHz、200 MHz など）はその顧客の努力で達成される。本グループはそれをプロファイルの目標にはせず、達成の技法を参照して一般化できるものを収穫する（§11）。
- **C-2 — The profile improves within the ISA discipline.** Harvested techniques enter the L2 Formation only if every program valid under the profile (or under a declared subset, W-R26) still runs unchanged. Specialization to one program is a customer's act, not the profile's.
  **プロファイルは ISA 規律の中で改良する。** 収穫した技法が L2 Formation に入るのは、プロファイル（または宣言されたサブセット、W-R26）で正当な全プログラムが無変更で走り続ける場合に限る。特定プログラムへの専用化は顧客の行為であり、プロファイルの行為ではない。
- **C-3 — What we deliver is the specification, the reference implementation and the means of conformance.** The specification is the ISA and this Register. The reference implementation is the programmable build. The means of conformance are the oracles, the side-by-side equivalence benches and the expected values. Customer B could leave the discipline safely because the last of these existed. As customers multiply, this means of conformance becomes the group's most valuable output.
  **成果物は「仕様・リファレンス実装・適合の手段」。** 仕様は ISA と本台帳、リファレンス実装はプログラマブル版、適合の手段はオラクル・旧新併置の等価性ベンチ・期待値。Customer B が規律から安全に離れられたのは、最後の「適合の手段」があったからである。顧客が増えるほど、これが本グループの最も価値ある出力になる。
- **C-4 — Tools for customers are within scope.** If the harvested knowledge makes a *general* tool possible (for example, a generator that hardens a validated score into a fixed FSM, with its equivalence bench), building that tool for customers is Formation work. A hand-made specialization by one customer is not.
  **顧客向けの道具は職掌の内。** 収穫した知見で汎用の道具（検証済みスコアを固定 FSM に焼き込む生成器と、その等価性ベンチなど）が作れるなら、それを顧客向けに開発するのは本グループの仕事である。一顧客の手作業による専用化はそうではない。
- **C-5 — Feedback passes a confidentiality filter.** Upstream and public records carry techniques and numbers, never a customer's product content. Customers are named by letter unless they publish themselves.
  **フィードバックは機密の濾過を通す。** 上流・公開記録に載せるのは技法と数値だけで、顧客の製品内容は載せない。顧客は自ら公開していない限り記号で呼ぶ。

### 0.5.3 Customers as of v0.9 / v0.9 時点の顧客

| Customer | Relation | Build in use | Notes |
|---|---|---|---|
| **A** — FPGA Spectrum Engine (L1 owner, public) | first customer; owns L1 | programmable reference build, 50 MHz | owns the L1 changes harvested as lateral items (§11, class L) |
| **B** — private derivative | second customer; consumes L2 by derivation | hardened, score-specialized FSM build, Fmax 112.42 MHz (Slow 85C), NMAX = 2,048 on silicon | origin of the harvest in §11 |


---

## 1. Conventions / 記帳規約

As v0.7. Added in v0.8: **SD-** = a Layer 4 discrepancy row (`04_Verification_Evidence/reports/discrepancies.md`); **evidence class** ORACLE / RTL-SIM / STA / SILICON on every number. Added in v0.9: **H-** = a Harvest Ledger row (§11); a number measured by a customer on its own build carries its class with **(Customer B)** appended.

Symbols, as in the customer's Layer 1 (entered in v0.9.1) / 記号（顧客の第 1 層に合わせる）:

| Symbol | Meaning |
|---|---|
| **M** | modules in a build (generate parameter); Compact / Standard / Extended = M of 2 / 5 / 10 |
| **NMAX** | rotors (bins) per module per sweep; 1,008 at 50 MHz, 2,048 at 100 MHz-class |
| **N** | length of one packet, N_MIN ≤ N ≤ NMAX |
| **rotors** | M × NMAX for a build (10,240 = 5 × 2,048) |

---

## 2. Rulings / 裁定

### 2.1 Ruled (cumulative; 2026-09-28 onward from the Layer 4 ledger) / 裁定済み

| ID / SD | Ruling | Date |
|---|---|---|
| W-R0 … W-R17 | as v0.7 | 09-01 … 09-27 |
| — | 50 MHz if 100 MHz is at all difficult; no pipelining of long paths before correct operation | 09-28 |
| SD-06 | the Formation's error strobe uses the Core's insertion port (`insert_req` → TRAP: a foreground Prog End halts, C3-F24) | 09-28 |
| SD-13 | E8 reading (a): ADD/SUB wrap; MUL, MAC **and SFT** keep the master's never-lost rule | 09-28 |
| SD-14 | lane select (a): the Condition lane's CSEL is carried by the word **before** a foreground Branch | 09-28 |
| — | NMAX = **1,008** at 50 MHz (T_min 1,041/1,042) | 09-29 |
| SD-04/05 | the **dispatch form** (R1-D) is the standard score; no INT-R1 request to the Core for now; LoopVal stays on the indirect-read bus | 09-29 |
| SD-15 | the Formation withdraws `insert_req` in the clock `insert_ack` is high; bug report to the Core's office | 09-29 |
| SD-16 | the published L1 sine realization is the official specification (customer note prepared) | 09-30 |
| SD-17 | (a): the 50 MHz ROM image's test origin has N = 1,008 | 09-30 |
| SD-19 | host path = **ISSP over JTAG** carrying port-0 transactions; overrides customer C5-D8 here (customer note prepared) | 09-30 / 10-01 |
| SD-20 | port 3 (the ROM) is exempt from ownership for its own list | 10-01 |
| SD-21 | Formation RH004: a GO hands its whole set over in one clock; the take-set is the handed-over set | 10-01 |
| SD-22 | SD-22 step 1 then step 2 (write-back clock for Accm/Temp/store, E8 decided next clock) — the 09-28 no-pipelining rule lifted for step 2 | 10-03 |
| SD-23 | clk_sys 30 % high in the 50 MHz revision (imem half-cycle read gets 14 ns); no SDC relaxation | 10-04 |
| W-R23 … W-R26 | in principle (architect's direction): checks at the earliest time they can be made; what belongs to the sample moves to L3 (L3 Formation named as the strobe/GO time domain); memories in memory (inbox as RAM under R-BCP); ISA subsets per build. Phase 7 = L2 resource reduction; Kuramoto Mode postponed. Detailed rows close with Phase 7 as re-scoped (W-R32) | 10-06 |
| — | the host control GUI is **outside WPMS** (L4's first face); built on ISSP, coalescing law (latest value wins; the next GO only after APPLIED_SEQ) | 10-14 |
| — | WPMS Lab on the GUI's controller through one seam (`wpms_ctl.py` RH003) | 10-19 |
| **W-R28** | **Charter** §0.5 adopted (five tenets; C-1 … C-5) | 12-14 |
| **W-R29** | **Harvest Ledger** §11 adopted: classes K/S/U/L/T/V; rows H-01 … H-18 with their dispositions | 12-14 |
| **W-R30** | the **conformance kit** (side-by-side equivalence benches, oracles, expected values) is a named deliverable | 12-14 |
| **W-R31** | **F-ACC** entered as knowledge of the profile's performance envelope (scope as measured); no ISA change proposed by this group | 12-14 |
| **W-R18** | **withdrawn** as a goal of the profile (half-rate Stay); W-F37 kept on file as a customer-requestable option | 12-14 |
| **W-R32** | Phase 7 re-scoped as **harvest integration**, with the GO-time data checks (7b) first | 12-14 |

### 2.2 Open / 裁定待ち

| ID | Question | Amanuensis's proposal |
|---|---|---|
| **W-R19** | **Packet output table** (W-F38): per-packet sums → shallow FIFO → 2-bank table (1 write, 5 read ports by replication), readable by every L2 Formation as a source region; **delay two samples, uniform**; unplayed packets read 0 with a not-played bit | adopt; the only page swap that is correct, because every entry is rewritten every sample |
| **W-R20** | **V-K rows** W-F31 … W-F36 (Kuramoto Mode, separate document) | adopt as a verification scenario on the **programmable** reference; per-packet K through W-F38. Placement of the coupling (L2 program or L3 mechanism) asked of the customer (PR-9, L3-6) |
| **W-R21** | SD-02: does C3-F23 (FG-Global exclusion) cover external modes? | Core-office item; until then E1 for external Globals is validator-only, like E2 |
| **W-R22** | SD-07: Map's quartet width for I | 16 bits (Core `LOOP_W`), read zero-extended — absorbed in Map v0.4 §1 pending the ruling |
| **W-R33** | GO-time refusals (Phase 7b) take the customer's codes (reply 12-15 §2.1): 0x01–0x03 access; **0x12** EW2 (N ∉ [N_MIN, NMAX]); **0x15** EW5 (detail 1 repeated block, 2 ΣN > NMAX, 3 P > 8); **0x16** EW6 (LE0 < 0). A refused GO applies nothing and is not counted in GO_SEQ. LAST_REJECT at 0x038 (R / W1C: code, detail, port, module, block); CONFIG [31:24] N_MIN. Whether a refused GO's items stay armed: provisionally **yes**, to be settled with the L3 requirements | adopt as the basis of 7b; the Map change (0x038, CONFIG) enters Map v0.5 with 7b |
| **W-R27** | Host path: JTAG-to-Avalon (system console) beside ISSP; ISMCE retired in the Core's next revision (single-edge prefetch; `.mif` initialization kept; load protocol reset-hold → write → read-back → release) | adopt when the Core's next revision is issued; the coalescing law carries over unchanged |

---

## 3. The register proper / 台帳本体

Status: **F** Fixed · **P** Proposed · **T** Tracking · **R** Resolved. Rows unchanged since v0.7 are listed by ID only.

### 3.1 Master decisions and ties

| W-ID | Master ID | Disposition | Status | As built (SD) |
|---|---|---|---|---|
| W-F1, W-F2, W-F3, W-F5, W-F6, W-F7, W-F8, W-F10 | — | as v0.7 | — | — |
| W-F4 | F-F5·F-F10 | INHERIT | P | **I is 16 bits** (SD-07); K = k holds on silicon (C1–C3) |
| W-F9 | F-F14 | R | R | — |
| W-T1, W-T3, W-T4, W-T5 | — | as v0.7 | — | W-T3 kept: the dispatch form uses only BG computed dispatch (WJV) |
| W-T2 | F-T1 | R — N_MIN = 32 | R | **floor 30 measured** (RTL-SIM and SILICON): a windowed Stay needs one S_WAIT clock (SD-12); 2 clocks of margin remain |

### 3.2 Treaty, common law, memory law

| W-ID | Master ID | Disposition | Status | As built (SD) |
|---|---|---|---|---|
| W-F11 | IF-1…5; nine lanes | INHERIT | P | the Core's issue port carries **no band** (SD-01: E2 validator-only); an external Global in FG is not halted by the Core as built (SD-02 → W-R21); the error strobe rides the **insertion port** (SD-06); SSS is **substituted** by the sequencer's latch of the Stay Set address (SD-03) |
| W-F12 | INT-R1…R4 | TRACK | T | INT-R1 not requested (dispatch form); INT-R2 realized by insertion; INT-R4 open with the Core |
| W-F13, W-F14, W-F15 | — | as v0.7 | — | — |
| W-F16 | E1…E8 | INHERIT + profile rows | F | §4: **E8 includes SFT** (SD-13); EW2–EW6 each observed once on silicon |

### 3.3 Extensions / 拡張

| W-ID | Extension | Status | As built |
|---|---|---|---|
| W-F17 | L1 consumer interface | P (v0.2 issued) | the L1 face is **one clock after Stay Set, uniformly** (SD-11); T_wake 2 (SILICON) |
| W-F18 | Block format | P (Map v0.4) | unchanged; customer presets need bit 16 (SD-09) |
| W-F19 | Condition lanes | F 09-27 | CSEL one word before a foreground Branch (SD-14 a) |
| W-F20 | Choreography | P (v0.2 issued) | dispatch form standard (SD-04/05); R2 unavailable as built |
| W-F21 | integer formats | F | — |
| W-F22 | Stay-value path | F | `stay_value` RH031p on the Core copy; StayVal.p read at the Stay's execute clock; 0 at HK observed on every Stay (RTL-SIM 164,321 Stays) |
| W-F23 | SHV / WSH | F | — |
| W-F24 | single store, bundles, write windows | F | 45 bundles / 12 banks equal on silicon |
| W-F25 | OMIT CMT, RTW | F | — |
| W-F26 | STP | F | C4: EW6 once; glide bit-exact (Phase 4) |
| W-F27 | BCP | F | **10 clocks** full take-set (SILICON); 2 for a small one |
| W-F28 | sweep sequencer; WSV RESTRICTED | F | take-set = the set **handed over** by a GO (SD-21, RH004); SSS substitute (SD-03) |
| W-F29 | log-domain slots | F | bit-exact with the customer's oracle (Phase 4) |
| W-F30 | ADD/SUB wrap; E8 for MUL/MAC/**SFT** | F (amended by SD-13) | — |
| **W-F31 … W-F36** | **Kuramoto Mode** (V-K v0.1): rotor state memory; packet modes in RT.OUT bits 2–15; stateful and view passes; mean-field words; seeding; r² | **P → W-R20** | — |
| W-F37 | Half-rate Stay: L1 at 100 MHz under a 50 MHz L2; bit −1 under K in the consumer interface; N even, N ≥ 64; margin 2 L2 clocks at NMAX 2,048 | **withdrawn as a profile goal (W-R18, 12-14)**; on file as a customer option | — (Customer B reached a native 100 MHz domain, §11) |
| **W-F38** | **Packet output table**: per-packet sums → FIFO → 2-bank table, 1 write / 5 read; L2 source region; two-sample delay; not-played bit | **P → W-R19** (architect's direction 2026-10-05) | — |

**要旨:** 既存の Fixed 行は実機で確認済み。W-F31〜36・W-F38 は裁定待ちの提案、W-F37 はプロファイルの目標から撤回。

---

## 4. E-taxonomy as built / E 分類（as built）

| E | Cause | Detection as built |
|---|---|---|
| E1 | Formation instruction in FG | Core halts internal Globals; **external Globals are not halted** (SD-02) → validator |
| E2 | Formation instruction in Q | **validator-only** (no band on the issue port, SD-01) |
| E4 | removed rows; STA→ADRS | hardware (Phase 2) |
| E5 | ADRS outside the map | hardware |
| E8 | MUL, MAC, **SFT** overflow (ADD/SUB wrap) | hardware, decided in the next clock (SD-22 step 2); Accm restored, the next instruction squashed |
| EW2 … EW6 | as Map v0.4 §8 | hardware; **each observed once on silicon** (C4, C5): code, silence, halt after 9 / 1,005 / 1,001 / 11 / 1,000 clocks |
| — | the error strobe | insertion port → TRAP → foreground Prog End → HALT (SD-06) |

---

## 5. Value formats / 値のフォーマット

As v0.7. The L1 sine's realization (Horner in u², folded coefficients, 7 multipliers, 16 clocks, max error 2⁻²⁴) is now the customer's official specification (SD-16, ruled 2026-09-30).

---

## 6. Verification items / 検証項目

| W-V | Item | Status |
|---|---|---|
| W-V1 … W-V3 | closed | — |
| W-V4 | g = 0; T_wake ≤ 4 | **closed on silicon**: g = 0, T_wake 2 (C2) |
| W-V5 | N_MIN; BCP duration | **closed on silicon**: floor 30 (N_MIN 32 holds), BCP 10 |
| W-V6 | paused blocks freeze | customer (PR-4) |
| W-V7 | the 100 MHz L1 under a 50 MHz L2 (W-F37) | **closed as moot** (W-R18 withdrawn) |
| **W-V8** | V-K: r(K), K_c | Layer 4, on the programmable reference (after Phase 7) |
| **W-V9** | GO-time data checks (7b): a GO whose Σ N exceeds NMAX, or which breaks PR-1/PR-2, is refused completely at GO time, with the N/LE0 shadow | Layer 4 (Phase 7, first) |
| **W-V10** | harvest integration: each merged K row proved equal to the previous reference, clock by clock, by the conformance kit (W-R30) | Layer 4 (Phase 7) |

---

## 7. Customer requirements and notices / 顧客要求と通知

CR3-/CR5- dispositions as v0.7, now **demonstrated on silicon** for CR3-B1, B2, R1, T1, T2, T3, C1 (bundles equal), CR5-I1, I2, I3, S1, L1, R1.

| PR | Request / notice | State |
|---|---|---|
| PR-1 … PR-5 | as v0.7 | relayed |
| **PR-6** | V-K notice (RT.OUT bits 2–15 as mode; raw sine sums into non-audio accumulators; rotor-view vocabulary) | prepared |
| PR-7 | half-rate Stay: N even, N ≥ 64 in the 100 MHz-L1 build (W-F37) | **withdrawn** (W-R18, 12-14) |
| **PR-8** | packet output table exists; two-sample delay; not-played bit (W-F38) | pending W-R19; asked again as L3-5 |
| **PR-9** | the L2 Formation is complete as the 50 MHz reference; 100 MHz is the customer's work (C-1), with Customer B's harvest for reference; the customer is asked for **L3 requirements** (questions L3-1 … L3-8) and offered a general L3 Formation | letter of 2026-12-14 |
| **PR-10** | notice: Customer B retimed three L1 modules (bit-identical; H-16); after-the-fact consent asked | **consented** 12-15; into the reference L1 |
| **PR-11** | the customer's reply of 2026-12-15: (a) 100 MHz owned by the customer; (b) L1 changes consented; (c) class-K harvest wanted; questions of 10-06 answered (PR-4 confirmed; ISSP the reference transport of port 0; the coalescing law into Ch.5); SD-09, SD-16, SD-20, SD-21 accepted as the customer's errors; exp2 economy to be practised on the customer's side first; L3 requirements deferred while the architect consolidates L3 by experiment | received; REJECT codes → W-R33 |
| SD-09 | Appendix 5.B presets lack bit 16 (0x19E3B, 0x19FFF) | to relay |
| SD-16 | sine note | prepared (`customer_note_sd16_sin.md`) |
| SD-17 | 50 MHz test origin N = 1,008 | ruled; to relay |
| SD-19 | host path ISSP | prepared (`customer_note_sd19_host_path.md`) |
| SD-20 | ROM exempt from ownership | ruled; to relay |

---

## 8. Discrepancy shelf / 食い違い棚

| W-D | Item | State |
|---|---|---|
| W-D1 … W-D25 | as v0.7 | — |
| **W-D26** (SD-01) | Core issue port carries no band | Core office |
| **W-D27** (SD-02) | external Globals in FG not halted | Core office → W-R21 |
| **W-D28** (SD-03) | SSS / INT-R4 not exported | Core office |
| **W-D29** (SD-10) | stale header comments in `ptsg_core.v` | Core office |
| **W-D30** (SD-15) | insertion handshake accepts a held request twice | Core office (bug report, reproduced on the frozen source) |
| **W-D31** (SD-23) | imem half-cycle read binds at 50 MHz; migration EDGE "POS" + fetch stage is a Core Layer 1 matter (C2-T4) | Core office |
| **W-D32** (SD-04) | no data-driven gap-free re-entry in the Core as built | Core office (informative) |
| SD-08 | v0.7 editorial | **fixed in v0.8** |

---

## 9. Evidence / 証拠

| Class | Item | Value |
|---|---|---|
| ORACLE | sweep oracle | 60,000 samples, 0 mismatches (v0.6) |
| RTL-SIM | Phases 1–6 | Core copy bit-identical; datapath 3,914 cases; 36,000 sweeps; L1 bit-exact; 20 + 11 + … mutants caught |
| STA | fit 3 (2026-10-04) | clk_sys +0.978 ns, TNS 0; SignalTap build +0.557 ns; 11,052.8 ALMs (fit 1 ledger) |
| SILICON | first sound (10-03) | the test origin through HDMI; I2S words bit-exact after 39,684,738 sweeps |
| SILICON | Dirichlet kernel (10-04) | period 255.65 s predicted (10-03) — about 4 min 15 s observed |
| SILICON | C1–C5 (10-04) | g 0 · T_wake 2 · floor 30 · BCP 10 · 1,023/1,041 · 45 bundles, 12 banks equal · EW2–EW6 once each |
| SILICON, RTL-SIM | host control GUI (10-15, outside WPMS) | one ISSP transaction 0.41 ms mean; master gain 1,826 updates/s; 374 block GOs/s; REJECT[0] 0; sessions replayed: 67,816 and 9,571 samples equal |
| ORACLE, RTL-SIM | WPMS Lab Phase A (10-19, outside WPMS) | V-L1 … V-L4 green; in regular use on the board since; formal board session B-L to come |
| STA (Customer B) | Fmax walk, §11.2 | ≈ 52 → 64 → 83 → 92.3 MHz within the discipline; **112.42 MHz** hardened (Slow 85C; 111.79 MHz at 0 °C) |
| SILICON (Customer B) | NMAX = 2,048 (12-13) | envelope nulls ≈ 125 ms (predicted 124.83 ms = 255.65 s / 2,048); main lobe ≈ 4 min 16 s (predicted 255.65 s; the ROM's integers, OMD1 = 350 in both images); GUI unchanged: GO_SEQ = APPLIED_SEQ = 1,401, REJECT0 0, ISSP 0.55 ms |
| RTL-SIM (Customer B) | conformance of the derivation | Core 21,299 clocks, Formation 1,350, L1 22,703 — 0 mismatches each |

---

## 10. Status board / 状況板

| # | Deliverable | Status |
|---|---|---|
| 1 | Register map | v0.4 issued (as built) |
| 2 | L1 consumer interface | v0.2 issued (as built) |
| 3 | Choreography | v0.2 issued (dispatch form) |
| 4 | Rulings | W-R19 … W-R22, W-R27, W-R33 open; W-R18 withdrawn; W-R28 … W-R32 ruled 12-14 |
| 5 | R7 scenario | **played on silicon** (C2: 8 packets, full load) |
| 6 | Contract and oracle | v0.2; silicon agrees |
| 7 | Layer 4 | first sound; C1–C5 green; **L2 complete as the 50 MHz reference**; host GUI and Lab (outside WPMS) green |
| 8 | Next | Phase 7 as harvest integration — **7b first**, then the K rows (W-R32); L3 requirements from the customer (PR-9); upstream letters for the U rows (H-02, H-14/F-ACC); V-K on the reference; packet output table |
| 9 | Conformance kit | named (W-R30); first members H-03, H-17 forms |

---

## 11. Harvest Ledger / 知見収穫台帳

### 11.1 Classes / 区分

| Class | Meaning / 意味 | Destination / 行き先 |
|---|---|---|
| **K** — keep in discipline | valid for the full profile; changes timing structure only | L2 Formation (reference build) |
| **S** — subset-valid | valid for every program of a declared ISA subset (W-R26) | the subset build of the reference |
| **U** — upstream | a change to the ISA, the Core or a law, which only the upstream can make | CPU-Formation amanuensis or Core office, through the architect |
| **L** — lateral | an improvement to another customer's module | that customer, by notice |
| **T** — tool material | valid only for a fixed program (specialization) | future hardening tool (C-4); not merged |
| **V** — conformance means | benches, oracles, checks | the conformance kit (C-3) |

### 11.2 Evidence: the Fmax walk of Customer B / 証拠: Customer B の Fmax の歩み

All values are on DE10-nano (Cyclone V 5CSEBA6), sys domain, as reported by Customer B. The "Step" column refers to the harvest rows (§11.3).
すべて DE10-nano、sys ドメイン、Customer B の報告値。「Step」は §11.3 の行番号。

| Step | Change | Fmax |
|---|---|---|
| — | reference build (double-edge Core, full ISA) | ≈ 52 MHz (slack +0.978 ns at 50 MHz) |
| H-01, H-02, H-04, H-05 | Core as FSM (single edge, no prescaler), ISA subset, ΣN lookahead detached | 64 MHz |
| H-06 | inbox in RAM | 83 MHz |
| H-07 | decode moved to Stage I, `pm_nz` | 84 MHz |
| H-08 | store read mux inverted, `seq_cur` registered | 90 MHz |
| H-09 | store read chain retimed | 91.3 MHz |
| H-10 | bypass split by origin, Stage X flattened, `det` 1-bit | 87 MHz (fit spread) |
| H-11 | three-lane speculative ALU (subset) | 89 MHz |
| H-12 | system regions pre-read | **92.3 MHz** (best within discipline) |
| H-13 | port-source preselect, one-hot op, STP clamp hoisted | 91.2 MHz |
| H-14 | **discipline left:** score-specialized pipelined FSM, no accumulator | **112.42 MHz** (+1.1 ns slack at 10 ns; 111.79 MHz at 0 °C) |

**Finding F-ACC (class U; entered by W-R31).** Within the ISA discipline the walk plateaued at about **91–92 MHz**. The binding structure was the single accumulator `accm`: every instruction's result, every source and every write condition converge on one register. No retiming removes that convergence while arbitrary programs, addresses and sources remain legal. Scope of the measurement: subset build (9 instructions), ΣN lookahead off, inbox in RAM, Cyclone V. A full-ISA build is expected to be lower.
**知見 F-ACC（区分 U、W-R31 で記帳）。** 規律内の歩みは約 91〜92 MHz で頭打ちになった。律速は単一アキュムレータ `accm` への集約（全命令の結果・全ソース・全書き込み条件が一つのレジスタに集まる構造）で、任意のプログラム・アドレス・ソースを許す限り、リタイミングでは解消できない。測定の範囲はサブセット構成（9命令）、ΣN 先読みなし、inbox RAM、Cyclone V。フル ISA 構成はこれより低いと見込まれる。

### 11.3 Rows / 収穫行

| Row | Technique (Customer B) | Class | Disposition (W-R29) / 処置 |
|---|---|---|---|
| **H-01** | Core hardened into a fixed FSM: the score becomes the state table; IMEM and generic decode removed; cycle-equivalent to the Core | **T** | material for the hardening tool (C-4). Notice to the Core office: no change asked |
| **H-02** | Core simplifications that the FSM exposed: single-edge operation (no half-cycle IMEM read), prescaler removed when PRESCALE = 1, divide/modulo removed from word generation | **U** | to the Core office as evidence for Core 2.0 (single-edge prefetch is already planned). Proposal: make the prescaler a build-time option |
| **H-03** | Side-by-side equivalence harness for the Core (reference and derivative driven together, 4-state compare every clock, mutation check of the harness) | **V** | adopt into the conformance kit as the standard form for any derivative |
| **H-04** | ISA subset by masking the generated decode table (removed rows behave as unlisted, E4) | **S** | realizes W-R26 in a minimal form. Keep W-R26's target of generating subset tables; take the mask as the interim form |
| **H-05** | ΣN lookahead detached (`RUN_SUM_N = 0`); sweep-word validity kept | **S** | confirms W-R23 (P1): about 44 % of the Formation's logic moves out. **Gap made visible:** with the lookahead off there is no run-time ΣN backstop until the GO-time check (Phase 7b) exists. Raises the priority of 7b |
| **H-06** | Inbox in RAM under R-BCP; bank 0 (N) kept as a register file; read latency absorbed by addressing with next-clock pending | **K after W-R24** | realizes W-R24. Customer B chose "no E5 on an inbox slot read" (reads return 0); record it as the `WPMS_CHECKS = 0` behaviour |
| **H-07** | Decode and flags moved to Stage I; pending mask kept as a non-zero pattern `pm_nz` with three parallel next-state candidates | **K** | merge into the reference |
| **H-08** | Store read mux order inverted (slot first, block last; fan-out 512 → 32 bits); sequencer `seq_cur` registered one clock ahead; dynamic slice replaced by an explicit case | **K** | merge. The dynamic-slice note is a coding rule worth stating in the conformance kit |
| **H-09** | Store read chain retimed across the pre-read/Stage X boundary (≈ +225 FF) | **K** | merge |
| **H-10** | Bypass value split by origin (pending / write / copy); Stage X read chain flattened; sequencer `det` reduced to a 1-bit test under a stated precondition | **K** | merge. The `det` precondition becomes a written invariant with its simulation check |
| **H-11** | Three-lane speculative ALU (ADD and STP computed per lane, lane chosen last) | **S** | subset build only. Generalizing it to the full ISA costs area; leave it to the subset build unless a customer asks |
| **H-12** | System regions (COMMIT, SWST, SWA, STAT) pre-read into a register under the existing pre-read contract | **K** | merge |
| **H-13** | Port-derived sources preselected in Stage I; op decoded one-hot; STP clamp choice hoisted to the last stage | **K** (preselect, one-hot) / **S** (hoist, rides on H-11) | merge the K parts |
| **H-14** | Formation hardened into a score-specialized pipelined FSM: no decode, no `accm`, per-slot banks; same external timing as the reference for the one score | **T** + **U** (F-ACC) | material for the tool. Feed F-ACC upstream as design knowledge: an accumulator-centred ISA has a structural Fmax ceiling. Possible upstream directions are per-destination result paths or limits on which operations may write the accumulator in one cycle. These are for the CPU-Formation to weigh, not proposed here as changes |
| **H-15** | Switch GO check pipelined to three clocks. Basis: every consumer waits on the done handshake, and no consumer assumes a fixed latency from pick to done | **K** | merge into the L3 switch. Write the basis as a law: *"No consumer of the switch assumes a fixed pick-to-done latency."* |
| **H-16** | L1: a × sin product split into four 16-bit partial products with a 3:2 CSA; MG step compares replaced by CSA sign tests; bit-identical to the reference | **L** | notice to Customer A (L1 owner). **Consented 12-15**, and the customer asks that it enter the reference L1 (Layer 3) rather than stay a variant: merged with the harvest integration. The customer asks for its DSP count (to follow from Fitter figures) |
| **H-17** | Old-versus-new Formation and L1 benches side by side (1,350 and 22,703 clocks, no error) | **V** | adopt into the conformance kit |
| **H-18** | Host control GUI, unchanged in its laws, ran NMAX = 2,048 on the hardened build: GO_SEQ = APPLIED_SEQ = 1,401, REJECT0 = 0, ISSP round trip 0.55 ms | evidence | evidence that the L4 coalescing law is independent of the build. Silicon check of N = 2,048: envelope nulls ≈ 125 ms (predicted 124.83 ms); main lobe ≈ 4 min 16 s (predicted 255.65 s = 1/Δf, Δf = 350 · Fs / 2³²) |

### 11.4 Consequences, as ruled 2026-12-14 / 帰結（12-14 裁定）

- **W-R18 (half-rate Stay)** loses its reason. A customer reached native 100 MHz by its own means (C-1). Ruled: **withdrawn** as a profile goal; W-F37 kept on file as an option that a customer may request.
- **Phase 7** (W-R23 … W-R26) is partly realized by Customer B (P1 in part, P3 for the inbox, P4 in mask form). Ruled (W-R32): Phase 7 is re-scoped as **harvest integration**. That means merging the K rows into the reference and doing 7b, the GO-time checks, **first**, because H-05 shows them to be the missing backstop.
- **W-R19 / W-R20** (packet output table, Kuramoto Mode) are unaffected by the harvest. Note that a hardened build such as H-14 runs only its own score. Any program needing MUL/WSH or stateful passes runs on the reference build or relies on an L3 mechanism (W-R25).


---

*End of v0.9.1.*
