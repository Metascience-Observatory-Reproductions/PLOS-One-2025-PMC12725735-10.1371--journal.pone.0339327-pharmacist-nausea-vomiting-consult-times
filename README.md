# Reproducing data in "Assessing community pharmacists’ responses to pregnancy-related nausea and vomiting: A national simulated patient study in Jordan" with a random number generator

**Summary**
- All **380 values** of the column `Consult_Time_sec` in the supplementary workbook (S1 File, sheet "Raw Data", cells Z2:Z381) are reproduced by NumPy's legacy generator after `np.random.seed(42)`: 378 equal `floor(normal(95, 20))`, and the other 2 equal 30, the column's minimum, where the draw is below 30.
- The paper presents the column as the measured length of each pharmacy visit: "the SP discreetly used a stopwatch function on a mobile phone". It does not say that any values were generated.
- The recipe is `normal(95, 20)`, taken after 7,500 other normal draws. The 7,500 are not accounted for, and no other column of the workbook is reproduced.
- No other column is reproduced. The workbook's counts equal the paper's Tables 1 and 2 and the grouped totals of Table 4, but the Table 3 dispensing-time row and the Table 4 rating counts differ from the workbook (see *Supporting observations*).

## Paper

Al Kubaisi K., Abdel-Qader D. H., Al Mazrouei N., Abduelkarem A. R., Dallal Bashi Y. H., Shara M. A. "Assessing community pharmacists’ responses to pregnancy-related nausea and vomiting: A national simulated patient study in Jordan." *PLOS One* 2025; 20(12): e0339327, published 23 December 2025.
[doi:10.1371/journal.pone.0339327](https://doi.org/10.1371/journal.pone.0339327) · [Europe PMC](https://europepmc.org/article/PMC/PMC12725735).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

The paper is a cross-sectional "simulated patient" study: two trained actors (SPs) visited 380 community pharmacies in Jordan and recorded what the pharmacist did. "Simulated" refers to these actors, not to the data. The supplementary file is listed as "S1 File Anonymized Dataset. (XLSX)"; the Data Availability statement reads "All relevant data are within the paper and its Supporting information files." `s1_file.csv` is the sheet "Raw Data" transcribed (380 rows × 32 columns, plus `Row`, the spreadsheet row number).

On the consultation time, the Methods (Data collection procedure and post-hoc consent) say: "To measure the consultation duration, the SP discreetly used a stopwatch function on a mobile phone, starting upon initiating the conversation with the pharmacist and stopping upon exiting. This duration was immediately recorded in the data collection form." Table 3 reports "Average Dispensing Time (Median, IQR)". The Methods mention random numbers only for choosing pharmacies ("a computer-generated random number sequence, created using the research randomizer function in the Statistical Package for the Social Sciences (SPSS)") and say the SPs "were randomly assigned to the selected pharmacies".

## Finding

```python
import numpy as np
np.random.seed(42)
np.random.normal(0, 1, 7500)              # 7,500 draws, not used by this column
t = np.random.normal(95, 20, 380)         # one draw per row, in row order
Consult_Time_sec = np.maximum(30, np.floor(t)).astype(int)
```

- **Range and shape.** One normal distribution (mean 95, SD 20) for all 380 rows in sheet order, regardless of `Scenario`. Published values run from 30 to 152.
- **The two lowest draws.** Rows 113 and 179 (draws 21.2 and 23.0) are published as 30, which is the minimum of the column. No other draw is below 37. Every other cell equals the floor of its draw.
- **Equivalent forms.** `int(t)`, and `round(normal(94.5, 20))`, give the same 380 values (`replay.py` checks both).
- **Stream position.** Normals 7,500–7,879 of the seed-42 stream; the earlier 7,500 are not accounted for (see *Not explained*).
- **The paper does not say the values were simulated.** The Methods describe a stopwatch.

`python replay.py` regenerates the column, writes `compare.csv`, exits non-zero on any mismatch and prints:

    Consult_Time_sec: 378 cells equal floor(draw)
    Consult_Time_sec: 2 cells equal the minimum 30 where the draw is below it

    380 of 380 Consult_Time_sec cells reproduced (378 as floor(draw), 2 held at the minimum of 30).

## Published vs generated values

| `Row` | `Consult_Time_sec` published | generated (as printed) | exact draw | rule |
|---|---|---|---|---|
| 2 | 129 | 129 | 129.513875 | floor |
| 3 | 97 | 97 | 97.4368892 | floor |
| 4 | 110 | 110 | 110.068349 | floor |
| 5 | 96 | 96 | 96.9965263 | floor |
| 6 | 81 | 81 | 81.6533323 | floor |
| 113 | 30 | 30 | 21.2326941 | minimum 30 |
| 179 | 30 | 30 | 22.9782979 | minimum 30 |
| 379 | 101 | 101 | 101.541447 | floor |
| 380 | 83 | 83 | 83.3587733 | floor |
| 381 | 102 | 102 | 102.980882 | floor |

The first five rows, rows 113 and 179 (the two draws below 30), and the last three rows.

`compare.csv` has all 380 rows (`generated` is the exact draw; `diff` is published − draw).

## Supporting observations (`python checks.py`)

1. **The column does not behave as the paper's Table 3 time row.** Table 3 gives "Average Dispensing Time (Median, IQR)" of 105s (75–140s) in Scenario 1, 80s (55–110s) in Scenario 2, 95s (65–130s) overall, p = 0.012. In the workbook, for the 254 rows with `Sold_Medicine` = 1, the medians are 94 (IQR 78.75–109.00), 98 (86.25–107.75) and 95 (80.25–108.75), and a Mann-Whitney test gives p = 0.168. Only the overall median, 95, agrees. Over all 380 rows: mean 94.67, SD 20.69.
2. **Tables 1 and 2 counts equal the workbook's.** All 12 rows (three counts each: Scenario 1, Scenario 2, overall) match the column sums of the `Asked_*`, `Sold_Medicine`, `Referred_Physician` and `NonPharma_Advice` columns. The demographic percentages in the Results text also match (female 65.8%, no maternal training 81.6%, independent 53.2%).
3. **Printed p-values in Table 1 differ from a chi-square test on the printed counts.** For example 0.017 (0.023 with continuity correction) against the printed 0.045 for the timing question, and 0.276 (0.333) against 0.315.
4. **Table 3 counts differ from the workbook's.** Among rows with `Sold_Medicine` = 1: adherence 149/72 in the workbook against 155/66 in the paper (both total 221), side effects 68 against 76, precautions 34 against 39. The counselling columns are also 1 in rows where no medicine was sold (adherence 110 of 126, dose 123 of 126).
5. **Table 4 counts differ from the workbook's, but their grouped totals agree.** For all six questions and both scenarios, ratings 4 + 5 and ratings 1 + 2 + 3 in the workbook equal the paper's "Large + Very large" and the sum of the other three columns. Example, Overall Satisfaction, Scenario 1: workbook 21/11/11/74/73, paper 3/9/31/98/49; both give 147 and 43. In the workbook ratings 4 and 5 are split almost evenly (|n4 − n5| ≤ 1 in all 12 cases); in the paper they differ by 27 to 65.
6. **Two text percentages differ from Table 4.** The Results say 73.7% (overall satisfaction) and 72.4% (usefulness) were "large" or "very large"; Table 4 and the workbook give 67.4% and 60.8%.
7. **No other column follows the normal stream.** Sliding the seed-42 normal stream over every other column (offsets 0–39,999), the largest correlation is |r| = 0.259, against r = 0.999 for `Consult_Time_sec` at offset 7,500.
8. **Table 5 cannot be rechecked.** The workbook has no "appropriate practice" column.

## Not explained

- **The 7,500 earlier draws.** `Consult_Time_sec` starts at normal draw 7,500. The 7,500 earlier draws are not found in any column: observation 7 finds no column correlated with the seed-42 normal stream above 0.26 over 40,000 offsets. 7,500 is not a multiple of 380.
- **Every other column.** None is reproduced by any generator we tried. `screen/rngdetect_screen_all_columns.json` is a CPU screen of all 32 columns against the main index (ordered, sorted and trend matchers; categorical columns coded as integers); its only hit is `Consult_Time_sec`. `search_shuffles.py` additionally tests whether any column is a `np.random.shuffle` of an array built from its own counts (the recipe of a related reproduction), at every start word 0–100,000; result in `screen/shuffle_search.txt` (284 combinations of column, scope and build order, 0 hits). Generators outside the main index, and procedures other than shuffling, are not excluded.
- **How the tables and the workbook relate.** The workbook agrees with Tables 1 and 2 and Table 4's grouped totals but not with Table 3's time row or Table 4's category counts. The files do not show which came first.
- **The floor and the minimum of 30.** The match needs `floor` and a lower bound of 30; the paper does not mention either.

## Open checks

- The original "structured electronic data collection form" entries are not among the supplementary files, so S1 File is the only source of the times available here.
- S1 File is titled "Anonymized Dataset"; the paper does not describe any step that would replace the times.
- Whether a different test (for example Fisher's exact test) accounts for the printed Table 1 p-values; only Pearson chi-square, with and without continuity correction, was computed.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match. It does not establish how or why the values entered the paper.

## Related reproductions

Three papers share authors with this one (matched by name, then by ORCID or University of Sharjah affiliation in the article XML).

- [Digital health literacy as a predictor of patient safety culture: evidence from a multi-centre study of Jordanian nurses](https://github.com/Metascience-Observatory-Reproductions/J-Pharm-Policy-Pract-2026-PMC13072690-10.1080--20523211.2026.2650578-nurse-survey-data) (*Journal of Pharmaceutical Policy and Practice* 2026, doi:10.1080/20523211.2026.2650578). Shared authors: Nadia Al Mazrouei, Khalid Al-Kubaisi, Derar H. Abdel-Qader, Abduelmula R. Abduelkarem, Moh'd Ahmad Shara (same University of Sharjah department; Al-Kubaisi's ORCID is the same in both articles). There a whole survey workbook is reproduced by one seed-123 NumPy program (shuffles of Table 1 counts, then normals with Table 3 means and SDs); here only one column is.
- [Evaluating liver type fatty acid binding protein as a diagnostic and prognostic biomarker in metabolic dysfunction-associated steatotic liver disease in pediatric patients](https://github.com/Metascience-Observatory-Reproductions/PLOS-One-2025-PMC12483236-10.1371--journal.pone.0333581-fasting-blood-sugar) (*PLOS One* 2025, doi:10.1371/journal.pone.0333581). Shared author: Nadia Al Mazrouei (University of Sharjah). Its fasting-blood-sugar column is also reproduced by seed-42 normal draws.
- Related flagged paper (no reproduction repo yet): Abdel-Qader D. H., Al-Kubaisi K. A., Al Mazrouei N., Ibrahim R., Alhusban A., "Assessing Knowledge, Attitudes, and Practices (KAP) related to green pharmacy among community and hospital pharmacists in Jordan", *BMC Medical Education* 2026, doi:10.1186/s12909-026-08600-5; shared authors Abdel-Qader, Al-Kubaisi and Al Mazrouei. Its screen flags survey columns matched by seeded normal generators.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

## Technical notes

- Legacy `RandomState` normals use the polar method on 53-bit doubles built from two 32-bit words each. The 7,500 earlier normals consume words 0–18,995 of the seed-42 stream and the 380 values take words 18,996–19,939.
- The detector found the block as `numpy_legacy:normal:even`, seed 42, stream position 7,500, with a least-squares fit of 94.51 + 20.00·z; the roundest map that reproduces every printed value is 95 + 20·z printed as `floor`.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | pone.0339327.s001.xlsx [Raw Data], column 'Consult_Time_sec' | `np.random.seed(42)`, then `np.random.normal(95, 20, 7880)` | — | 7500–7879 | 378 of 378 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `s1_file.csv` | S1 File, sheet "Raw Data", transcribed (`Row` = spreadsheet row) |
| `replay.py` | regenerates `Consult_Time_sec` with NumPy and compares every cell; writes `compare.csv` |
| `compare.csv` | published, generated and diff for every row |
| `checks.py` | recomputes the paper's tables and text figures from the workbook |
| `search_shuffles.py` | tests every other column as a `np.random.shuffle` of its own counts |
| `screen/` | `rngdetect` screen of all columns (`rngdetect_screen_all_columns.json`, input `all_columns_coded.csv`) and `shuffle_search.txt` |
| `requirements.txt` | `numpy`, `scipy` |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python search_shuffles.py   # optional, about 10 minutes
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding statement). "The author(s) received no specific funding for this work."
