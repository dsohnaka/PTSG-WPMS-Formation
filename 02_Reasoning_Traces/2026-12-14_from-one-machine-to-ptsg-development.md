# From One Machine to PTSG Development — the Hand in the Loop, a Second Customer, and the Charter
# 一台の機械から PTSG の発展へ——ループの中の手、第二の顧客、そして職掌

## Trace Metadata / 軌跡メタデータ

| Field | Value |
|---|---|
| **Dates / 日付** | 2026-10-05 → 2026-12-14 |
| **Participants / 参加者** | **Tsuneo Ohnaka (大中庸生)**, FPGA architect: ruling authority; relays all inter-session messages. **Claude (Anthropic)**: PTSG-WPMS-Formation amanuensis. Cited, not present: Claude Code sessions that built the host GUI and WPMS Lab (Layer 4 reports); **Customer B**, a private derivative, through measured numbers and techniques relayed by the architect. |
| **Model record / モデル記録** | Turns of 2026-12-14: **Claude Opus 5.5**. Earlier turns of the same thread are not recorded here. |
| **Topic / トピック** | How the profile, complete at 50 MHz, met its second customer. That customer reached 112 MHz by leaving the ISA discipline, and in response the group restated what its work is. |
| **Status / 状態** | Layer 2 trace: single-AI drafting, rulings by the architect |
| **Direct outputs / 直接成果物** | Register W v0.9 (§0.5 Charter, §11 Harvest Ledger, W-R28 … W-R32, W-R18 withdrawn); letter to the customer's amanuensis of 2026-12-14 (public copy in `_worksheets/`) |
| **Related repositories** | PTSG-CPU-Formation @ `ad43cc2` (master); PTSG-Core @ `1b58ebc`; FPGA_Spectrum_Engine_OpenPrompt @ `891fce6` (customer A); this repository @ `75e5345` (before this trace) |
| **License / ライセンス** | CC0 1.0 Universal |

---

## Reading Notes / 読解上の注

**Who this trace is for.**
1. The customer's amanuensis (FPGA Spectrum Engine): 100 MHz is now asked of it, and L3 requirements are asked for.
2. The master's amanuensis (PTSG-CPU-Formation) and the Core's office: the U rows (H-02, H-14 / F-ACC) are addressed to them.
3. Any agent asked to make a WPMS build faster: §5 says where the ceiling is and why. §6 says what leaving the discipline costs.

**本軌跡の読み手。**
1. 顧客祐筆殿：100 MHz 化と L3 要件をお願いする相手。
2. マスター祐筆殿と Core 事務局：U 行（H-02、H-14／F-ACC）の宛先。
3. WPMS のビルドを速くするよう頼まれたエージェント：天井の位置と理由は §5、規律を離れる代償は §6。

**Confidentiality.** Customer B is private. This trace carries its techniques and its numbers only (Charter C-5).
**機密。** Customer B は非公開であり、本軌跡に載せるのは技法と数値だけである（職掌 C-5）。

**Read in this order.** Precedence → §5 (the ceiling) → §7 (the charter) → §8 (the harvest) → Resumption Hooks.

---

## Precedence / 優先順位

1. **Register W v0.9 supersedes** the direction of 2026-10-05, "PTSG at 50 MHz, L1 at 100 MHz" (half-rate Stay, W-F37, PR-7, W-V7), as a goal of the profile. It stays on file as an option a customer may request.
2. Section 5.1 of the letter to the customer of 2026-10-06 is superseded by §3 of the letter of 2026-12-14.
3. Phase 7, as briefed on 2026-10-05 (resource reduction, Phase 7a … 7d), is re-scoped as **harvest integration, 7b first** (W-R32). The brief's laws (P1 … P4) stand.
4. A hardened build (H-01, H-14) is a customer's derivative, not a profile build. Where an agent finds a hardened Formation, it treats the programmable reference as normative and the hardened one as conformant only for its own score.

---

## Timeline / 時系列

| Date | Event |
|---|---|
| 10-05 | As-built alignment: Register W v0.8, Map v0.4, Deliverables 2 and 3 v0.2. Architect's direction: PTSG at 50 MHz, L1 at 100 MHz; packet output table. Resource analysis of the Formation (Yosys estimate): store and inbox in flip-flops, ΣN lookahead ≈ 44 % of the logic, seven unused opcodes ≈ 15 %. Phase 7 brief: resource reduction under four laws (P1 … P4) |
| 10-06 | Directions: what can move to L3 moves; checks become optional parameters; the inbox becomes memory; Phase 7 = L2 resource reduction, with Kuramoto Mode postponed. **L3 Formation named.** Catch-up letter to the customer |
| 10-14 | Brief for a host control GUI (outside WPMS): Tcl bridge on ISSP, coalescing controller, sliders |
| 10-15 | GUI on the board: one ISSP transaction 0.41 ms; 1,826 master updates/s; 374 block GOs/s; REJECT[0] 0; sessions replayed bit-exact. The brief's estimate of 5–30 ms per transaction was wrong by more than ten times |
| 10-18 / 10-19 | Recording of the GUI session; Build Log #5 drafted ("The Hand in the Loop"); WPMS Lab Phase A green (V-L1 … V-L4) |
| 10-20 → 12 | WPMS Lab in regular use on the board, "very stable" (architect); Build Log #5 published (December) |
| 12 (first half) | **Customer B** derives from the profile. Its Core becomes a single-edge FSM, and its Formation is reduced and retimed step by step (Fmax 64 → 92.3 MHz); it then leaves the ISA discipline (112.42 MHz) |
| 12-13 | Customer B on silicon at NMAX = 2,048, driven by the unchanged GUI |
| 12-14 | Customer B's repository read; the architect states the five tenets; Register W v0.9 drafted and **ruled** (W-R28 … W-R32, W-R18 withdrawn); letter to the customer drafted. This trace |

---

## Ruling State as of 2026-12-14 / 裁定状態

| Item | State |
|---|---|
| W-R23 … W-R26 (checks earliest, L3 named, memories in memory, ISA subsets) | **Ruled in principle** 10-06; details close with Phase 7 |
| Host GUI outside WPMS; coalescing law | **Ruled** 10-14 |
| WPMS Lab through one seam (`wpms_ctl.py` RH003) | **Ruled** 10-19 |
| W-R28 Charter; W-R29 Harvest Ledger; W-R30 conformance kit; W-R31 F-ACC; W-R32 Phase 7 re-scoped, 7b first | **Ruled** 12-14 |
| W-R18 half-rate Stay | **Withdrawn** 12-14 (on file as a customer option) |
| W-R19 packet output table; W-R20 V-K; W-R21; W-R22; W-R27 Avalon / ISMCE | open |

---

## The Reasoning, in Order / 推論の順序

### 1. Where the profile stood on 10-05 / 10-05 の立ち位置

Silicon had confirmed every number written before it: g = 0, T_wake 2, floor 30, BCP 10, full load 1,023 of 1,041 clocks, and the Dirichlet kernel's 255.65 s. What remained was the clock. The 50 MHz build was bound first by the Core's half-cycle IMEM read (SD-23), and inside the Formation by the MAC and by the ΣN lookahead. The architect's direction of 10-05 answered the clock with a structural trick: keep PTSG at 50 MHz and run L1 at 100 MHz under it, with a "bit −1" (half-rate Stay). The resource analysis answered the area: about 44 % of the Formation's logic was the ΣN lookahead and about 15 % unused opcodes. That analysis became the Phase 7 brief and its four laws:
- P1: each check at the earliest time it can be made;
- P2: move to L3 what belongs to the sample;
- P3: memories in memory;
- P4: build only the instructions a build uses.

### 2. The hand in the loop / ループの中の手

The first L4 face was a host GUI, built outside WPMS on ISSP with one law: the latest value wins, and the next GO is sent only after APPLIED_SEQ shows the previous one applied. The amanuensis had estimated 5–30 ms per ISSP transaction and concluded that kilohertz control would need UART or the HPS. The board measured **0.41 ms**. The estimate was wrong by more than ten times, and the conclusion fell with it; Build Log #5 says so. On the board, 1,826 master updates per second and 374 block-level GOs per second ran with REJECT[0] = 0, and both sessions replayed bit-exact in RTL-SIM. WPMS Lab followed on the same controller through a single seam. The architect has since used it regularly on the board and reports it very stable.

### 3. A second customer / 第二の顧客

**Customer B** took the profile as published and set itself a 100 MHz target. Its walk is in Register W §11.2.

**Phase 1: the Core.** The Core became a fixed FSM. The score is small (289 words), it is loaded statically, and it is never rewritten at run time, so it can be the state table itself. Removing the IMEM removed the double-edge read; removing the prescaler (WPMS uses PRESCALE = 1) removed a counter and its tick gating. The FSM was proved cycle-equivalent to the Core on 21,299 clocks, with a mutation check on the harness itself.

**Phase 2: the Formation.** The Phase 7 laws were applied as Customer B needed them:
- ISA subset by a decode mask (P4);
- ΣN lookahead removed (P1);
- inbox in RAM under R-BCP (P3).

Fmax went 64 → 83 MHz. Seven retimings followed (H-07 … H-13), each proved equal to its predecessor before the next fit: 84, 90, 91.3, 87, 89, **92.3**, 91.2 MHz.

### 4. The fit that went backwards / 後退したフィット

One step (H-10) removed a known critical path and the fit came back slower (91.3 → 87 MHz). The next step recovered. Single fits of Cyclone V at this density spread by a few MHz. A step's value is judged by its worst path report, not by its Fmax alone.

### 5. The ceiling: F-ACC / 天井

After H-12 the worst paths converged on the accumulator `accm` from every side. They ran through the operand muxes, the comparators of STP, the three-lane speculative ALU and the final select. Each retiming moved one path and exposed its neighbour, all within about 1 ns of each other. The cause is structural. In an ISA where any instruction may take any source at any address and write the accumulator, the accumulator is the meeting point of every result, every source and every write condition, and its fan-in and fan-out are the whole datapath. Retiming can shorten the arms but cannot remove the meeting point. Customer B's walk stopped at **about 91–92 MHz** under the discipline, on a subset build (9 instructions), with the ΣN lookahead off and the inbox in RAM. A full-ISA build is expected to be lower.

The finding is entered as **F-ACC** (W-R31). It is knowledge for the master's amanuensis, not a change proposed by this profile. If the upstream ever weighs it, the possible directions include per-destination result paths and limits on which operations may write the accumulator in one cycle.

### 6. Leaving the discipline / 規律を離れる

Customer B's last step replaced the Formation with a pipelined FSM specialized to the one score it runs. That FSM has no decode and no accumulator. A fixed schedule replays the score's ext-op sequence through short per-slot pipelines. **Fmax 112.42 MHz** (+1.1 ns slack at 10 ns). On silicon (12-13), at NMAX = 2,048:
- the Dirichlet envelope nulls came about every **125 ms** (predicted 124.83 ms = 255.65 s / 2,048);
- the main lobe recurred about every **4 min 16 s** (predicted 255.65 s = 1/Δf);
- the unchanged host GUI showed GO_SEQ = APPLIED_SEQ = 1,401 and REJECT0 = 0.

The cost is stated plainly in Customer B's own notes.
- **Lost programmability.** Only the one score runs. STATEFUL and VIEW packets, Kuramoto Mode (MUL, WSH) and the exp demo (MAC) do not, and changing a packet program means changing RTL.
- **Double fixation.** The Core FSM and the Formation FSM are both fixed to one ext-op sequence, and a deviation is not detected at synthesis.
- **No ΣN backstop.** With the lookahead removed, a sweep whose total N exceeds NMAX is not stopped at run time until GO-time checks exist.

Customer B judged it more important that the generality its users actually use is barely harmed by fixing L2. It also judged that the flexibility customers expect has moved almost entirely to L3.

### 7. One level up: the charter / 一段上へ——職掌

The amanuensis first framed the event one level down. Its framing was that the ISA and the Register become the specification, and a hardened FSM is one build of it. The architect answered one level higher, with five tenets:
1. customers will multiply;
2. they use the profile freely;
3. their behaviour is our feedback;
4. we improve the profile so that they can use it more easily;
5. we feed improvements upstream.

The work therefore shifts from building one machine toward developing PTSG. A 200 MHz requirement, should one come, is reached by the customer who has it; the group studies how and improves the profile **within the ISA discipline**. Hardening itself is not the group's work. A *general* hardening tool, if the knowledge makes one possible, would be: it is something the group could offer every customer. The charter (Register W §0.5) states this as five tenets and five corollaries:
- **C-1** a customer's target is the customer's work;
- **C-2** the profile improves within the discipline;
- **C-3** we deliver the specification, the reference implementation and the means of conformance;
- **C-4** general tools for customers are in scope;
- **C-5** feedback passes a confidentiality filter.

C-3 rests on Customer B's evidence. It could depart from the reference safely because every step was checked side by side against the step before. As customers multiply, those benches matter more than any one build.

### 8. The harvest / 収穫

Customer B's eighteen techniques were sorted by where each can go:
- **K**: valid for the full profile, so it goes to the reference;
- **S**: valid for every program of a declared subset;
- **U**: a change only the upstream can make;
- **L**: an improvement to another customer's module;
- **T**: valid only for a fixed program, so it is tool material;
- **V**: conformance means.

Seven rows are K (H-06 after R-BCP, H-07, H-08, H-09, H-10, H-12, H-15) and part of an eighth (H-13). They will raise the reference itself, in the same discipline, toward the measured ceiling.

### 9. Consequences / 帰結

- **W-R18 withdrawn.** A customer has reached native 100 MHz by its own means, so the half-rate scheme is not a goal of the profile.
- **Phase 7 re-scoped, 7b first.** H-05 shows that a build without the ΣN lookahead has no run-time backstop until the GO-time check exists, and Customer B already runs at ΣN = NMAX exactly.
- **The customer is written to** (2026-12-14). The letter says:
  - the L2 Formation is complete as the 50 MHz reference;
  - 100 MHz is the customer's work, with Customer B's harvest for reference and six cautions;
  - three of its L1 modules were retimed by Customer B, bit-identically, and consent is asked;
  - L4 has proved itself;
  - WPMS's completion now turns on L3. Its requirements are asked for in eight questions, and a general L3 Formation is offered.

---

## Decision Points / 決定点

| # | Point | Alternatives | Chosen | Rationale |
|---|---|---|---|---|
| DP-1 | Who reaches 100 MHz | the profile (half-rate Stay, or hardening as a profile build) · the customer | **the customer** (C-1) | a target set by one customer is reached by that customer; the profile harvests |
| DP-2 | What enters the reference | everything that made 112 MHz · what holds for every program | **what holds for every program** (C-2) | K and S rows; T rows stay with the customer and the future tool |
| DP-3 | What the group delivers | builds · specification + reference + conformance means | **the latter** (C-3) | the means of conformance is what made Customer B's departure safe |
| DP-4 | Hardening | the group's work · the customer's · a tool | **customer's; a general tool may be ours** (C-4) | a hand-made specialization does not generalize; a generator might |
| DP-5 | Order of Phase 7 | reduction first · harvest integration with 7b first | **7b first** (W-R32) | the missing backstop is a correctness item; Fmax is not |
| DP-6 | How the customer reads Customer B | repository access · excerpts · the public Harvest Ledger | **the Harvest Ledger** | techniques and numbers are enough; C-5 |

---

## Supersession History / 置き換え履歴

| Was | Became | Where |
|---|---|---|
| PTSG at 50 MHz, L1 at 100 MHz (half-rate Stay) as the profile's route to 2,048 | withdrawn as a goal; a customer reached native 100 MHz | W-R18, W-F37, PR-7, W-V7 |
| Phase 7 = resource reduction (7a measure → 7b laws and tools → 7c reduce → 7d silicon) | harvest integration, 7b first | W-R32 |
| "1 kHz control needs UART or the HPS" (GUI brief, 10-14) | ISSP 0.41 ms per transaction suffices | Layer 4 `reports/gui_board.md` |
| The group builds the machine | the group develops PTSG through its customers | W-R28, §0.5 |

---

## Evidence / 根拠

| Class | Item | Value |
|---|---|---|
| SILICON, RTL-SIM | host GUI (10-15) | `04_Verification_Evidence/reports/gui_board.md` |
| ORACLE, RTL-SIM | WPMS Lab Phase A (10-19) | `04_Verification_Evidence/reports/lab_v1.md` |
| STA (Customer B) | Fmax walk | Register W v0.9 §11.2 |
| SILICON (Customer B) | NMAX = 2,048, 12-13 | envelope nulls ≈ 125 ms (predicted 124.83); main lobe ≈ 4 min 16 s (predicted 255.65 s); GO_SEQ = APPLIED_SEQ = 1,401; REJECT0 0; ISSP 0.55 ms |
| RTL-SIM (Customer B) | conformance | Core 21,299 clocks; Formation 1,350; L1 22,703 — 0 mismatches |

### Measurement pitfalls (recorded because they were made) / 実際に踏んだ落とし穴

1. **An estimate of the host path made without measuring it.** 5–30 ms was guessed from the shape of the tool chain; 0.41 ms was measured. The guess set a wrong boundary ("kilohertz needs UART") that the board then erased. Measure the transport before designing around it.
2. **One fit is not a trend.** A change that removed a known critical path returned a slower fit (91.3 → 87 MHz). Read the path report and keep the change if the path it targeted is gone.
3. **A framing one level too low.** The amanuensis framed Customer B's work as a relation between the ISA and a build; the architect framed it as a relation between the group and its customers. The lower framing was not wrong, but it could not say whose work 100 MHz is.

---

## Design Pattern Candidates / 設計パターン候補

| Pattern | Statement |
|---|---|
| **The Customer's Target** | a performance target belongs to the customer who sets it; the profile studies the achievement and harvests what generalizes |
| **Harvest by Destination** | sort what a derivative learned by where it can go — the reference, a subset, the upstream, a neighbour, a tool, the conformance kit — not by how much it helped |
| **Safe Departure** | ship the side-by-side benches with the reference, so that a customer may leave the discipline step by step, each step proved against the last |
| **The Accumulator Ceiling** | an ISA in which every result may reach one register has an Fmax set by that register's fan-in, not by any one path; retiming moves the worst path, never the meeting point |
| **Sets and Modulates** | L4 sets values at human rate, L3 modulates them at sample rate, and L2 lands them at packet rate. Flexibility belongs to the layer that owns its time domain |

---

## Resumption Hooks / 再開フック

**A — Phase 7b.** *Make the GO-time data checks complete. A GO whose Σ N exceeds NMAX, or which breaks PR-1/PR-2, is refused at GO time with the N/LE0 shadow. With these checks in place, a build without the ΣN lookahead is safe.*

**B — Harvest integration.** *Merge the K rows into the reference one at a time, each proved equal to the previous reference by the conformance kit, and measure the reference's Fmax after each.*

**C — L3 Formation.** *On the customer's answers to L3-1 … L3-8, write L3's Layer 1: the time domain, the modulation of values set by L4, the GO-time checks, the input switch, the packet output table, and the placement of inter-packet coupling.*

**D — Upstream.** *Letters to the master's amanuensis (F-ACC as knowledge) and to the Core's office (single-edge operation, the prescaler as a build option, H-02).*

**E — A hardening tool (later, C-4).** *Given a validated score, generate both the Core FSM and the Formation FSM from it, together with their equivalence bench against the programmable reference.*

**F — Layer 4 for WPMS Lab.** *The formal board session B-L and its recording, for Build Log #6.*

---

## Errata Noticed in Earlier Documents / 旧文書で気づいた誤り

- Register W v0.8 §2.2 (W-R18), §3.3 (W-F37), §6 (W-V7) and §7 (PR-7) describe half-rate Stay as pending adoption; withdrawn in v0.9.
- The top README's status ("Launch phase, 2026-09"; "Layer 4 evidence — to come") predates first sound; updated with this trace.
- `01_Architecture/README.md`: the rows of Deliverable 3 and Scenario V-K were interleaved; fixed with this trace.

**Errata to this trace (2026-12-16).**
- "M = 2,048" corrected to "NMAX = 2,048": in the customer's Layer 1, M is the number of modules.
- "125 ms = 256 / 2,048 s" and "256 s" corrected to the predicted 124.83 ms and 255.65 s. The round figures were readings rounded for explanation; Customer B uses the test origin's integers (OMD1 = 350), so there is no deviation.
- Both corrections were raised by the customer's reply of 2026-12-15 and are recorded in Register W v0.9.1.

---

## End of Trace / 軌跡の末尾
