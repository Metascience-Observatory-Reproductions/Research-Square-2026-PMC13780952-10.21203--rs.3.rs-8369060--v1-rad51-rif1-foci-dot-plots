# rngdetect screen of the dot groups

Every dot group of at least 15 dots on the figure pages of the preprint PDF (pages 50-56, Figures 1-7) and of the supplementary PDF was screened with `rngdetect screen` (version 0.6.1, CPU) as a column of minus the PDF y coordinate in pt, rounded to 0.1 pt, in drawing order. The two whole-file runs (`main_figure_dots.csv`, `supplement_dots.csv`) stopped at the tool's 600 s per-file limit after finding exactly the groups that `replay.py` reproduces; every other group was then screened to completion in files of at most three columns (`main_NN.csv`, `supp_NN.csv`), and Figure S3O also with `--deep` (every indexed seed; `s3O_only.csv`), which stopped at the 600 s limit without a match. `s3O_plus_control.csv` adds Figure S3I NT as a positive control.

| output | mode | sequences | result |
|---|---|---|---|
| `main_00.csv` | standard | 3 | no match |
| `main_01.csv` | standard | 3 | no match |
| `main_02.csv` | standard | 3 | no match |
| `main_03.csv` | standard | 3 | no match |
| `main_04.csv` | standard | 3 | no match |
| `main_05.csv` | standard | 3 | no match |
| `main_06.csv` | standard | 3 | no match |
| `main_07.csv` | standard | 3 | no match |
| `main_08.csv` | standard | 3 | no match |
| `main_09.csv` | standard | 3 | no match |
| `main_10.csv` | standard | 3 | no match |
| `main_11.csv` | standard | 2 | no match |
| `main_figure_dots.csv` | standard | 188 | p52_x264_y466 [Figure 3]: numpy_legacy:uniform seed 42 draws 0-149; p52_x280_y495 [Figure 3]: numpy_legacy:uniform seed 42 draws 150-299 (stopped at the 600 s limit; hits found before it) |
| `s3O_only.csv` | deep | 2 | no match (stopped at the 600 s limit; hits found before it) |
| `s3O_plus_control.csv` | standard | 3 | p9_x271_y440 [Figure S3]: numpy_legacy:uniform seed 42 draws 0-149 |
| `supp_00.csv` | standard | 3 | no match |
| `supp_01.csv` | standard | 3 | no match |
| `supp_02.csv` | standard | 3 | no match |
| `supp_03.csv` | standard | 3 | no match |
| `supp_04.csv` | standard | 3 | no match |
| `supp_05.csv` | standard | 3 | no match |
| `supp_06.csv` | standard | 1 | no match |
| `supplement_dots.csv` | standard | 177 | p9_x271_y440 [Figure S3]: numpy_legacy:uniform seed 42 draws 0-149; p9_x503_y450 [Figure S3]: numpy_legacy:uniform seed 42 draws 0-149; p9_x288_y446 [Figure S3]: numpy_legacy:uniform seed 42 draws 150-299; p9_x287_y554 [Figure S3]: numpy_legacy:uniform seed 42 draws 150-299; p9_x521_y443 [Figure S3]: numpy_legacy:uniform seed 42 draws 150-299; p9_x270_y550 [Figure S3]: numpy_legacy:uniform seed 42 draws 78-149; p7_x504_y573 [Figure S1]: numpy_legacy:uniform seed 42 draws 60-89; p7_x523_y572 [Figure S1]: numpy_legacy:uniform seed 42 draws 90-119; p9_x270_y550 [Figure S3]: numpy_legacy:uniform seed 42 draws 43-57; p9_x270_y550 [Figure S3]: numpy_legacy:uniform seed 42 draws 7-19; p9_x270_y550 [Figure S3]: numpy_legacy:uniform seed 42 draws 33-39 (stopped at the 600 s limit; hits found before it) |

Columns of the split files:

| file | column | where |
|---|---|---|
| `main_00.csv` | `p50_x235_y340` | Figure 1 (preprint PDF p50), dots near x=235, y=340 pt |
| `main_00.csv` | `p50_x418_y342` | Figure 1 (preprint PDF p50), dots near x=418, y=342 pt |
| `main_00.csv` | `p50_x252_y317` | Figure 1 (preprint PDF p50), dots near x=252, y=317 pt |
| `main_01.csv` | `p50_x435_y313` | Figure 1 (preprint PDF p50), dots near x=435, y=313 pt |
| `main_01.csv` | `p51_x439_y410` | Figure 2 (preprint PDF p51), dots near x=439, y=410 pt |
| `main_01.csv` | `p52_x484_y592` | Figure 3 (preprint PDF p52), dots near x=484, y=592 pt |
| `main_02.csv` | `p52_x264_y585` | Figure 3 (preprint PDF p52), dots near x=264, y=585 pt |
| `main_02.csv` | `p52_x487_y489` | Figure 3 (preprint PDF p52), dots near x=487, y=489 pt |
| `main_02.csv` | `p52_x501_y589` | Figure 3 (preprint PDF p52), dots near x=501, y=589 pt |
| `main_03.csv` | `p52_x280_y593` | Figure 3 (preprint PDF p52), dots near x=280, y=593 pt |
| `main_03.csv` | `p52_x504_y481` | Figure 3 (preprint PDF p52), dots near x=504, y=481 pt |
| `main_03.csv` | `p53_x248_y143` | Figure 4 (preprint PDF p53), dots near x=248, y=143 pt |
| `main_04.csv` | `p53_x439_y135` | Figure 4 (preprint PDF p53), dots near x=439, y=135 pt |
| `main_04.csv` | `p53_x249_y527` | Figure 4 (preprint PDF p53), dots near x=249, y=527 pt |
| `main_04.csv` | `p53_x434_y521` | Figure 4 (preprint PDF p53), dots near x=434, y=521 pt |
| `main_05.csv` | `p53_x261_y149` | Figure 4 (preprint PDF p53), dots near x=261, y=149 pt |
| `main_05.csv` | `p53_x452_y146` | Figure 4 (preprint PDF p53), dots near x=452, y=146 pt |
| `main_05.csv` | `p53_x262_y532` | Figure 4 (preprint PDF p53), dots near x=262, y=532 pt |
| `main_06.csv` | `p53_x447_y530` | Figure 4 (preprint PDF p53), dots near x=447, y=530 pt |
| `main_06.csv` | `p55_x285_y557` | Figure 6 (preprint PDF p55), dots near x=285, y=557 pt |
| `main_06.csv` | `p55_x441_y385` | Figure 6 (preprint PDF p55), dots near x=441, y=385 pt |
| `main_07.csv` | `p55_x417_y121` | Figure 6 (preprint PDF p55), dots near x=417, y=121 pt |
| `main_07.csv` | `p55_x304_y533` | Figure 6 (preprint PDF p55), dots near x=304, y=533 pt |
| `main_07.csv` | `p55_x460_y361` | Figure 6 (preprint PDF p55), dots near x=460, y=361 pt |
| `main_08.csv` | `p55_x436_y153` | Figure 6 (preprint PDF p55), dots near x=436, y=153 pt |
| `main_08.csv` | `p55_x323_y551` | Figure 6 (preprint PDF p55), dots near x=323, y=551 pt |
| `main_08.csv` | `p55_x479_y375` | Figure 6 (preprint PDF p55), dots near x=479, y=375 pt |
| `main_09.csv` | `p55_x455_y112` | Figure 6 (preprint PDF p55), dots near x=455, y=112 pt |
| `main_09.csv` | `p55_x342_y543` | Figure 6 (preprint PDF p55), dots near x=342, y=543 pt |
| `main_09.csv` | `p55_x498_y375` | Figure 6 (preprint PDF p55), dots near x=498, y=375 pt |
| `main_10.csv` | `p55_x474_y149` | Figure 6 (preprint PDF p55), dots near x=474, y=149 pt |
| `main_10.csv` | `p56_x339_y144` | Figure 7 (preprint PDF p56), dots near x=339, y=144 pt |
| `main_10.csv` | `p56_x368_y141` | Figure 7 (preprint PDF p56), dots near x=368, y=141 pt |
| `main_11.csv` | `p56_x354_y127` | Figure 7 (preprint PDF p56), dots near x=354, y=127 pt |
| `main_11.csv` | `p56_x382_y126` | Figure 7 (preprint PDF p56), dots near x=382, y=126 pt |
| `supp_00.csv` | `p7_x430_y367` | Figure S1 (supplement p7), dots near x=430, y=367 pt |
| `supp_00.csv` | `p7_x252_y483` | Figure S1 (supplement p7), dots near x=252, y=483 pt |
| `supp_00.csv` | `p7_x448_y365` | Figure S1 (supplement p7), dots near x=448, y=365 pt |
| `supp_01.csv` | `p7_x269_y481` | Figure S1 (supplement p7), dots near x=269, y=481 pt |
| `supp_01.csv` | `p9_x502_y566` | Figure S3 (supplement p9), dots near x=502, y=566 pt |
| `supp_01.csv` | `p9_x520_y561` | Figure S3 (supplement p9), dots near x=520, y=561 pt |
| `supp_02.csv` | `p10_x230_y175` | Figure S4 (supplement p10), dots near x=230, y=175 pt |
| `supp_02.csv` | `p10_x247_y182` | Figure S4 (supplement p10), dots near x=247, y=182 pt |
| `supp_02.csv` | `p10_x264_y186` | Figure S4 (supplement p10), dots near x=264, y=186 pt |
| `supp_03.csv` | `p12_x256_y266` | Figure S6 (supplement p12), dots near x=256, y=266 pt |
| `supp_03.csv` | `p12_x275_y251` | Figure S6 (supplement p12), dots near x=275, y=251 pt |
| `supp_03.csv` | `p12_x294_y247` | Figure S6 (supplement p12), dots near x=294, y=247 pt |
| `supp_04.csv` | `p12_x313_y250` | Figure S6 (supplement p12), dots near x=313, y=250 pt |
| `supp_04.csv` | `p13_x439_y462` | Figure S7 (supplement p13), dots near x=439, y=462 pt |
| `supp_04.csv` | `p13_x435_y551` | Figure S7 (supplement p13), dots near x=435, y=551 pt |
| `supp_05.csv` | `p13_x457_y448` | Figure S7 (supplement p13), dots near x=457, y=448 pt |
| `supp_05.csv` | `p13_x449_y539` | Figure S7 (supplement p13), dots near x=449, y=539 pt |
| `supp_05.csv` | `p13_x476_y445` | Figure S7 (supplement p13), dots near x=476, y=445 pt |
| `supp_06.csv` | `p13_x464_y539` | Figure S7 (supplement p13), dots near x=464, y=539 pt |

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.
