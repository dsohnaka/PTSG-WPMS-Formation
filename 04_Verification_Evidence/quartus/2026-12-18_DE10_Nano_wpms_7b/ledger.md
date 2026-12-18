## Resource ledger / 資源台帳 (Fitter "Resource Utilization by Entity"; class SILICON)

Core's format / Core の書式:

| Date | Revision | ALMs needed (full trim) | Core proper (entity-only) | Comb. ALUTs | Notes |
|---|---|---|---|---|---|
| 2026-12-18 | DE10_Nano_wpms (50 MHz, clk_sys 30 % high, SignalTap in): Core RH031p, Formation RH006, switch RH004, cfg RH003 | 477.2 | 432.2 | 753 (704) | inside WPMS (wpms_l2_top), score wpms_r1d, ISMCE port included |

Per entity / 実体ごと — total (entity-only):

| Entity | ALMs needed | Comb. ALUTs | Registers | M10K | DSP | Block memory bits |
|---|---|---|---|---|---|---|
| board top (all) | 12522.7 (105.6) | 14736 (118) | 18267 (528) | 225 | 23 | 1721989 |
| wpms_system | 11418.9 (1.5) | 13760 (1) | 13930 (6) | 22 | 23 | 59013 |
| synthesizer (L2 + L1 + out) | 9440.2 (0.0) | 10979 (0) | 11831 (0) | 18 | 23 | 43653 |
| L2: Core + Formation + seq. | 8111.3 (3.5) | 8956 (12) | 9884 (0) | 13 | 3 | 35072 |
| PTSG-Core (RH031p) | 477.2 (432.2) | 753 (704) | 292 (223) | 4 | 0 | 32768 |
|   its instruction memory | 45.0 (0.0) | 49 (0) | 69 (0) | 4 | 0 | 32768 |
| Formation | 7447.0 (7447.0) | 8134 (8134) | 9238 (9238) | 9 | 3 | 2304 |
| sequencer | 183.6 (183.6) | 57 (57) | 354 (354) | 0 | 0 | 0 |
| L1 module | 907.6 (619.0) | 1411 (969) | 1549 (999) | 5 | 20 | 8581 |
|   its sine | 122.7 (115.7) | 170 (156) | 380 (372) | 1 | 7 | 286 |
|   its exp2 | 151.1 (143.7) | 243 (229) | 146 (137) | 2 | 9 | 7971 |
| output stage | 353.2 (353.2) | 524 (524) | 281 (281) | 0 | 0 | 0 |
| I2S master | 31.1 (31.1) | 31 (31) | 60 (60) | 0 | 0 | 0 |
| strobe sync | 36.9 (36.9) | 57 (57) | 57 (57) | 0 | 0 | 0 |
| input switch | 1697.0 (1648.4) | 2597 (2551) | 1498 (1418) | 4 | 0 | 15360 |
|   its ROM (TORG) | 48.6 (0.0) | 46 (0) | 80 (0) | 3 | 0 | 11264 |
| host bridge | 53.5 (53.5) | 26 (26) | 188 (188) | 0 | 0 | 0 |
| ISSP HOST | 61.8 (0.0) | 58 (0) | 108 (0) | 0 | 0 | 0 |
| ISSP STAT | 75.0 (0.0) | 23 (0) | 138 (0) | 0 | 0 | 0 |
| ISSP INSP | 59.8 (0.0) | 20 (0) | 108 (0) | 0 | 0 | 0 |
| ISSP BRD | 23.7 (0.0) | 23 (0) | 32 (0) | 0 | 0 | 0 |
| video carrier | 20.2 (20.2) | 38 (38) | 25 (25) | 0 | 0 | 0 |
| ADV7513 configurator | 143.3 (143.3) | 239 (239) | 140 (140) | 0 | 0 | 0 |
| PLL clk_sys | 0.0 (0.0) | 0 (0) | 0 (0) | 0 | 0 | 0 |
| PLL MCLK | 0.0 (0.0) | 0 (0) | 0 (0) | 0 | 0 | 0 |
| PLL pixel | 0.0 (0.0) | 0 (0) | 0 (0) | 0 | 0 | 0 |
| SignalTap | 664.5 (29.9) | 359 (2) | 3429 (506) | 203 | 0 | 1662976 |
| JTAG hub | 146.5 (0.5) | 199 (1) | 183 (0) | 0 | 0 | 0 |
