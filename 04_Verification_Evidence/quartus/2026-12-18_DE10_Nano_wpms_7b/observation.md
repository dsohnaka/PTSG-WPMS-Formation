# Observation — the Phase 7b-1 build: timing met, the switch +37 ALMs / 観測——Phase 7b-1 のビルド：タイミング充足、スイッチ +37 ALM

*CC0 · 2026-12-18 · STA (Timing Analyzer) + Fitter · Quartus Prime Lite 23.1std.1 · revision `DE10_Nano_wpms` (50 MHz, clk_sys 30 % high, NMAX 1,008) · 5CSEBA6U23I7.*

*The architect compiled main 8c62a83 (PR #17: switch RH004; Core RH031p, Formation RH006 and the ROM unchanged) and sent the two reports on 2026-12-18. The Fitter's report is dated 18:17:20 and the Timing Analyzer's 18:17:44. The build has a SignalTap instance in it (`auto_signaltap_0`: 664.5 ALMs, 203 M10K, 1,662,976 bits), as the build of C2–C5 had. This is Phase 7b-1's **E11** (`reports/phase7b_switch.md` §1).*

*アーキテクトが main 8c62a83（PR #17）をコンパイルし、2026-12-18 に 2 つの報告を送ったもの。SignalTap 入り。Phase 7b-1 の E11 にあたる。*

## Input / 入力

- `DE10_Nano_wpms-Timing_Analyzer.rpt` and `DE10_Nano_wpms-Resource_Section.rpt`, kept as received. Neither holds a local path. The `x:\…` strings in the resource report are generate labels of the SignalTap IP, not paths.
- `ledger.md`, made from the resource report by `hw/tools/resource_ledger.py`.

## Expected / 期待値 (written 2026-12-17, §1 E11)

- Timing met at all corners; SYS_DUTY as today.
- The switch's ALMs reported with the delta: **tens of ALMs**. The new state is 8 + 8 FF of LE0 shadow, 21 FF of LAST_REJECT, and the code selection.
- Fit risk: the GO check was the switch's longest path (SD-22).

## Observed / 観測値

### Timing — multicorner worst-case slack, ns

The like-for-like comparison is the SignalTap build of 2026-10-04 (switch RH003, `quartus/2026-10-04_DE10_Nano_wpms_signaltap/`). The third fit (no SignalTap) is shown too.

| Clock | Setup | Hold | Min. pulse width | SignalTap build 2026-10-04: setup / hold / MPW | Third fit: setup / hold / MPW |
|---|---|---|---|---|---|
| clk_sys (`u_pll_sys` divclk) | **+0.425** | +0.054 | +4.540 | +0.557 / +0.076 / +4.540 | +0.978 / +0.042 / +4.544 |
| FPGA_CLK1_50 | +14.207 | +0.147 | +9.061 | +13.567 / +0.145 / +9.064 | +13.522 / +0.162 / +9.064 |
| altera_reserved_tck (JTAG; recovery +33.996, removal +0.463) | +3.094 | +0.169 | +18.136 | +3.084 / +0.168 / +18.136 | +3.530 / +0.169 / +18.220 |
| hdmi_tx_clk | +2.975 | +2.972 | — | +2.975 / +2.968 / — | +2.975 / +2.972 / — |
| pixel (`u_pll_pix` general[0]) | +6.958 | +0.194 | +5.787 | +7.422 / +0.195 / +5.787 | +7.081 / +0.176 / +5.787 |
| MCLK (`u_pll_aud`) | +73.960 | +0.176 | +39.877 | +74.015 / +0.175 / +39.885 | +75.685 / +0.175 / +39.883 |

clk_sys per corner:

| Corner | Setup | Hold | Fmax |
|---|---|---|---|
| Slow 1100 mV 85 °C | +0.917 | +0.247 | 52.4 MHz |
| Slow 1100 mV 0 °C | **+0.425** | +0.082 | 51.09 MHz |
| Fast 1100 mV 85 °C | +4.591 | +0.137 | — |
| Fast 1100 mV 0 °C | +4.739 | **+0.054** | — |

The design-wide TNS is 0.0 for every clock and every analysis. The report holds no path lists.

### Resources — Fitter, "ALMs needed", total (entity-only)

| Entity | This build (RH004, SignalTap in) | Third fit (RH003, no SignalTap) | Δ |
|---|---|---|---|
| **input switch `u_sw`** | **1,697.0 (1,648.4)** | 1,659.7 (1,611.2) | **+37.3 (+37.2)** |
| its comb. ALUTs | 2,597 (2,551) | 2,526 (2,480) | +71 |
| its registers | 1,498 (1,418) | 1,481 (1,400) | +17 (+18) |
| its M10K / bits | 4 / 15,360 | 4 / 15,360 | 0 |
| its ROM (TORG) | 48.6 | 48.5 | +0.1 |
| Formation | 7,447.0 | 7,048.0 | +399.0 |
| PTSG-Core | 477.2 | 500.9 | −23.7 |
| board top | 12,522.7 | 11,321.7 | +1,201.0 |

Device: 12,522 / 41,910 ALMs (30 %), 225 M10K of which SignalTap 203, 23 / 112 DSP. Full table: `ledger.md`.

## Verdict / 判定

- **E11 met: timing.** Every clock meets at every corner; TNS 0. clk_sys keeps **+0.425 ns** of setup slack (Slow 0 °C) and +0.054 ns of hold (Fast 0 °C). Its minimum pulse width is +4.540 ns, the value of both earlier builds, so SYS_DUTY (30 % high) is as before.
- **E11 met: tens of ALMs.** The switch grew by **+37 ALMs** (+71 ALUTs, +17 registers), against the Yosys ESTIMATE of +222 6-LUTs and +37 FF (`phase7b_switch.md` §5 item 5). Yosys overstated again, as on the third fit.
  - Quartus counts 17 more registers, not Yosys's 37. It may merge or pack some of them; the report does not say which.
- **The setup slack fell by 0.132 ns** against the like-for-like SignalTap build (+0.557 → +0.425). The fit risk of §1 E11 did not come true, but the summary cannot say which path set the 0.425 ns. Without SignalTap, the worst was MAC into `w_hi` (third fit); the switch's GO check was close behind it (SD-22). If a later change needs the margin back, the step written in §1 E11 is to register the LE0 lookup, as RH003 did for N; the check's meaning is not changed.
- **The other entities moved with the fit, not with the RTL.** Formation (+399) and Core (−24) were not changed. Their "ALMs needed" depends on the packing, which SignalTap's 664.5 ALMs change. Formation's ALUT count barely moved (8,130 → 8,134). Core's fell (800 → 753) with its RTL unchanged: a difference of synthesis or packing, not of the design.

**和文.**
- **E11 は期待どおり。**
  - 全クロック・全コーナーでタイミングを満たす。TNS はすべて 0。clk_sys はセットアップ +0.425 ns（Slow 0 °C）、ホールド +0.054 ns（Fast 0 °C）。最小パルス幅 +4.540 ns は従来どおりで、SYS_DUTY（30 %）も従来どおり。
  - スイッチは **+37 ALM**（ALUT +71、レジスタ +17）。期待の「数十 ALM」に入る。Yosys の見積り（+222 LUT）はやはり過大だった。
- 同じ SignalTap 入りのビルド（2026-10-04）と比べ、clk_sys のセットアップ余裕は 0.132 ns 減った。どの経路が 0.425 ns を決めたかは、この要約からは分からない。余裕を取り戻す必要が出たら、§1 E11 に書いたとおり LE0 の参照をレジスタ化する（検査の意味は変えない）。
- Formation と Core の増減は配置の違いによるもので、RTL は変わっていない。
