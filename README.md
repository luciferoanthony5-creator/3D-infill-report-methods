# ME303 Final Project: flexural modulus of 3D-printed PLA beams vs infill

Five PLA beams (20%, 40%, 60%, 80%, 100% infill) were loaded at midspan in three-point bending with six masses each, and a strain gauge at midspan recorded the surface strain. This repository holds the raw data and the Jupyter notebooks that turn it, one visible step at a time, into **one effective flexural modulus E per beam**.

| Infill | E (GPa) | 95% CI (GPa) | R² |
|---|---|---|---|
| 20% | 1.071 | (1.020, 1.122) | 0.998 |
| 40% | 1.494 | (1.335, 1.653) | 0.992 |
| 60% | 2.021 | (1.915, 2.127) | 0.998 |
| 80% | 2.604 | (2.372, 2.835) | 0.994 |
| 100% | 2.919 | (2.578, 3.259) | 0.990 |

Each fit's regression ANOVA (Table 7) rejects E = 0 for every beam (P < 10⁻⁵). The comparison with theory and the remaining statistical tests are being redone and will start from `outputs/intermediate/modulus.csv`.

## The pipeline

```
raw DAQ voltage (100 Hz) + load log
  │  02  10 Hz bins → load edges → steady mask → automatic load / zero windows
  │      (checked against the first pass computed on the test day)
  ▼
automatic windows
  │  03  team's trim sheet: keep / trim / drop each window (with reasons)
  │      → final windows → drift-corrected strain  ε = k (V_load − V_baseline)
  ▼
strain at each load (Table 4)          k = 816.2 µε/V from the circuit (01)
  │  04  σ = 3PL / 2bh²  →  least-squares fit σ = E ε through the origin
  ▼
E per beam (Table 6), regression ANOVA (Table 7)
```

## Quick start (VS Code)

1. Install Python 3.12 or newer, VS Code, and the VS Code **Python** and **Jupyter** extensions.
2. Open this folder in VS Code, open a terminal and run:
   ```
   python -m venv .venv
   .venv\Scripts\activate            # Windows  (Mac/Linux: source .venv/bin/activate)
   pip install -r requirements.txt
   ```
3. Open `notebooks/00_setup.ipynb`, pick the `.venv` kernel (top right), and click **Run All**. Then run 01 to 04 in order.

To run everything from the terminal instead:
```
cd notebooks
jupyter nbconvert --to notebook --execute --inplace 0*.ipynb
```

## Notebooks

Each code cell is one processing step, and the text cell before it explains what it does and why.

| Notebook | What it does | Report items |
|---|---|---|
| `00_setup` | how to run; checks packages and input files; prints every constant | |
| `01_circuit_calibration` | amplifier gain, calibration k = 816.2 µε/V, RC filter, output range, schematics | Table 2, Figure 4 |
| `02_raw_signal_to_automatic_windows` | raw voltage → 10 Hz bins → load edges → steady mask → automatic windows; reproduces the test-day first pass | whole-run plots |
| `03_trimmed_windows_to_strain` | trim sheet → final windows → strain at each load; every window plotted | Figure 5, Table 4 |
| `04_stress_strain_modulus` | bending stress, fit σ = Eε, E per beam with SE, 95% CI, R²; regression ANOVA | Tables 1, 3, 5–7, Figures 6, 7 |

## Folder layout

```
data/            raw DAQ files, load logs, trim sheet, beam dimensions (see data/README.md)
src/me303/       shared code: rawdata, signal, windows, plots, constants, paths, report
notebooks/       00 to 04, run in order
circuit/         schematic (schemdraw) and circuit simulation scripts
outputs/
  figures/       report figures, circuit drawings, whole-run plots (runs/), every window plot (windows/)
  tables/        report tables as CSV
  intermediate/  files passed from one notebook to the next (automatic_windows.csv, signal_10hz/,
                 strain_steps.csv, modulus.csv, *.json)
```

## Where each report item comes from

| Report item | Output file | Notebook |
|---|---|---|
| Figure 4: circuit schematic | `outputs/figures/circuit/ME303_strain_gauge_schematic_labeled_120ohm.png` | 01 |
| Figure 5: example load window | `outputs/figures/fig05_example_load_window_60pct.png` | 03 |
| Figure 6: stress vs strain, all beams | `outputs/figures/fig06_stress_strain_all.png` | 04 |
| Figure 7: stress vs strain per beam (one image each) | `outputs/figures/fig07_stress_strain_20pct.png` … `fig07_stress_strain_100pct.png` | 04 |
| Table 1: applied loads | `outputs/tables/table01_applied_loads.csv` | 04 |
| Table 2: circuit components | `outputs/tables/table02_circuit_components.csv` | 01 |
| Table 3: beam data | `outputs/tables/table03_beam_data.csv` | 04 |
| Table 4: strain at each load | `outputs/tables/table04_strain.csv` | 03 |
| Table 5: bending stress | `outputs/tables/table05_stress.csv` | 04 |
| Table 6: E per beam | `outputs/tables/table06_per_beam_regression.csv` | 04 |
| Table 7: regression ANOVA per beam | `outputs/tables/table07_per_beam_anova.csv` | 04 |
