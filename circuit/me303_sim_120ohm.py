"""
ME303 strain gauge circuit simulation: 120 ohm gauge version.

Models the full signal chain on a single +5 V supply:
  beam theory -> gauge resistance -> quarter bridge (R_C = gauge nominal)
  -> AD620 as a 3-op-amp in-amp (A1/A2 internal limit 3.8 V, output 1.1-3.8 V)
  -> DAQ reading -> strain the DAQ reports (eps = 4 dV / (GF Vex G)).

Runs the 120 ohm design and the original 350 ohm design side by side, finds the
allowed zero (balance) window for TP+ - TP-, and writes the plots and a text
report next to this file.

Usage:
    pip install numpy matplotlib
    python me303_sim_120ohm.py
"""

from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(__file__).resolve().parents[1] / "outputs" / "figures" / "circuit"; OUT.mkdir(parents=True, exist_ok=True)

# ------------------------------------------------------------------ inputs
V_EX   = 5.0          # bridge excitation (V)
R_GAGE = 120.0        # nominal gauge resistance (ohm)  <-- the change
R_C    = 120.0        # completion resistor (ohm), matched to the gauge
R_REF  = 4700.0       # reference arm resistors (ohm)
R_POT  = 100.0        # balance pot (ohm)
GF     = 2.10         # gauge factor (packet 2.0-2.20)
R_G    = 100.0        # AD620 gain resistor (ohm)
R_FB   = 24700.0      # AD620 internal feedback resistors
G      = 1 + 2 * R_FB / R_G          # 495
A1_MAX = 3.8          # internal A1/A2 swing limit (V)
OUT_LO, OUT_HI = 1.1, 3.8            # AD620 output limits on 5 V, REF = 0 V
R_LEAD = 0.0          # round-trip lead resistance in series with the gauge (ohm)

# Beam
L, b, h = 0.180, 0.025, 0.012
t_side, t_top = 0.9e-3, 0.8e-3
E_S = 3e9
g = 9.81
INFILL = [0.2, 0.4, 0.6, 0.8, 1.0]
MASSES = np.round(np.arange(0, 2.01, 0.1), 2)

# Plan from the project record: 0 g plus 500-1500 g
PLAN_MAX = 1.5
SAT_V    = None   # filled in below (output where A1 saturates)


def beam_strain(m, infill, stiff_exp=1.0):
    """Surface strain at midspan for a centre load m (kg)."""
    bc, hc = b - 2 * t_side, h - 2 * t_top
    I = b * h**3 / 12
    Ic = bc * hc**3 / 12
    Is = I - Ic
    EI = E_S * Is + (infill**stiff_exp) * E_S * Ic
    return m * g * L * h / (8 * EI)


def v_b_for_zero(zero, r_g=R_GAGE, r_c=R_C, r_lead=R_LEAD):
    """Node B voltage that gives TP+ - TP- = zero with the beam unloaded."""
    v_a0 = V_EX * (r_g + r_lead) / (r_c + r_g + r_lead)
    return v_a0 - zero


def circuit(eps, zero, gf=GF, r_g=R_GAGE, r_c=R_C, r_lead=R_LEAD):
    """Return (TP+ - TP-, AD620 output, saturated flag) for a true strain."""
    v_b = v_b_for_zero(zero, r_g, r_c, r_lead)
    rg = r_g * (1 + gf * eps) + r_lead
    v_a = V_EX * rg / (r_c + rg)
    vd = v_a - v_b
    a1 = v_a + (R_FB / R_G) * vd
    a2 = v_b - (R_FB / R_G) * vd
    sat = False
    vout = a1 - a2
    if a1 > A1_MAX or a2 < 0.0:
        # A1 at its limit breaks the input stage feedback: the output sticks
        # at the level where A1 first saturated (about 2.6 V)
        vout, sat = G * (A1_MAX - V_EX / 2) / (1 + R_FB / R_G), True
    if vout < OUT_LO:
        vout, sat = OUT_LO, True
    if vout > OUT_HI:
        vout, sat = OUT_HI, True
    return vd, vout, sat


def pot_position(zero):
    """Fraction of the pot from lug 1 (top, BAL HI) to the wiper."""
    v_b = v_b_for_zero(zero)
    r_total = 2 * R_REF + R_POT
    r_below_wiper = v_b / V_EX * r_total - R_REF
    return 1 - r_below_wiper / R_POT


def daq_strain(dv):
    return 4 * dv / (GF * V_EX * G)


# ------------------------------------------------------------ saturation level
# Output where A1 hits 3.8 V (independent of the zero): a1 = V_A + 247 vd
vd_sat = (A1_MAX - V_EX / 2) / (1 + R_FB / R_G)
SAT_V = G * vd_sat

# --------------------------------------------------------- zero window search
def zero_window(r_g, worst=True):
    """Lowest zero that clears the floor, highest that keeps the 20% beam
    at PLAN_MAX below A1 saturation (worst case GF 2.20 and stiffness ~ infill^2)."""
    lo = OUT_LO / G                    # output exactly on the floor
    zs = np.arange(np.ceil(lo * 1e6) / 1e3, 6.0001, 0.001) * 1e-3
    hi = None
    for z in zs:
        gf_case = 2.20 if worst else GF
        e = beam_strain(PLAN_MAX, 0.2, 2.0 if worst else 1.0)
        _, v, sat = circuit(e, z, gf=gf_case, r_g=r_g, r_c=r_g)
        if not sat and v < SAT_V - 1e-9:
            hi = z
        else:
            break
    return lo, hi


report = []
P = report.append
P("ME303 strain gauge simulation: 120 ohm gauge")
P("=" * 60)
I_g = V_EX / (R_C + R_GAGE)
P(f"Gauge current {I_g*1e3:.2f} mA, gauge power {I_g**2*R_GAGE*1e3:.1f} mW "
  f"(350 ohm design: {V_EX/700*1e3:.2f} mA, {(V_EX/700)**2*350*1e3:.1f} mW)")
P(f"In-amp gain G = {G:.0f}; DAQ scale = {1/(GF*V_EX*G)*4*1e6:.0f} ue/V")
P(f"A1 saturates when the output reaches {SAT_V:.3f} V")
P("")

for label, rg in (("120 ohm", 120.0), ("350 ohm (original)", 350.0)):
    lo, hi = zero_window(rg, worst=True)
    lo_n, hi_n = zero_window(rg, worst=False)
    P(f"{label}: zero window TP+ - TP- = {lo*1e3:.2f} to {hi*1e3:.2f} mV (worst case), "
      f"{lo*1e3:.2f} to {hi_n*1e3:.2f} mV (as simulated)")
P("")

ZERO = 2.5e-3   # chosen balance
P(f"CHOSEN BALANCE: TP+ - TP- = +{ZERO*1e3:.1f} mV (acceptable +2.3 to +2.8 mV)")
_, v0, _ = circuit(0.0, ZERO)
P(f"  unloaded AD620 output = {v0:.3f} V")
P(f"  node A = {V_EX/2:.4f} V, node B = {v_b_for_zero(ZERO):.4f} V")
P(f"  pot position from lug 1 (Falstad 'po') = {pot_position(ZERO):.4f}")
P("")

# Plan table and worst-case check at 1500 g
P("20% beam at 1500 g, output (V):")
P(f"{'zero':>8} {'as sim':>8} {'GF 2.20':>8} {'infill^2':>9}")
for z in (2.3e-3, 2.5e-3, 2.8e-3, 3.0e-3):
    row = []
    for gf, ex in ((GF, 1), (2.20, 1), (GF, 2)):
        _, v, sat = circuit(beam_strain(1.5, 0.2, ex), z, gf=gf)
        row.append(f"{v:.2f}{'*' if (sat or v >= SAT_V - 1e-6) else ' '}")
    P(f"{z*1e3:>6.1f}mV {row[0]:>8} {row[1]:>8} {row[2]:>9}")
P("  (* = saturated)")
P("")

P("DAQ strain (ue, zero subtracted) at zero = 2.5 mV:")
P(f"{'mass':>6} " + " ".join(f"{int(f*100):>5}%" for f in INFILL))
results = {}
for f in INFILL:
    vs = []
    for m in MASSES:
        vd, v, _ = circuit(beam_strain(m, f), ZERO)
        vs.append(v)
    results[f] = np.array(vs)
for m in (0.5, 1.0, 1.5, 2.0):
    i = int(round(m * 10))
    P(f"{m:>5.1f}kg " + " ".join(
        f"{daq_strain(results[f][i]-results[f][0])*1e6:>6.0f}" for f in INFILL))
P("")

# 120 vs 350 difference
diff = max(abs(circuit(beam_strain(m, f), ZERO, r_g=120, r_c=120)[1]
               - circuit(beam_strain(m, f), ZERO, r_g=350, r_c=350)[1])
           for f in INFILL for m in MASSES)
P(f"Largest output difference 120 ohm vs 350 ohm over all beams/masses: {diff*1e6:.2f} uV")
P("")

# Sign check with a shunt across R_C (raises TP+, tension direction)
P("Sign check: 100 kOhm shunt across R_C (simulates tension):")
for rg in (120.0, 350.0):
    rs = 100e3
    rc_par = rg * rs / (rg + rs)
    dv = V_EX * rg / (rc_par + rg) - V_EX / 2
    P(f"  {rg:.0f} ohm: TP+ rises {dv*1e3:.2f} mV, output rises {G*dv:.2f} V, "
      f"equivalent strain {rg/(GF*(rg+rs))*1e6:.0f} ue")
P("")

# Lead resistance effect on a 120 ohm gauge
P("Lead resistance in series with the 120 ohm gauge (2-wire):")
for rl in (0.1, 0.2, 0.5):
    shift = V_EX * (120 + rl) / (240 + rl) - 2.5
    P(f"  {rl:.1f} ohm: balance shift {shift*1e3:+.2f} mV (trimmed out), "
      f"sensitivity loss {rl/(120+rl)*100:.2f}%, "
      f"drift {rl*0.00393/120/GF*1e6:.1f} ue/degC of lead temperature")

text = "\n".join(report)
(OUT / "me303_sim_120ohm_results.txt").write_text(text, encoding="utf-8")
print(text)

# ------------------------------------------------------------------- plots
COLORS = ["#7fb3ef", "#4f94e6", "#2a78d6", "#1d5cb0", "#0d3166"]
plt.rcParams.update({"font.size": 11, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.grid": True,
                     "grid.color": "#dddddd"})


def label_ends(ax, xs, ys_list):
    for f, ys, c in zip(INFILL, ys_list, COLORS):
        ax.text(xs[-1] + 0.05, ys[-1], f"{int(f*100)}%", va="center",
                color="#444444", fontsize=10)


# 1) DAQ voltage vs mass
fig, ax = plt.subplots(figsize=(10, 6))
for f, c in zip(INFILL, COLORS):
    slope = daq_strain(results[f][-1] - results[f][0]) / 2.0 * 1e6
    ax.plot(MASSES, results[f], "o-", color=c, lw=2, ms=5,
            label=f"{int(f*100)}% infill ({slope:.1f} µε/kg)")
ax.axhline(v0, ls="--", color="#444444", label=f"Zero level (unloaded): {v0:.3f} V")
label_ends(ax, MASSES, [results[f] for f in INFILL])
ax.set(xlabel="Mass (kg)", ylabel="V(daq) (V)", xlim=(0, 2.2))
ax.set_title("DAQ voltage vs. mass (120 Ω gauge, zero +2.5 mV)", loc="left")
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig(OUT / "me303_voltage_120ohm.png", dpi=150)

# 2) Strain as the DAQ shows it
fig, ax = plt.subplots(figsize=(10, 6))
strains = [daq_strain(results[f] - results[f][0]) * 1e6 for f in INFILL]
for f, c, s in zip(INFILL, COLORS, strains):
    ax.plot(MASSES, s, "o-", color=c, lw=2, ms=5, label=f"{int(f*100)}% infill")
label_ends(ax, MASSES, strains)
ax.set(xlabel="Mass (kg)", ylabel="Strain (µε)", xlim=(0, 2.2))
ax.set_title(f"Strain as the DAQ shows it ({4/(GF*V_EX*G)*1e6:.0f} µε/V), 120 Ω gauge",
             loc="left")
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig(OUT / "me303_strain_120ohm.png", dpi=150)

# 3) Effect of the zero
fig, axes = plt.subplots(1, 3, figsize=(15, 6), sharey=True)
for ax, z in zip(axes, (2.0e-3, 2.5e-3, 3.0e-3)):
    ax.axhspan(OUT_LO, SAT_V, color="#efeeea", zorder=0)
    ax.hlines([SAT_V, OUT_LO], 0, 2.08, color="black", lw=1.5)
    ax.text(0.03, SAT_V + 0.04, f"a1 saturates: {SAT_V:.1f} V", fontsize=9, color="#444")
    ax.text(0.03, OUT_LO - 0.06, f"floor {OUT_LO} V", fontsize=9, color="#444")
    ends = []
    for f, c in zip(INFILL, COLORS):
        vs, sats = [], []
        for m in MASSES:
            _, v, sat = circuit(beam_strain(m, f), z)
            vs.append(v)
            sats.append(sat or v >= SAT_V - 1e-6)
        vs = np.array(vs)
        ax.plot(MASSES, vs, "o-", color=c, lw=2, ms=4, label=f"{int(f*100)}% infill")
        ax.plot(MASSES[np.array(sats)], vs[np.array(sats)], "o", mfc="none",
                mec="black", ms=11, mew=1.5)
        ends.append(vs)
    label_ends(ax, MASSES, ends)
    _, vz, _ = circuit(0.0, z)
    ax.set_title(f"Zero = {z*1e3:.1f} mV\nstarts at {vz:.2f} V", loc="left")
    ax.set(xlabel="Mass (kg)", xlim=(0, 2.45), ylim=(0.9, 2.8))
axes[0].set_ylabel("V(daq) (V)")
h_, l_ = axes[0].get_legend_handles_labels()
h_.append(plt.Line2D([], [], marker="o", ls="", mfc="none", mec="black", ms=10))
l_.append("stuck at a limit")
fig.legend(h_, l_, loc="lower center", ncol=6, frameon=False)
fig.suptitle("Effect of the zero setting, 120 Ω gauge", x=0.01, ha="left")
fig.tight_layout(rect=(0, 0.07, 1, 1))
fig.savefig(OUT / "me303_zero_effect_120ohm.png", dpi=150)
print("Saved plots and me303_sim_120ohm_results.txt")
