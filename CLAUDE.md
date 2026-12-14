## CLAUDE.md
Before taking any action, explore broadly with tool calls: list and open the emails, documents, spreadsheet tabs, and records across the available apps that could be relevant to this task, including ones the task does not explicitly mention, and use what you find.
You are the owner and long-term maintainer of this codebase, and its design is up to you.

## What this is
ME303 (mechanical engineering lab) final project: effective flexural/Young's (they are identical in this case) modulus of 3D-printed PLA beams at five infill levels, and a power-law fit of E vs infill compared with a shell-plus-core theory. The notebooks reproduce every number, table and Python figure in the final report from the raw data.

## Current Layout
- `data/`: raw inputs. Never edit the raw files; `data/README.md` says where each came from.
- `src/me303/`: shared code. `paths.py`, `constants.py` (every fixed number), `rawdata.py` (DAQ CSV + load log), `signal.py` (10 Hz bins, edges, steady mask), `windows.py` (automatic windows, trim sheet, window means → strain), `plots.py`, `report.py` (save tables/figures/values).
- `notebooks/00_setup` … `05_theory_comparison`: run in order; one processing step per code cell, a markdown cell before each. Each reads only what earlier ones wrote to `outputs/intermediate/`.
- `circuit/`: schemdraw schematics and the circuit simulation
- `outputs/`: everything generated (report tables/figures, window plots, intermediate files). Regenerate by running the notebooks; committed so GitHub shows them.

## Current scope
- 04: E per beam from an ordinary least-squares regression σ = b₀ + Eε (not through the origin); regression coefficients and fit statistics table, per-beam regression ANOVA table (sums of squares about the mean). Output `outputs/intermediate/modulus.csv`.
- 05: shell-plus-core theory E = E₁(1 − Q) + E₂Q, E₂ = E₁φ/(3 − 2φ); E₁ = measured 100% beam, shell t_side 0.9 mm, t_skin 0.8 mm, φ from mass. Results section: measured vs predicted % error table and the measured vs theory plot. measured_vs_theory also has E₂ % error and k_i = E₂,back/E₂,pred. Statistics section, all four test beams (20–80%) only, never a variant without the 20% beam: paired t-test (H₀: mean of measured − predicted = 0, `paired_t_test.csv`) and core-efficiency k test (E = E₁(1 − Q) + k·E₂,pred·Q, k̂ = mean of k_i, H₀: k = 1, `k_test.csv`); both two-sided, α = 0.05, df = 3, and treat E₁ as exact.
- Notebooks 02 and 03 assert that the test-day first pass and the trim sheet's windows are reproduced; a failing assert means the pipeline changed.

## Run
```
pip install -r requirements.txt
cd notebooks && jupyter nbconvert --to notebook --execute --inplace 0*.ipynb
```

## Guidelines
- Only methods used in the final report belong here.
- Report figure and table files are named by content (`per_beam_regression.csv`, `stress_strain_all.png`), never by report number, since the report's numbering may change. Notebook text also refers to them by content.
- the purpose is so that all methods used in the report are visible on github
- the existing notebooks are subject to change; the theory behind the report has been changed and the methods that were done will follow the new theory
- the user should be able to follow every method, if this means rebuilding the entire the code base, then that is what will be done. 

