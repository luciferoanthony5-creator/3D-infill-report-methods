"""Every folder the project uses, relative to the repository root.

Nothing here depends on where the repository sits on your computer, so the
notebooks run the same on Windows, Mac or Linux.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]      # the repository folder
DATA = ROOT / "data"
RAW = DATA / "raw"                              # one folder per beam: raw/infill_XXX/
FIRST_PASS = DATA / "first_pass_steps"          # automatic windows computed on test day (used only as a check)
TRIM_SHEET = DATA / "window_trim_sheet.xlsx"    # the team's keep / trim / drop decision for every window
BEAMS_CSV = DATA / "beams.csv"                  # measured beam dimensions

OUT = ROOT / "outputs"
FIGS = OUT / "figures"
TABLES = OUT / "tables"
INTERMEDIATE = OUT / "intermediate"             # files passed from one notebook to the next
SIGNAL_10HZ = INTERMEDIATE / "signal_10hz"      # 10 Hz signal + steady flag of each run (notebook 02 -> 03)
RUN_FIGS = FIGS / "runs"                        # whole-run plot of each beam with its automatic windows
WINDOW_FIGS = FIGS / "windows"                  # every final load and zero window plot
CIRCUIT = ROOT / "circuit"

for _p in (FIGS, TABLES, INTERMEDIATE, SIGNAL_10HZ, RUN_FIGS, WINDOW_FIGS):
    _p.mkdir(parents=True, exist_ok=True)
