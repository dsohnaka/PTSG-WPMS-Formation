# Observation — Phase 7b-1 board check: 9/9 ok / 観測——Phase 7b-1 実機確認：9/9 ok

*CC0 · 2026-12-18 · SILICON (register read-back through the ISSP host path) · DE10-Nano, the 50 MHz image of main 8c62a83 (switch RH004; its fit: `quartus/2026-12-18_DE10_Nano_wpms_7b/`) · Quartus Prime Lite 23.1std.1 `quartus_stp`.*

*The architect programmed the image of the fit recorded the same day, reported that the test origin's Dirichlet kernel is generated normally, ran `host/wpms_phase7b_check.tcl` (18:21:14–18:21:16, 2 s) and sent `check_7b.log`. This is `reports/phase7b_switch.md` §4.*

*アーキテクトが当日のフィットのイメージを書き込み、試験原点のディリクレ核が正常に生成されていることを確かめてから、確認スクリプトを走らせた。*

## Input / 入力

- `check_7b.log`, kept as received (CRLF line ends). The console also showed one line on stderr, `TBBmalloc: skip allocation functions replacement in ucrtbase.dll: unknown prologue for function _msize`. This is an information message of the TBB memory allocator inside Quartus on Windows, not an error of the script.

## Expected / 期待値 (written 2026-12-17, §4)

- CONFIG `2003F081` (N_MIN 32).
- SWEEP with P = 9, armed, then GO: refused. LAST_REJECT `00000315` (code 0x15, detail 3, port 0); REJECT[0] + 1; GO_SEQ + 0; SWEEP_COMMIT still armed (`40000000`).
- OWNER written with its own value: SWEEP_COMMIT `00000000`.
- The staged sweep word put back; LAST_REJECT and REJECT[0] cleared to 0; SWEEP_ACTIVE unchanged.
- Every check line ends in `ok`; the sound does not change.
- The same transactions in RTL-SIM (`cosim_switch.py --case board7b`): 7 host writes, 13 host reads, 20/20 expectations.

## Observed / 観測値

| Check | Read | Expected | |
|---|---|---|---|
| CONFIG (N_MIN in [31:24]) | 2003F081 | 2003F081 | ok |
| GO with SWEEP P = 9 | the write answered `00000000 REFUSED` | refused | — |
| LAST_REJECT | 00000315 | 00000315 | ok |
| REJECT[0] − before | 1 (0 → 1) | 1 | ok |
| GO_SEQ − before | 0 (3 → 3) | 0 | ok |
| SWEEP_COMMIT (armed, frozen) | 40000000 | 40000000 | ok |
| SWEEP_COMMIT after OWNER = its own value (0) | 00000000 | 00000000 | ok |
| LAST_REJECT after W1C | 00000000 | 00000000 | ok |
| REJECT[0] after W1C | 00000000 | 00000000 | ok |
| SWEEP_ACTIVE (unchanged) | 00000001 | 00000001 | ok |

- **9 / 9 check lines `ok`, 0 `DIFFERENT`.** Quartus: "Evaluation of Tcl script … was successful", 0 errors, 0 warnings.
- The host path made **7 writes and 13 reads**, the counts of the RTL-SIM case `board7b`.
- GO_SEQ read 3 before the check. The image had seen GOs before the script ran; the check is on differences, so this does not matter.
- Sound: the architect reported the Dirichlet kernel as normal. A separate word on the sound after the script, and §4 step 3 (the GUI's "REJECT[0] +0 since connect"), were not reported.

## Verdict / 判定

- **§4 passed on silicon.**
  - The RH004 image is the one on the board: CONFIG carries N_MIN.
  - A GO whose sweep has P > 8 is refused at GO time with the customer's code 0x15 detail 3, recorded in LAST_REJECT (0x038) and counted in REJECT[0]. GO_SEQ does not advance, and the refused item stays armed and frozen.
  - A same-value OWNER write disarms it (SD-25).
  - LAST_REJECT and REJECT[0] clear on W1C, and SWEEP_ACTIVE is untouched throughout.
- **Silicon and RTL-SIM agree.** The board made the transactions of the RTL-SIM case `board7b`, and every check it made is among that case's 20 expectations, met there at both budgets.

**和文.**
- **§4 の実機確認に合格。** 9 行すべて `ok`。
  - 書き込まれているのは RH004 のイメージ。
  - P = 9 の掃引を含む GO は GO の時点で拒否される。LAST_REJECT は 0x315（コード 0x15、詳細 3、ポート 0）、REJECT[0] は +1、GO_SEQ は進まず、項目は armed のまま凍結される。
  - 同じ値の OWNER 書込みで解除される。W1C でクリアでき、SWEEP_ACTIVE は最後まで変わらない。
- ホストの書込み 7 回・読出し 13 回は RTL-SIM の `board7b` と同じで、実機の各確認は RTL-SIM でも満たされている。
- `TBBmalloc` の 1 行は Quartus 内部のメモリ管理ライブラリの情報メッセージで、エラーではない。
