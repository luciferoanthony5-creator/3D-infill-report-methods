# Data

All inputs to the analysis.

| Path | What it is | Source |
|---|---|---|
| `raw/infill_XXX/raw/*.csv` | Amplifier output voltage, 100 Hz, from FlexLogger (NI cDAQ-9170 + NI 9218, channel AI0). Columns: time stamp, volts. | Copied unchanged from the test PC, 2026-12-04. The `.tdms` copies hold the same data and are left out of the repository. |
| `raw/infill_XXX/load_log.csv` | Every event typed during the test: power on, bridge trim, `on`/`off` for each mass, corrections, exclusions. Times are PC clock (EST). | Typed live during the test. |
| `raw/infill_XXX/beam.json` | Raw file list and the design calibration (808 µε/V, for V_ex = 5.00 V). The analysis rescales to 816.2 µε/V (measured V_ex = 4.95 V). | Test day. |
| `raw/infill_XXX/decisions.json` | Steps dropped on the test day, with the reason (20% and 60% beams only). | Test day. |
| `raw/LAB_NOTES.md` | Notes on which runs are the final ones and what went wrong earlier that day. | Test day. |
| `first_pass_steps/infill_XXX_steps.csv` | Automatic windows and strains from the first analysis on 2026-12-04. Notebook 02 recomputes these from the raw data and stops if they differ; it is a check, not an input to the numbers. | Test-day analysis script (2026-12-04, not part of this repository). |
| `window_trim_sheet.xlsx` | The team's final keep / trim / drop decision and reason for every load and zero window. | Team review, 2026-12-08. |
| `beams.csv` | Infill, colour, mass, length, width b, depth h of each beam. | Lab measurements (scale and calipers); same values as the report's beam data table. |

Final runs used (all Trial = loads2, 2026-12-04): 20% 13:52:26, 40% 11:58:02, 60% 12:12:28, 80% 12:31:23, 100% 13:32:03.
Loads on every beam: 201.73, 251.83, 302.18, 352.54, 402.82, 453.21 g.
