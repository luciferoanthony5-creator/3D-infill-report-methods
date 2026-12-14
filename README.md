# ME303 Final Project: flexural modulus of 3D-printed PLA beams vs infill

Five PLA beams (20%, 40%, 60%, 80%, 100% infill) were loaded at midspan in three-point bending with six masses each, and a strain gauge at midspan recorded the surface strain. This repository holds the raw data and the Jupyter notebooks that turn it, one visible step at a time, into **one effective flexural modulus E per beam**.

| Infill | E (GPa) | 95% CI (GPa) | R² | Theory (GPa) | % error |
|---|---|---|---|---|---|
| 20% | 1.211 | (1.023, 1.398) | 0.988 | 1.208 | +0.2 |
| 40% | 1.656 | (0.796, 2.516) | 0.877 | 1.399 | +18.4 |
| 60% | 2.177 | (1.673, 2.682) | 0.973 | 1.666 | +30.7 |
| 80% | 2.823 | (1.615, 4.030) | 0.913 | 2.051 | +37.6 |
| 100% | 2.744 | (1.114, 4.374) | 0.845 | 2.744 (sets E₁) | 0 |

E is the slope of an ordinary least-squares regression σ = b₀ + Eε (regression ANOVA for each beam in notebook 04). The theory is a shell-plus-core model, E = E₁(1 − Q) + E₂Q with E₂ = E₁φ/(3 − 2φ), with E₁ from the 100% beam (notebook 05). It agrees with the 20% beam and under-predicts the 40–80% beams. Two tests on the four test beams (20, 40, 60, 80%; the 100% beam sets E₁), both two-sided at α = 0.05 and both treating E₁ as exact:

- **Paired t-test**, H₀: mean(E_meas − E_pred) = 0. Mean difference 0.386 GPa, t = 2.33, df = 3, p = 0.102: do not reject H₀.
- **Core-efficiency factor k**, E_eff = E₁(1 − Q) + k·E₂,pred·Q, H₀: k = 1. Each beam gives k_i = E₂,back/E₂,pred; the least-squares k is their mean, k = 1.63 (SE 0.20), t = 3.09, df = 3, p = 0.054: do not reject H₀.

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
strain at each load                    k = 816.2 µε/V from the circuit (01)
  │  04  σ = 3PL / 2bh²  →  least-squares regression σ = b₀ + E ε
  ▼
E per beam, regression ANOVA
  │  05  shell-plus-core theory, % error table, measured vs theory plot,
  │      paired t-test, core-efficiency factor k test
  ▼
theory comparison
```

## Quick start (VS Code)

1. Install Python 3.12 or newer, VS Code, and the VS Code **Python** and **Jupyter** extensions.
2. Open this folder in VS Code, open a terminal and run:
   ```
   python -m venv .venv
   .venv\Scripts\activate            # Windows  (Mac/Linux: source .venv/bin/activate)
   pip install -r requirements.txt
   ```
3. Open `notebooks/00_setup.ipynb`, pick the `.venv` kernel (top right), and click **Run All**. Then run 01 to 05 in order.

To run everything from the terminal instead:
```
cd notebooks
jupyter nbconvert --to notebook --execute --inplace 0*.ipynb
```

## Notebooks

Each code cell is one processing step, and the text cell before it explains what it does and why.

| Notebook | What it does | Outputs |
|---|---|---|
| `00_setup` | how to run; checks packages and input files; prints every constant | |
| `01_circuit_calibration` | amplifier gain, calibration k = 816.2 µε/V, RC filter, output range, schematics | circuit components table, circuit schematic |
| `02_raw_signal_to_automatic_windows` | raw voltage → 10 Hz bins → load edges → steady mask → automatic windows; reproduces the test-day first pass | whole-run plots |
| `03_trimmed_windows_to_strain` | trim sheet → final windows → strain at each load; every window plotted | example load window, strain table |
| `04_stress_strain_modulus` | bending stress, regression σ = b₀ + Eε, E per beam with SE, 95% CI, R²; regression ANOVA | loads, beam data, stress, regression and ANOVA tables; stress–strain plots |
| `05_theory_comparison` | shell-plus-core prediction, measured vs predicted % error (E and E₂), paired t-test, core-efficiency k test | geometry, measured vs theory, t-test and k test tables; measured vs theory plot |

## Folder layout

```
data/            raw DAQ files, load logs, trim sheet, beam dimensions (see data/README.md)
src/me303/       shared code: rawdata, signal, windows, plots, constants, paths, report
notebooks/       00 to 05, run in order
circuit/         schematic (schemdraw) and circuit simulation scripts
outputs/
  figures/       report figures, circuit drawings, whole-run plots (runs/), every window plot (windows/)
  tables/        report tables as CSV
  intermediate/  files passed from one notebook to the next (automatic_windows.csv, signal_10hz/,
                 strain_steps.csv, modulus.csv, theory_comparison.csv, *.json)
```

## Where each output comes from

Tables and figures are named by content, not by report number, since the report's numbering may change.

| Output | File | Notebook |
|---|---|---|
| circuit schematic | `outputs/figures/circuit/ME303_strain_gauge_schematic_labeled_120ohm.png` | 01 |
| circuit and DAQ components | `outputs/tables/circuit_components.csv` | 01 |
| example load window | `outputs/figures/example_load_window_60pct.png` | 03 |
| strain at each load | `outputs/tables/strain_at_each_load.csv` | 03 |
| applied loads | `outputs/tables/applied_loads.csv` | 04 |
| beam data | `outputs/tables/beam_data.csv` | 04 |
| bending stress at each load | `outputs/tables/stress_at_each_load.csv` | 04 |
| E per beam (regression coefficients, fit statistics) | `outputs/tables/per_beam_regression.csv` | 04 |
| stress vs strain, all beams | `outputs/figures/stress_strain_all.png` | 04 |
| stress vs strain per beam (one image each) | `outputs/figures/stress_strain_20pct.png` … `stress_strain_100pct.png` | 04 |
| regression ANOVA per beam | `outputs/tables/per_beam_anova.csv` | 04 |
| theory geometry, φ and Q | `outputs/tables/theory_geometry.csv` | 05 |
| measured vs predicted, % error, E₂ % error, k_i | `outputs/tables/measured_vs_theory.csv` | 05 |
| measured E vs theory | `outputs/figures/measured_vs_theory.png` | 05 |
| paired t-test | `outputs/tables/paired_t_test.csv` | 05 |
| core-efficiency factor k test | `outputs/tables/k_test.csv` | 05 |
