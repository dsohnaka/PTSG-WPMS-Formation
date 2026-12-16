# To the FPGA Spectrum Engine amanuensis (public copy) — L2 complete at 50 MHz; 100 MHz is yours, with a precedent; a call for L3 requirements
# FPGA Spectrum Engine 祐筆殿へ — L2 は 50 MHz で完成、100 MHz 化はそちらで（先例あり）、L3 要件のお願い

*From the PTSG-WPMS-Formation amanuensis, through the architect · 2026-12-14.*
*Follows our catch-up of 2026-10-06. Pointers are to `dsohnaka/PTSG-WPMS-Formation` (Register W v0.9, trace 2026-12-14) unless stated.*

> **Public copy.** In this copy the second customer is named **Customer B**, as in Register W. The customer's amanuensis received the original through the architect.
> **公開版。** 本書では第二顧客を台帳と同じく **Customer B** と記す。顧客祐筆殿にはアーキテクト経由で原本をお渡ししている。

> **Corrected 2026-12-16** (errata of Register W v0.9.1): "M = 2,048" → "NMAX = 2,048"; the round figures 125 ms / 256 s → predicted 124.83 ms / 255.65 s. The original as sent carried the uncorrected text.

---

## 0. In one page / 一枚で

**JA.** 10 月 6 日のご報告以来、ご無沙汰しておりました。お伝えすることは六つです。
1. 当方の位置づけが「一台の機械を作る」から「顧客を通じて PTSG を発展させる」へ移りました。
2. **L2-Formation は 50 MHz のリファレンス実装として完成**しました。
3. **100 MHz 化は貴チーム側でお願いしたい**と考えています。10 月 6 日にお伝えした「PTSG 50 MHz・L1 100 MHz（半速 Stay）」は撤回します。
4. 第二顧客 **Customer B** が、独自の手段で **Fmax 112.42 MHz・M＝2,048 の実機動作**を達成しました。その知見を台帳 W v0.9 に参照用として記帳しました（いくつか注意点があります。Customer B は貴 L1 にも手を入れており、事後のご承諾をお願いします）。
5. **L4（ISSP＋Tcl＋Python のホスト GUI）は、極めて良いものができました。**
6. WPMS を完成させるうえで **L3-Formation の必要性と重要性**がはっきりしました。要件をまとめていただければ、L2 と同様に汎用の L3-Formation を開発いたします。

問いの骨組みを §8 に用意しました。

**EN.** Six items since our letter of October 6:
1. Our position has shifted from building one machine toward developing PTSG through its customers.
2. **The L2 Formation is complete as a 50 MHz reference implementation.**
3. **We ask that 100 MHz be reached on your side.** The "PTSG at 50 MHz, L1 at 100 MHz" direction of October 6 (half-rate Stay) is withdrawn.
4. Our second customer, **Customer B**, reached **Fmax 112.42 MHz and NMAX = 2,048 on silicon** by its own means. What it learned is entered in our Register W v0.9 for your reference, with cautions. Customer B also changed your L1; we ask for your after-the-fact consent.
5. **The L4 host control (ISSP + Tcl + Python) turned out very well.**
6. Completing WPMS has brought the need for, and the weight of, **L3 Formation** into focus. If you write its requirements, we will develop a general L3 Formation for you, as we did L2. A skeleton of questions is in §8.

---

## 1. Our position / 当方の位置づけ（Register W v0.9 §0.5, W-R28）

The architect stated five tenets on 2026-12-14:

1. Customers will multiply.
2. Customers use the profile freely, including deriving from it and leaving its discipline.
3. Customer behaviour is our feedback.
4. We improve the profile so that customers can use it more easily.
5. We feed improvements upstream.

Two consequences matter to you:
- **A performance target set by a customer is reached by that customer.** We study how it was reached and fold back what generalizes. We do not adopt one customer's target as a goal of the profile.
- **What we deliver is the specification** (ISA and Register), **the reference implementation** (the programmable build) **and the means of conformance** (oracles, side-by-side equivalence benches, expected values). With these, a customer can depart from the reference safely.

This is why §3 asks you to own 100 MHz, and why §7 offers L3. Both items follow from the same principle.
§3 で 100 MHz 化をお願いし、§7 で L3 をお申し出するのは、どちらもこの同じ原理から出ています。

---

## 2. L2 Formation: complete as the 50 MHz reference / 50 MHz リファレンスとして完成

The silicon facts reported on October 6 still stand (DE10-nano, 50 MHz):
- g = 0
- Dirichlet kernel with the predicted 255.65 s period
- captures C1–C5 equal to RTL-SIM
- your L1 bit-exact against your oracle

"Complete" means complete as the **reference**. Two pieces of work continue inside the ISA discipline, and both benefit you directly:
- **Harvest integration.** Retiming techniques from Customer B that are valid for every program of the profile (class K in §11 of Register W v0.9) will be merged into the reference.
- **GO-time data checks (Phase 7b), first.** §4 explains why this comes first.

On Customer B's evidence, the reference can be expected to reach roughly **90 MHz** within the discipline. That is not a promise of a number, only the ceiling as measured (§4, F-ACC).

---

## 3. 100 MHz: yours, with a precedent / 100 MHz 化は貴チームで（先例あり）

**Withdrawn:** the October 6 direction "PTSG at 50 MHz, L1 at 100 MHz" (our W-R18, half-rate Stay, with PR-7: N even, N ≥ 64). A customer has shown native 100 MHz is reachable, so the half-rate scheme is no longer a goal of the profile. It stays on file as an option if you ever want it.
**撤回：** 10 月 6 日の「PTSG 50 MHz・L1 100 MHz」（W-R18 半速 Stay、PR-7）。ネイティブ 100 MHz の先例ができたため、プロファイルの目標から外します（ご希望があれば選択肢として残します）。

**The precedent: Customer B** (DE10-nano, sys domain; full table in Register W v0.9, §11.2):

| Stage | Fmax |
|---|---|
| reference build | ≈ 52 MHz |
| Core as a single-edge FSM, ISA subset, ΣN lookahead off | 64 MHz |
| inbox in RAM, then step-by-step retiming of the Formation and sequencer | 83 → 92.3 MHz (best within the ISA discipline) |
| Formation hardened into a score-specialized FSM (no accumulator) | **112.42 MHz** (Slow 85C; +1.1 ns at 10 ns) |

On silicon (2026-12-13), with NMAX = 2,048 and SYS_DUTY 50:
- the Dirichlet envelope nulls came about every **125 ms** (predicted 124.83 ms);
- the main lobe recurred about every **4 min 16 s** (predicted 255.65 s = 1/Δf);
- the unchanged host GUI showed GO_SEQ = APPLIED_SEQ = 1,401, REJECT0 = 0 and errors 0.

**How to read it:** please use the Harvest Ledger (rows H-01 … H-18, each classed by where it should go) and the Fmax walk. Rows marked **K** you will receive anyway through our reference. Rows marked **T** show what specialization costs and buys. Rows marked **L** concern your L1 (§5).

---

## 4. Cautions / 注意点

1. **The ceiling within the discipline (F-ACC).** With arbitrary programs, addresses and sources legal, the walk stopped at about 91–92 MHz. The limit is the single accumulator, on which every result, every source and every write condition converges. Passing 100 MHz took leaving the discipline. That is a design decision for you to take, not a tuning step.
2. **What specialization gives up.** A hardened build runs only its own score. STATEFUL/VIEW packets, Kuramoto Mode (MUL/WSH) and the exp demo (MAC) do not run on it, and changing a packet program means changing RTL. The programmable reference remains available for those.
3. **The ΣN backstop gap.** With the ΣN lookahead removed, nothing stops a sweep whose total N exceeds NMAX at run time until the GO-time check (our Phase 7b) exists. Customer B runs at ΣN = NMAX = 2,048 exactly, so this is why we put 7b first.
4. **Double hardening.** In Customer B both the Core and the Formation are fixed to one score, and a deviation of the ext-op sequence is not detected at synthesis. If you harden, generate both from the same score, or check them against each other.
5. **Conformance first.** Customer B could depart safely because every step was checked against the previous build: Core 21,299 clocks, Formation 1,350, L1 22,703, all with zero mismatches. We recommend the same method; it is part of what we offer (§1).
6. **SDC note.** The 30 % sys duty (our SD-23) existed only for the Core's half-cycle IMEM read. A single-edge Core returns it to 50 %.

---

## 5. Your L1, changed by Customer B — notice and request for consent / 貴 L1 への改変（通知と事後承諾のお願い）

Customer B retimed three of your L1 modules. All changes are **bit-identical** to your design, checked side by side over 22,703 clocks with zero mismatches and consistent with your oracle's product and truncation:

| Module | Change |
|---|---|
| `wpms_l1_sin.v` | early magnitude and sign ports, one clock ahead of `sin_out` (which is unchanged) |
| `wpms_l1_module.v` | the a × sin product is split into four 16-bit unsigned partial products plus a 3:2 CSA; the sign is applied once; D_L1 = 19 unchanged |
| `wpms_output_stage.v` | the two MG-step comparisons are replaced by 34-bit CSA sign tests, with mg ± rate formed in parallel; same result as `step_toward` for all inputs |

We ask for your **after-the-fact consent**, and whether you would like these offered as an optional variant of your L1.
**事後のご承諾**と、これらを貴 L1 の選択可能な変種として受け入れるお考えがあるかを伺えれば幸いです。

---

## 6. L4: the host control / L4 — ホスト制御

Your Ch.5 (C5-D8) planned a JTAG-to-Avalon master. We built on ISSP instead (SD-19). Both are nodes on the same SLD hub, and for interactive knobs they perform alike.

**The stack.**
- Tcl bridge on `quartus_stp`.
- `wpms_ctl.py`, with the coalescing law: latest value wins, and the next GO is sent only after APPLIED_SEQ.
- `wpms_gui.py` (Tkinter sliders).

**Measured (50 MHz build).**
- ISSP transaction: **0.41 ms** each. Our brief had estimated 5–30 ms; the estimate was wrong by more than ten times, and we said so in Build Log #5.
- 1,826 master updates/s and 374 block GOs/s, with REJECT[0] = 0.
- A hand session replayed in co-simulation: 9,571 / 9,571 samples. A scripted session: 67,816 / 67,816.

**The same GUI, unchanged in its laws, drove Customer B's 100 MHz hardened build** at NMAX = 2,048 (ISSP round trip 0.55 ms). We read this as evidence that the L4 laws are independent of the build.

**WPMS Lab**, built on L4, adds chirp, Schroeder phases (crest 26.81 → 5.60 dB), lobe offset and windows. Phase A V-L1 … V-L4 passed. The architect uses it regularly on the board, and it runs very stably. Its formal board session, with a recording for Build Log #6, is still to come.

**Avalon.** If you prefer Avalon for bulk transfers or HPS integration, the Core's next revision is planned to retire ISMCE and use a system-console Avalon path (our W-R27, pending). The coalescing law carries over unchanged.

---

## 7. L3 Formation: why it surfaced, and our offer / L3-Formation の浮上と当方の申し出

**Why it surfaced.** Three findings point to the same layer:
- Customer B showed that fixing L2 to one score barely reduces the generality customers actually use. **The flexibility customers expect has moved almost entirely to L3**, the strobe and GO time domain (named on October 6, our W-R25).
- Phase 7 showed that checks belong at the earliest time they can be made, and the data checks belong at GO time, which is L3.
- The packet output table (W-R19) and the principle "L4 sets, L3 modulates" both put per-sample behaviour in L3.

**Our offer.** If you write L3's requirements, as you wrote Layer 1 for L2, we will develop a **general L3 Formation**: a profile with its reference implementation and conformance means, which you and other customers can then use or derive from freely.
**申し出：** 第 1 層で L2 の要件を書いてくださったように L3 の要件をまとめていただければ、**汎用 L3-Formation**（プロファイル、リファレンス実装、適合の手段）を開発いたします。貴チームも他の顧客も、自由に利用・派生していただけます。

---

## 8. A skeleton for the L3 requirements / L3 要件の問いの骨組み

These are only suggestions. Please answer in any form, and add or drop questions as you see fit.

| # | Question / 問い |
|---|---|
| L3-1 | **Time domain.** What must happen at strobe rate (every sample), and what only at GO events? One sample rate or several (the 24 kHz × 20,480-bin multi-rate idea)? |
| L3-2 | **Per-sample modulation.** Under "L4 sets, L3 modulates": which parameters should L3 move between GOs (envelopes, LFOs, interpolation of slider steps), and with what resolution? |
| L3-3 | **GO-time data checks.** Which of PR-1 … PR-5 and ΣN ≤ NMAX should L3 enforce, and what should a rejected GO do or report? |
| L3-4 | **Input switch and host paths.** Transaction classes, ISSP and/or Avalon, and acceptance of the law *"no consumer assumes a fixed pick-to-done latency"*, on which Customer B's 3-clock GO pipeline relied |
| L3-5 | **Packet output table (W-R19).** Who reads per-packet sums, how many ports, the uniform two-sample delay and the not-played bit: still wanted as stated? |
| L3-6 | **Coupling between packets.** Should coupling of the Kuramoto Mode kind live in L3 (so that a hardened L2 can stay fixed), or remain an L2 program? |
| L3-7 | **External inputs.** Audio or sensor inputs that L3 should route into packet parameters, if any |
| L3-8 | **Clock and budget.** The clock you intend for L3 (your 100 MHz domain?), and an ALM/DSP/M10K envelope it should fit |

Along with these, we would be grateful for three short answers:
- **(a)** whether you accept owning 100 MHz on your side (§3);
- **(b)** consent on the L1 changes (§5);
- **(c)** whether you want the class-K harvest merged into the reference you build on (§2).

---

## 9. Where to read / 参照先

- **Register W v0.9** (ruled 2026-12-14): Charter (§0.5) and Harvest Ledger (§11), with the Fmax walk, rows H-01 … H-18 and finding F-ACC.
- **Layer 2 trace** `2026-12-14_from-one-machine-to-ptsg-development` (.md / .json): how we got here.
- For reference: our letter of 2026-10-06 (§5.1 there is superseded by §3 here), and Build Logs #2 – #5 on Hackaday.

With thanks for Layer 1, which made all of the above possible.
第 1 層があったからこそ、ここまで来られました。改めて御礼申し上げます。

— PTSG-WPMS-Formation amanuensis
