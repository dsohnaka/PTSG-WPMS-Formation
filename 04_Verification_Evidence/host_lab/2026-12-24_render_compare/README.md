# The recording of 2026-12-22 before and after WaveLab's render / 12/22 の録音、WaveLab のレンダリング前と後

*CC0 · 2026-12-24 · Claude Code for the architect (Log #6, B2 supplement). **OUTSIDE WPMS.** Summary: `reports/lab_board.md` §10. Neither WAV is in the repository.*

**JA.** 12/22 の解析に使った `WPMS LAB 02.wav` は、WaveLab でレンダリングしたファイルだった。元の録音と全サンプルで比べた。レンダリングがしたことは、**全体に一つの利得(+0.001078 dB)を掛けて 24 bit に丸めただけ**。サンプルレート変換、ずれ、ディザー、フィルター、途中の変化は無い。main の解析(RH004)は、どちらのファイルでも全行が許容差内。

## Files

| Path | What |
|---|---|
| `compare_render.py`, `compare.md`, `.json` | headers, offset, clock slope, gain and residual, by take. Its limits for "changed" are at the top of the script: residual −100 dBFS, gain 0.01 dB, offset 0.05 sample. They were set before the original was available, but were not committed before it |
| `one_gain_check.py`, `one_gain.log` | is every rendered sample round(original × one gain)? And the gain of each take from every sample |
| `selftest.log` | both scripts' self-tests: 10 cases (copy, cut, gain, dither, drift, limiter, an inserted sample, one channel's gain, 44.1 and 96 kHz sources) and 3 cases |
| `analysis_original/`, `analysis_rendered/` | the analysis of main (`d03c4d4`, `analyze_lab_recording.py` RH004, `--option B`, the `_with_origin.json` log) on each file |

## Reading `compare.md`

- Its phrase "noise-shaped dither, or a filter near the band's end" is only a guess from the residual's spectrum. `one_gain.log` settles it: neither. With a gain this near 1, the rounding error follows the signal and is not white.
- Its gains by take come from 1 s blocks every 2 s. Samples below 4,029 LSB (−66 dBFS) are left untouched by the rounding, so the quiet blocks of T1 read +0.00079 dB. From every sample T1 reads +0.001071 dB (`one_gain.log`).
