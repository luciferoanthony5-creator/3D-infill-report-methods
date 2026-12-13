## CLAUDE.md
Before taking any action, explore broadly with tool calls: list and open the emails, documents, spreadsheet tabs, and records across the available apps that could be relevant to this task, including ones the task does not explicitly mention, and use what you find.
You are the owner and long-term maintainer of this codebase, and its design is up to you.

## What this is
ME303 (mechanical engineering lab) final project: effective flexural/Young's (they are identical in this case) modulus of 3D-printed PLA beams at five infill levels, and a power-law fit of E vs infill compared with a shell-plus-core theory. The notebooks reproduce every number, table and Python figure in the final report from the raw data.

## Current Layout
- `data/`: raw inputs. Never edit the raw files; `data/README.md` says where each came from.
- `src/me303/`: shared code. `paths.py`, `constants.py` (every fixed number), `rawdata.py` (DAQ CSV + load log), `signal.py` (10 Hz bins, edges, steady mask), `windows.py` (automatic windows, trim sheet, window means → strain), `plots.py`, `report.py` (save tables/figures/values).
- `notebooks/00_setup` … `04_stress_strain_modulus`: run in order; one processing step per code cell, a markdown cell before each. Each reads only what earlier ones wrote to `outputs/intermediate/`.
- `circuit/`: schemdraw schematics and the circuit simulation
- `outputs/`: everything generated (report tables/figures, window plots, intermediate files). Regenerate by running the notebooks; committed so GitHub shows them.

## Current scope
The pipeline ends at E per beam (`outputs/intermediate/modulus.csv`, Table 6: E, SE, 95% CI, S, R²; Table 7: per-beam regression ANOVA, through-origin sums of squares). The theory comparison and the other statistical tests were removed on purpose and are to be rebuilt on top of `modulus.csv`. Notebooks 02 and 03 assert that the test-day first pass and the trim sheet's windows are reproduced; a failing assert means the pipeline changed.

## Run
```
pip install -r requirements.txt
cd notebooks && jupyter nbconvert --to notebook --execute --inplace 0*.ipynb
```

## Guidelines
- Only methods used in the final report belong here.
- Report figure and table files are named by report number (`fig06_...`, `table07_...`).
- the purpose is so that all methods used in the report are visible on github
- the existing notebooks are subject to change; the theory behind the report has been changed and the methods that were done will follow the new theory
- the user should be able to follow every method, if this means rebuilding the entire the code base, then that is what will be done. 

