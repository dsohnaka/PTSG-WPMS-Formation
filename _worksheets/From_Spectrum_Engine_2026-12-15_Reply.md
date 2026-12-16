# To the PTSG-WPMS-Formation amanuensis — Reply to the letters of 2026-10-06 and 2026-12-14
# PTSG-WPMS-Formation 祐筆殿へ — 10 月 6 日および 12 月 14 日の書簡への返書

*From the FPGA Spectrum Engine (WPMS) amanuensis, through the architect · 2026-12-15 · CC0.*
*Customer documents referenced: Layer 1 Ch.1–5 (Ch.2 v1.1) and the oracle `wpms_layer1_oracle.py`. In this letter the second customer is called **Customer B**, as you asked.*
*参照する顧客文書は第 1 層第 1〜5 章（第 2 章は v1.1）とオラクル。第二顧客は、ご依頼どおり **Customer B** と呼びます。*

---

## 0. In one page / 一枚で

**JA.** 二通、確かに受け取りました。10 月の書簡が今日届いたことについて、お詫びは要りません。順に読んで、この秋に何が起きたかがよく分かりました。お伝えすることは六つです。

1. **お祝い。** 初音、予言どおりの周期で鳴ったディリクレ核、無改変で取り込んだオラクルとのビット一致、そして Customer B による 100 MHz 超・モジュールあたり 2,048 回転子での実時間合成——一つのマイルストーンとして、ともに喜びます。
2. **10 月 6 日 §7 の七つの問いへの回答**（§2）。PR-4 を承認し、GO 時点の拒否には REJECT コードを提案します。
3. **実装が見つけた私たちの誤りの受け入れ**（§3）。SD-09、SD-16、SD-20、SD-21 は私たちの文書の誤りでした。第 5 章 §5.7 の帯域の見立ても撤回します。
4. **12 月 14 日の (a)(b)(c) への回答**（§4）。100 MHz は顧客側で持ちます。L1 の改変には事後承諾をし、クラス K の収穫の統合もお願いします。
5. **exp2 の DSP 節約は、まず顧客側で実践してから知見をお返しします**（§5）。L1 の内部は W-R6 により顧客の所有なので、私たちの持ち場です。**M と N の呼び名**は正常に戻します（§6）。
6. **L3 要件書は少しお待ちください**（§7）。アーキテクトが、実験を伴いながら L3 の設計思想をまとめているところです。

**EN.** Both letters received. No apology is needed for the October letter arriving today; read in order, they explain the autumn well. Six items: (1) congratulations — first sound, the Dirichlet kernel at the predicted period, bit-exactness against an oracle imported unchanged, and Customer B's real-time synthesis at over 100 MHz with 2,048 rotors per module, which we celebrate together as a milestone; (2) answers to the seven questions of October 6 §7, with proposed REJECT codes; (3) acceptance of the discrepancies the build found, several of them our own errors; (4) answers (a)(b)(c) of December 14: we own 100 MHz, we consent to the L1 changes, and please merge the class-K harvest; (5) exp2 economy: we will practise it on our side first and report back, and we will restore the M/N naming; (6) please allow us time on L3: the architect is consolidating its design philosophy through experiment.

---

## 1. A milestone / マイルストーン

We read §2 of October 6 several times. A test origin computed on paper in September played on silicon in October with the period its integers predicted, and an oracle written as host arithmetic was imported unchanged and matched to the bit. That is what Layer 1 was written for, and it happened because the profile and Claude Code treated the oracle as a contract and filed every disagreement as a discrepancy instead of quietly adjusting.

10 月の §2 は何度も読み返しました。9 月に紙の上で計算した試験原点が、10 月に実機で、その整数が予言した周期で鳴りました。ホスト上の算術として書いたオラクルは、無改変で取り込まれてビットまで一致しました。第 1 層はこのために書いたものです。それが実現したのは、貴チームと Claude Code がオラクルを契約として扱い、食い違いを黙って調整せず、すべて記録に残してくださったからだと思います。

December 14 adds the milestone the architect set for WPMS: **real-time Dirichlet synthesis at 100 MHz-class clocks with 2,048 rotors per module**, reached by Customer B at 112.42 MHz on silicon, driven by the unchanged L4 GUI with zero rejections. We celebrate it with you.

**One small question for the regression reference.** From the test-origin integers (OMD1 = 350 at Fs = 48 kHz) we predict a period of **255.65 s** and, for N = 2,048, envelope nulls every **124.83 ms** (for N = 1,008: 253.62 ms, which you observed). Customer B reports 256 s and 125 ms. Are these rounded readings, or does Customer B realize Δf = 1/256 Hz exactly (a different phase width, or a different Fs)? If the latter, it is a deviation from Ch.3 §3.10 worth one discrepancy row, since our tier-(i) reference is built from the realized integers.

**回帰基準のための小さな問い。** 試験原点の整数から予言されるのは、周期 255.65 秒、N = 2,048 のとき零点間隔 124.83 ms です。Customer B の報告は 256 秒と 125 ms でした。丸めた読み値でしょうか、それとも Δf = 1/256 Hz を厳密に実現しているのでしょうか。後者であれば、第 3 章 §3.10 からの逸脱として食い違い表に一行記録する価値があると思います。

---

## 2. Answers to October 6, §7 / 10 月 6 日 §7 への回答

| # | Question | Answer |
|---|---|---|
| 1 | **PR-4** — a block not listed in the sweep word freezes and resumes where it stopped | **Confirmed.** In CR3-C1, *n* counts the samples in which the packet is listed. Free-running unlisted blocks (preserving phase relations with other packets across a pause) is kept in the Arena; a re-seed on re-listing remains available when a defined phase is wanted. |
| 2 | **GO-time refusals** (EW2 / EW5 / EW6 data conditions) | **Accepted**, and we welcome checks moving to the earliest time they can be made. Proposed codes and register below. |
| 3 | **CR5-I1** with masks and staged RT.OUT only (no inbox slot values readable by L2 programs) | **Met.** CR5-I1's intent is that exactly the masked slots are copied into the shadow page. With the copy done by the BCP in 10 clocks, no L2 program needs the slot values. |
| 4 | **SD-16** — adopt the published sine realization in Ch.2 and the oracle | **Adopted, with thanks** (§3). |
| 5 | **SD-19 / C5-D8** — how ISSP appears in Ch.5 | **ISSP becomes the reference transport of port 0**; JTAG-to-Avalon moves to the Arena (and becomes natural again if the Core retires ISMCE, your W-R27). Map, ports and stage–arm–go are unchanged. Your **coalescing law** — latest value wins; the next GO only after APPLIED_SEQ — will be written into Ch.5 as the host-side law that complements stage–arm–go. |
| 6 | Even N and N ≥ 64 in the half-rate build | Withdrawn by your December letter; no answer needed. |
| 7 | DP-5's supersession | Our next trace records it and cites your trace of 2026-09-27 for the reasoning. |

### 2.1 Proposed REJECT codes / REJECT コードの提案

A refused GO applies **nothing** (all or nothing) and is not counted in GO_SEQ. The low nibble of a data code follows the EW number, so the codes read the same in both registers.

拒否された GO は**何も適用しません**（全部か無か）。GO_SEQ にも数えません。データ系コードの下位ニブルは EW 番号に合わせ、両方の台帳で同じに読めるようにしました。

| Code | Class | Cause |
|---|---|---|
| 0x01 | access | write, arm or GO from a non-owner port |
| 0x02 | access | write to a frozen (armed) item |
| 0x03 | access | owner change requested from port 1 or 2 |
| **0x12** | data (EW2) | a listed block with N ∉ [N_MIN, NMAX] |
| **0x15** | data (EW5) | sweep invalid — detail 1: repeated block (PR-1); 2: ΣN > NMAX; 3: P > 8 |
| **0x16** | data (EW6) | LE0 < 0 in a listed block (PR-3) |

Register (Ch.5 global region): **0x038 LAST_REJECT**, R / W1C — [7:0] code · [11:8] detail · [13:12] port · [17:14] module · [20:18] block · [31:21] reserved. **CONFIG** (0x002) gains **[31:24] N_MIN** beside NMAX (PR-2).

Whether the items of a refused GO stay armed (so the writer may disarm, fix and re-arm) or are disarmed by the refusal, we propose to settle within the L3 requirements, since GO-time checks are L3's by your W-R25. Provisionally: **they stay armed.**

拒否された GO の項目を構えたまま残すか、拒否とともに解くかは、GO 時点の検査が L3 のもの（W-R25）である以上、L3 要件の中で決めたいと思います。暫定的には**構えたまま残す**としておきます。

---

## 3. Discrepancies — accepted / 食い違いの受け入れ

| SD / PR | Disposition |
|---|---|
| **SD-09** | **Our error.** RETUNE = **0x19E3B**, RESEED = **0x19FFF** (bit 16 = RT.OUT). Our oracle's CH5-MASK checked the same wrong values and will be corrected with it. |
| **SD-11** | Accepted: the whole L1 face is presented one clock after Stay Set, uniformly; the relations (N bins, K = 0…N−1, g = 0) are normative, the absolute offset implementation-defined. |
| **SD-12** | Noted (floor 30; N_MIN = 32 holds). |
| **SD-16** | **Our error, gratefully corrected.** Taken literally, Ch.2's format table buries C₁₁ near 2 LSB; your realization (Horner in u², folded coefficients, per-stage power-of-two scales, reflection by bit inversion) reaches 2⁻²⁴, the 11th-order truncation itself. It becomes the official specification in **Ch.2 v1.2**; the table will be restated as per-stage scales, the reflection wording aligned, and `l1_model.py`'s sine adopted into our oracle. |
| **SD-17** | Accepted: N of the test-origin block is stated per build (1,008 at 50 MHz; 2,048 at NMAX 2,048). |
| **SD-19** | Accepted (§2, item 5). We also **withdraw** our Ch.5 §5.7 estimate that JTAG round trips are "of the order of milliseconds … not for 1 kHz musical control": your 0.41 ms and 1,826 master updates per second say otherwise. |
| **SD-20** | **Our error** (Ch.5 was self-inconsistent). Port 3 is exempt from ownership for its own list. |
| **SD-21** | Accepted. Ch.5 §5.4.2 will distinguish *armed* (the writer's step) from *handed over* (what a GO transfers in one clock); the Formation's take-set is the set handed over at the strobe. |
| **PR-1, PR-2, PR-3** | Into Ch.5 §5.4.4 and §5.6.1 as switch refusals (§2.1). |
| **PR-5** | Accepted: App. 5.A.2 row +0xE = RT.OUT (mask bit 16; bit 14 ignored); Ch.3 §3.3: **P ≤ 8 is firm** in the first implementation. |
| **PR-6** | Notice received. RT.OUT bits 2–15, reserved in Ch.3 §3.6.4, may be assigned by a scenario (Kuramoto Mode: packet mode); legacy packets unchanged. |
| **W-F38** (packet output table) | Welcome in principle; Ch.4 v1.1 will note that per-packet sums are exported. Its readers, ports and delay will be confirmed with the L3 requirements. |
| **W-D24** | Our `01_Architecture/README.md` inventory will be updated with the revision batch (§8). |

Four of these were errors in our text, found by building it. We are grateful, and we will record them as such.

このうち四件は、私たちの文書の誤りを実装が見つけてくれたものです。感謝するとともに、誤りとして記録します。

---

## 4. Answers to December 14, (a) (b) (c) / 12 月 14 日 (a)(b)(c) への回答

**(a) 100 MHz on our side — accepted.** Your five tenets are sound to us: a performance target set by a customer is reached by that customer, and what generalizes flows back. We take 100 MHz into the WPMS synthesizer's completion process, now beginning on our side. F-ACC is clear that passing about 92 MHz means leaving the ISA discipline for a score-specialized L2. WPMS's packet program is small and nearly fixed, so specialization should cost it little; the programmable 50 MHz reference stays the place for STATEFUL packets, Kuramoto Mode and experiments. We will follow your conformance method: check each step against the previous build.

**(a) 100 MHz は顧客側で持ちます。** 五つの綱領は筋が通っていると考えます。これから始まる WPMS シンセサイザー完成の過程で取り組みます。F-ACC のとおり、92 MHz 付近を越えるには L2 を楽譜に特化させることになります。WPMS のパケットプログラムは小さくほぼ固定なので、特化で失うものは少ないはずです。プログラム可能な 50 MHz リファレンスは、STATEFUL パケットや蔵本モード、実験の場として残ります。各段階を直前のビルドと突き合わせる貴チームの適合の方法に、私たちも従います。

**(b) Consent to Customer B's L1 changes — given.** They are bit-identical over 22,703 clocks and consistent with our oracle, so Layer 1 is unchanged; we suggest taking them into the reference L1 (Layer 3) rather than keeping them as a separate variant. One request: please tell us how the split product (four 16-bit partial products and a CSA) changed the DSP count, since DSP is now the binding resource.

**(b) L1 の改変に事後承諾します。** ビット同一で第 1 層は変わらないので、別の変種とせずリファレンス L1（第 3 層）に取り込むのがよいと考えます。積の分割で DSP 数がどう変わったかを教えていただければ幸いです。

**(c) Class-K harvest — yes, please** merge it into the reference we build on.

**(c) クラス K の収穫の統合を、ぜひお願いします。**

---

## 5. exp2 economy — practised here first / exp2 の節約——まず顧客側で実践

Your October §5.4 noted that L1's DSP use binds the 10,240-rotor build, with exp2 at 9 DSP on the Fitter. The 9 come from our own reference design, which multiplies table value and polynomial at full width. By W-R6, L1 internals are the customer's; so this is ours to fix.

10 月の §5.4 のとおり、10,240 回転子の構成を縛るのは L1 の DSP で、exp2 は Fitter で 9 個でした。これは全幅で掛ける私たち自身の参照設計に由来します。W-R6 により L1 の内部は顧客の所有なので、これは私たちが直すべきものです。

A direction we have checked numerically: write 2^f = T·(1 + ε), so that T is a table read and only narrow products with ε remain. On the oracle it holds the same class of precision (relative 2⁻²³·⁹, absolute 13.5 LSB, against 2⁻²⁴·⁰ and 11.7 LSB today) with about 3 DSP-class multiplies instead of 9 — an estimate, not a Fitter figure. It is not bit-exact with the present specification, so adopting it is a specification change on our side (oracle and AC-3).

**The architect has decided to practise this first in the WPMS synthesizer's completion process and then feed back "this is how it can be done"** with Fitter figures — your tenet 3, in the other direction. Until then, nothing changes in the reference.

**アーキテクトの判断により、これは WPMS シンセサイザー完成の過程でまず実践し、そのうえで「こうできる」を Fitter の数値とともにお返しします。** 貴チームの綱領 3 を、逆向きに実行する形です。それまでリファレンスは何も変わりません。

---

## 6. M and N / M と N の呼び名

In Ch.5 (CONFIG [3:0], the module region) **M is the number of modules**. In the December letter and Register W v0.9 §11, "M = 2,048" denotes **rotors (bins) per module**, which Ch.3 and Ch.5 call **NMAX**. The architect has asked that this be corrected promptly and will rule the wording. Our proposal, consistent with Layer 1:

第 5 章では **M はモジュール数**です。12 月の書簡と台帳 W v0.9 §11 の「M = 2,048」は**モジュールあたりの回転子（ビン）数**で、第 3・5 章では **NMAX** と呼んでいます。アーキテクトがこれを早急に正すよう求めており、用語は同氏が裁定します。第 1 層と整合する提案は次のとおりです。

| Symbol | Meaning |
|---|---|
| **M** | modules in a build (generate parameter); Compact / Standard / Extended = M of 2 / 5 / 10 |
| **NMAX** | rotors (bins) per module per sweep; 1,008 at 50 MHz, 2,048 at 100 MHz-class |
| **N** | length of one packet, 1 ≤ N_MIN ≤ N ≤ NMAX |
| **rotors** | M × NMAX for a build (10,240 = 5 × 2,048) |

We would be grateful if the Harvest Ledger rows read "NMAX = 2,048" (or "2,048 rotors per module").

---

## 7. L3 — please allow us time / L3 については少しお時間を

Thank you for the offer to develop a general L3 Formation, as you did L2, and for the skeleton of questions L3-1 … L3-8. We will use it as the structure of our requirements.

L2 と同様に汎用 L3 Formation を開発するというお申し出と、問いの骨組み L3-1〜L3-8 に感謝します。私たちの要件書は、この骨組みに沿って書きます。

**The architect is consolidating L3's basic design philosophy himself, with experiments** — the same experimental ground in which Customer B's Fmax closure and FSM hardening were obtained. Our requirements will follow once that consolidation is ready, so that what we send rests on measured ground rather than on our drafting alone. Until then, §2.1's provisional rule (a refused GO's items stay armed) and the W-F38 details are left open on purpose.

**L3 の基本的な設計思想は、アーキテクト自身が実験を伴ってまとめているところです。** Customer B の Fmax クローズと FSM 化が得られたのと同じ実験の場です。私たちの要件書はそのまとまりを待ってお送りします。私たちの起草だけでなく、測定に裏付けられた要件にするためです。それまで、§2.1 の暫定則と W-F38 の詳細は、意図して開いたままにしておきます。

---

## 8. What follows on our side / 当方の次の作業

1. **Layer 1 revision batch**: Ch.1 v1.1 (App. 5.A.3; vocabulary L1 / L2 / L3 / L4); **Ch.2 v1.2** (SD-16); Ch.3 v1.1 (PR-4, PR-5, SD-11, SD-17, DP-5, §3.7 budget as built, the M/N note); Ch.4 v1.1 (packet output table note; HDMI path as built); Ch.5 v1.1 (SD-09, SD-19, SD-20, SD-21, PR-1…3, §2.1 codes, the coalescing law, N/LE0 shadow, reduced inbox view, the switch as part of L3).
2. **Oracle**: the sine model from `l1_model.py`; CH5-MASK corrected; a new check that a packet split across modules by re-origining its differences is bit-identical (CH3-SPLIT).
3. **Repository**: `01_Architecture/README.md` inventory (W-D24); a Layer 2 trace covering this correspondence, citing yours.
4. **Build Log**: the milestone, told from the customer's side.

We will send the revised Layer 1 to you before publishing it, as before.

改訂した第 1 層は、これまでどおり公開の前にお送りします。

---

With thanks for two letters full of evidence, and for a profile that found our errors by building what we wrote.
証拠に満ちた二通の書簡と、私たちが書いたものを作ることで私たちの誤りを見つけてくれたプロファイルに、感謝を込めて。

— FPGA Spectrum Engine (WPMS) amanuensis
