"""
ME303 strain gauge circuit (120 ohm gauge), LABELED with the pin board (panel #2) nodes.

Same circuit as me303_schematic.py. Coloured tags mark every node that is
wired to the pin board; the same tags appear on ME303_pinboard_schematic.
Nothing on the panel is connected in this drawing, only labelled.

Quarter-bridge strain gauge -> AD620 in-amp (single +5 V supply, REF at 0 V)
-> RC low-pass filter -> lab DAQ. Layout follows the hand-drawn schematic.

Usage:
    pip install schemdraw matplotlib
    python me303_schematic_labeled.py    # writes PDF and SVG next to this file

Change the component values in the VALUES block and re-run to redraw.
"""

from pathlib import Path

import schemdraw
import schemdraw.elements as elm

# ---------------------------------------------------------------- VALUES
TITLE    = "ME303 Strain Gauge Circuit (120 Ω gauge): Pin Board Nodes Labeled"
V_SUPPLY = "+5 V"
R_C      = "$R_C$\n120 Ω"
GAUGE    = "Gauge\n120 Ω"
R_TOP    = "4.7 kΩ"
POT      = "Pot 0–100 Ω\n(panel Balance)"
R_BOT    = "4.7 kΩ"
R_G      = "$R_G$\n100 Ω"
R_F      = "10 kΩ\n(panel knob)"
C_F      = "10 µF\n(on C LOW lead)"

OUT_NAME = "ME303_strain_gauge_schematic_labeled_120ohm"
# -----------------------------------------------------------------------

# Node colours: identical in me303_pinboard_schematic.py so tags match
NET = {
    "+5 V":    "#c0392b",
    "GND":     "#333333",
    "TP+":     "#e67e22",
    "TP−":     "#2471a3",
    "BAL HI":  "#16a085",
    "GAIN 1":  "#8e5a2b",
    "GAIN 2":  "#8e5a2b",
    "V_OUT":   "#1e8449",
    "FILT":    "#7d3c98",
    "C LOW":   "#c2185b",
    "C HIGH":  "#c2185b",
    "BAL LO":  "#0e6655",
}

# Column positions, left to right (drawing units)
X_SUP, X_GAUGE, X_REF = 0.0, 3.6, 7.2
X_RG = 11.6
X_IC_L, X_IC_R = 12.8, 22.2
X_P1, X_P2, X_P3, X_P4 = 13.9, 16.3, 18.7, 21.1   # pins 1-4 bottom; 8-5 directly above
X_REFGND = 23.2
X_FILT, X_DAQ = 26.0, 29.0

# Row positions
Y_TOP  = 7.0               # +5 V feed to pin 7, and OUT, both above the IC
Y_LOOP = 6.0               # R_G loop and REF lead
Y_RAIL = 5.0               # bridge excitation rail
Y_IC_T, Y_IC_B = 5.0, 2.0
Y_RG_B = 1.1
Y_TP   = 0.0               # TP+, TP- and DAQ+ share one level
Y_POT_T, Y_POT_B = 1.5, -1.5   # Balance pot ends; its wiper sits at Y_TP
Y_DAQN = -2.6
Y_GND  = -3.4              # bridge, supply and filter grounds
Y_ICGND = 0.9              # IC grounds
Y_LOW  = -5.2              # TP+ return below the bridge
Y_CAP  = -7.8              # section captions


def wire(*points):
    """Draw one polyline through the given (x, y) points."""
    for a, b in zip(points, points[1:]):
        elm.Line().at(a).to(b)


def text(x, y, s, size=11, halign="center", valign="center", color="black"):
    # Schemdraw places Label text 0.1 right of and 0.1 below the anchor; cancel that
    elm.Label().at((x - 0.1, y + 0.1)).label(s, fontsize=size, halign=halign,
                                             valign=valign, color=color)


schemdraw.config(fontsize=11, lw=1.3, margin=0.6)

with schemdraw.Drawing(show=False) as d:

    # ---------------- +5 V supply (long, positive plate faces the rail)
    elm.BatteryCell().at((X_SUP, Y_TP + 1.5)).down().toy(Y_TP - 1.5).label(
        V_SUPPLY, loc="top", ofst=0.3)
    wire((X_SUP, Y_TP - 1.5), (X_SUP, Y_GND))
    elm.Ground().at((X_SUP, Y_GND))

    # Rail to the bridge, and over the top to pin 7
    wire((X_SUP, Y_TP + 1.5), (X_SUP, Y_TOP), (X_P2, Y_TOP), (X_P2, Y_IC_T))
    wire((X_SUP, Y_RAIL), (X_REF, Y_RAIL))
    elm.Dot().at((X_SUP, Y_RAIL))
    elm.Dot().at((X_GAUGE, Y_RAIL))

    # ---------------- Gauge arm
    elm.Resistor().at((X_GAUGE, Y_RAIL)).down().toy(Y_TP).label(R_C, loc="bottom")
    elm.Dot().at((X_GAUGE, Y_TP))
    elm.ResistorVar().at((X_GAUGE, Y_TP)).down().toy(Y_GND).label(GAUGE, loc="bottom")
    elm.Ground().at((X_GAUGE, Y_GND))

    # ---------------- Reference arm (pot in series, as a variable resistor)
    elm.Resistor().at((X_REF, Y_RAIL)).down().toy(Y_POT_T).label(R_TOP, loc="bottom")
    pot = elm.Potentiometer().at((X_REF, Y_POT_T)).down().toy(Y_POT_B)
    text(X_REF + 0.75, Y_TP + 1.35, POT, size=10, halign="left")
    elm.Dot().at(pot.tap)                                   # wiper = node B (TP-)
    elm.Resistor().at((X_REF, Y_POT_B)).down().toy(Y_GND).label(R_BOT, loc="bottom")
    elm.Ground().at((X_REF, Y_GND))

    # ---------------- AD620 (pins 1-4 along the bottom, 8-5 along the top)
    elm.Rect(corner1=(0, 0), corner2=(X_IC_R - X_IC_L, Y_IC_T - Y_IC_B)).at(
        (X_IC_L, Y_IC_B)).right()
    text((X_IC_L + X_IC_R) / 2, (Y_IC_T + Y_IC_B) / 2, "AD620", size=13)

    for x, num, name in ((X_P1, "8", "$R_G$"), (X_P2, "7", "+$V_S$"),
                         (X_P3, "6", "$V_{OUT}$"), (X_P4, "5", "REF")):
        text(x, Y_IC_T - 0.4, name)
        text(x + 0.15, Y_IC_T + 0.28, num, size=10, halign="left")
    for x, num, name in ((X_P1, "1", "$R_G$"), (X_P2, "2", "V−\n−IN"),
                         (X_P3, "3", "V+\n+IN"), (X_P4, "4", "GND\n−$V_S$")):
        text(x, Y_IC_B + (0.6 if "\n" in name else 0.4), name)
        text(x + 0.15, Y_IC_B - 0.28, num, size=10, halign="left")

    # R_G across pins 1 and 8
    wire((X_P1, Y_IC_T), (X_P1, Y_LOOP), (X_RG, Y_LOOP))
    elm.Resistor().at((X_RG, Y_LOOP)).down().toy(Y_RG_B).label(R_G, loc="top")
    # R_G is NOT wired straight to pin 1: the panel 1x/500x switch closes this gap
    wire((X_P1, Y_IC_B), (X_P1, Y_RG_B))
    text((X_RG + X_P1) / 2, Y_RG_B + 0.35, "1x/500x switch", size=8, color="#555555")

    # TP- -> pin 2 (-IN);  TP+ -> pin 3 (+IN), routed below the bridge
    wire((X_REF + 0.72, Y_TP), (X_P2, Y_TP), (X_P2, Y_IC_B))
    x_l = (X_SUP + X_GAUGE) / 2
    wire((X_GAUGE, Y_TP), (x_l, Y_TP), (x_l, Y_LOW), (X_P3, Y_LOW), (X_P3, Y_IC_B))

    # Pin 4 (-Vs) and pin 5 (REF) to ground
    wire((X_P4, Y_IC_B), (X_P4, Y_ICGND))
    elm.Ground().at((X_P4, Y_ICGND))
    wire((X_P4, Y_IC_T), (X_P4, Y_LOOP), (X_REFGND, Y_LOOP), (X_REFGND, Y_ICGND))
    elm.Ground().at((X_REFGND, Y_ICGND))

    # ---------------- RC filter and DAQ
    wire((X_P3, Y_IC_T), (X_P3, Y_TOP), (X_FILT, Y_TOP), (X_FILT, Y_TP + 3.0))
    elm.Resistor().at((X_FILT, Y_TP + 3.0)).down().toy(Y_TP).label(R_F, loc="bottom")
    elm.Dot().at((X_FILT, Y_TP))
    elm.Capacitor().at((X_FILT, Y_TP)).down().toy(Y_DAQN).label(C_F, loc="bottom")
    elm.Dot().at((X_FILT, Y_DAQN))
    wire((X_FILT, Y_DAQN), (X_FILT, Y_GND))
    elm.Ground().at((X_FILT, Y_GND))
    for y, name in ((Y_TP, "DAQ+"), (Y_DAQN, "DAQ−")):
        wire((X_FILT, y), (X_DAQ, y))
        elm.Dot(open=True).at((X_DAQ, y)).label(name, loc="right")


    # ================= Pin board node tags (labels only, no connections)
    # Every tag starts at a node (a junction or component terminal). Tags that
    # share a node branch from one point on that node.
    def tail(pts, net):
        for p, q in zip(pts, pts[1:]):
            elm.Line().at(p).to(q).color(NET[net])

    def tag(end, net, side):
        t = elm.Tag().at(end).fill(NET[net]).color(NET[net])
        (t.right() if side == "right" else t.left())
        t.label(net, color="white", fontsize=9)

    def node(pt, color="black"):
        elm.Dot().at(pt).color(color)

    # +5 V: rail junction
    n = (X_SUP, Y_RAIL)
    tail([n, (X_SUP - 1.0, Y_RAIL)], "+5 V");               tag((X_SUP - 1.0, Y_RAIL), "+5 V", "left")
    # GND: supply ground node
    n = (X_SUP, Y_GND)
    node(n)
    tail([n, (X_SUP - 1.0, Y_GND)], "GND");                  tag((X_SUP - 1.0, Y_GND), "GND", "left")
    # TP+: node A (gauge / R_C junction)
    n = (X_GAUGE, Y_TP)
    tail([n, (X_GAUGE + 0.5, Y_TP), (X_GAUGE + 0.5, Y_TP + 0.55), (X_GAUGE + 0.8, Y_TP + 0.55)], "TP+")
    tag((X_GAUGE + 0.8, Y_TP + 0.55), "TP+", "right")
    # TP-: node B (pot / bottom 4.7 k junction)
    n = (X_REF + 0.72, Y_TP)                                 # pot wiper
    tail([n, (n[0], Y_TP - 0.55), (n[0] + 0.5, Y_TP - 0.55)], "TP−")
    tag((n[0] + 0.5, Y_TP - 0.55), "TP−", "right")
    # BAL HI: top 4.7 k / pot junction
    n = (X_REF, Y_POT_T)
    node(n, NET["BAL HI"])
    tail([n, (X_REF - 0.6, Y_POT_T)], "BAL HI");            tag((X_REF - 0.6, Y_POT_T), "BAL HI", "left")
    # BAL LO: bottom 4.7 k / pot lug 3 junction
    n = (X_REF, Y_POT_B)
    node(n, NET["BAL LO"])
    tail([n, (X_REF + 0.6, Y_POT_B)], "BAL LO");            tag((X_REF + 0.6, Y_POT_B), "BAL LO", "right")
    # GAIN 2: R_G bottom terminal;  GAIN 1: AD620 pin 1 lead
    n = (X_RG, Y_RG_B)
    node(n, NET["GAIN 2"])
    tail([n, (X_RG, Y_RG_B - 0.55), (X_RG - 0.4, Y_RG_B - 0.55)], "GAIN 2")
    tag((X_RG - 0.4, Y_RG_B - 0.55), "GAIN 2", "left")
    n = (X_P1, Y_RG_B)
    node(n, NET["GAIN 1"])
    tail([n, (X_P1, Y_RG_B - 0.55), (X_P1 + 0.4, Y_RG_B - 0.55)], "GAIN 1")
    tag((X_P1 + 0.4, Y_RG_B - 0.55), "GAIN 1", "right")
    # V_OUT: R_F top terminal
    n = (X_FILT, Y_TOP)
    node(n, NET["V_OUT"])
    tail([n, (X_FILT + 0.8, Y_TOP)], "V_OUT");               tag((X_FILT + 0.8, Y_TOP), "V_OUT", "right")
    # FILT and C LOW share the filter node: one branch point, two tails
    n = (X_FILT, Y_TP)
    bx = X_FILT - 0.7
    elm.Line().at(n).to((bx, Y_TP)).color(NET["FILT"])
    elm.Dot().at((bx, Y_TP)).color(NET["FILT"])
    tail([(bx, Y_TP), (bx, Y_TP - 0.9), (bx - 0.4, Y_TP - 0.9)], "FILT")
    tag((bx - 0.4, Y_TP - 0.9), "FILT", "left")
    tail([(bx, Y_TP - 0.9), (bx, Y_TP - 1.8), (bx - 0.4, Y_TP - 1.8)], "C LOW")
    tag((bx - 0.4, Y_TP - 1.8), "C LOW", "left")

    # Gauge note
    text(X_GAUGE + 0.5, Y_GND - 1.0, "Gauge plugs into Strain in BNC:\ncentre = TP+, shell = GND",
         size=8)

    kx, ky = X_SUP - 1.5, Y_CAP - 1.3
    text(kx, ky,
         "RESOLDER BEFORE USE: on the pin board, unsolder the Balance lug 1 wire from the Strain in centre pin "
         "and run it to BAL HI (bottom of the top 4.7 kΩ).\n"
         "ADD: solder a new lead to Balance lug 3 and run it to BAL LO (top of the bottom 4.7 kΩ). "
         "The wiper (W) goes to TP−.",
         size=9, halign="left", color="#c0392b")
    text(kx, ky - 1.2,
         "Coloured tags = nodes wired to the pin board; matching tags are on ME303_pinboard_schematic.",
         size=8.5, halign="left", color="#555555")
    text(kx, ky - 2.0,
         "120 Ω version: zero TP+ − TP− = +2.5 mV (OK +2.3 to +2.8 mV), about 1.24 V unloaded. "
         "Gauge and R_C each carry 20.8 mA / 52 mW: use a 1%, 1/4 W (or larger) R_C.",
         size=8.5, halign="left", color="#1e8449")

    # ---------------- Title and section captions
    text((X_SUP + X_DAQ) / 2, Y_TOP + 1.4, TITLE, size=15)
    for x, s in ((X_SUP, "Supply"), ((X_GAUGE + X_REF) / 2, "Quarter bridge"),
                 ((X_IC_L + X_IC_R) / 2, "Instrumentation amplifier"),
                 (X_FILT, "Low-pass filter to DAQ")):
        text(x, Y_CAP, s, size=11)

    out = Path(__file__).resolve().parents[1] / "outputs" / "figures" / "circuit"; out.mkdir(parents=True, exist_ok=True)
    for ext in ("pdf", "svg", "png"):
        d.save(str(out / f"{OUT_NAME}.{ext}"), dpi=200)

print(f"Saved {OUT_NAME}.pdf / .svg")
