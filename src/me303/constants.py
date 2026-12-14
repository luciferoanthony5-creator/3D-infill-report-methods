"""Every fixed number the analysis uses, in one place.

Change a value here (or in data/beams.csv) and every notebook picks it up.
Notebook 00 prints all of them.
"""
import pandas as pd
from . import paths as P

BEAMS = ["infill_020", "infill_040", "infill_060", "infill_080", "infill_100"]

# ---------------------------------------------------------------- test setup
g = 9.80665          # m/s², standard gravity
L_SPAN = 180.0       # mm, distance between the two supports
LOADS_G = [201.73, 251.83, 302.18, 352.54, 402.82, 453.21]   # g, same six masses on every beam

# ---------------------------------------------------------------- circuit (notebook 01)
GF = 2.00            # gauge factor (BX120-5AA data sheet)
V_EX = 4.95          # V, bridge excitation measured at AD620 pin 7 (nominal 5 V)
R_G = 100.0          # Ω, AD620 gain resistor
R_FILTER = 10e3      # Ω, RC low-pass filter
C_FILTER = 10e-6     # F
F_SAMPLE = 100.0     # Hz, DAQ sampling rate (NI 9218)
V_CEILING = 1.7      # V, measured output ceiling of the amplifier
K_DESIGN = 808.0     # µε/V, design calibration (V_ex = 5.00 V) used on test day; stored in beam.json

# ---------------------------------------------------------------- signal processing (notebook 02)
DT = 0.1             # s, bin width: raw 100 Hz samples are averaged into 10 Hz bins

# Edge detection: the typed on/off time is only accurate to a few seconds, so the
# exact moment is found in the signal near it.
EDGE_AVG = 2.0       # s averaged on each side of a candidate edge
EDGE_GAP = 0.4       # s skipped on each side of the candidate edge (the RC filter smears the step)
ON_SEARCH = (-90.0, 10.0)    # s, search range for the on-edge, relative to the typed 'on'
OFF_SEARCH = (-60.0, 10.0)   # s, search range for the off-edge, relative to the typed 'off'
EDGE_UE_PER_KG = 245.0       # µε per kg, roughly the strain per kg of the stiffest beam;
EDGE_MIN_FRAC = 0.25         # an edge must be at least this fraction of that expected step ...
EDGE_MIN_V = 0.010           # ... and at least this many volts

# Steady mask: a bin is steady when the signal is as quiet as at zero load.
STEADY_LEN = 2.0     # s, length of the rolling standard deviation
STEADY_FACTOR = 3.0  # steady if rolling std < this × the median rolling std of the unloaded signal
MIN_BINS = 5         # a window needs at least this many steady bins to give a mean

# Automatic windows, in seconds relative to the detected load edges
LOAD_START = 5.0     # load window starts this long after the on-edge (beam settles) ...
LOAD_END = 25.0      # ... and ends this long after it (or 1 s before the off-edge, if sooner)
PRE_LEN = 20.0       # pre-zero window: this long ...
PRE_GAP = 2.0        # ... ending this long before the on-edge
POST_SKIP = 8.0      # post-zero window starts this long after the off-edge (unloading recovery) ...
POST_LEN = 20.0      # ... and lasts this long


# ---------------------------------------------------------------- printed shell (notebook 05)
# Bambu Studio, 0.4 mm nozzle: two outer walls and four top + four bottom layers of 0.2 mm.
T_SIDE = 0.9         # mm, side-wall thickness (two walls)
T_SKIN = 0.8         # mm, top and bottom skin thickness (4 layers × 0.2 mm)


def beams():
    """Measured beam table: infill, colour, mass, length, width b and depth h (lab measurements)."""
    return pd.read_csv(P.BEAMS_CSV)
