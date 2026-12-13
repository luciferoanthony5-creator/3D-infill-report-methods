"""
ME303 wooden pin board (panel #2): wiring as seen from the BACK of the panel.

Drawn with Schemdraw, same style as me303_schematic.py.

- Parts sit on a grid that keeps their real left/right/up/down order as seen
  from the back (the front engraving is mirrored left-to-right).
- Solid lines   = wires soldered on the panel (confirmed; these stay).
- Red dashed    = the Balance lug 1 wire, which must be unsoldered from the
                  Strain in centre pin and moved to BAL HI.
- Coloured tags = leads that leave the panel (they ran to the old breadboard
                  circuit) or front BNC cables. The tag text is the node in
                  the new circuit they connect to; the same tags appear on
                  ME303_strain_gauge_schematic_labeled.

Usage:
    pip install schemdraw matplotlib
    python me303_pinboard_schematic.py
"""

from pathlib import Path

import schemdraw
import schemdraw.elements as elm

OUT_NAME = "ME303_pinboard_schematic"
TITLE = "ME303 Pin Board #2: Wiring Seen From the Back"

# Node colours: identical in me303_schematic_labeled.py so tags match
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

# Grid (drawing units). Columns run left to right as seen from the back.
C0, C1, C2, C3, C4 = 0.0, 5.0, 10.5, 16.0, 22.0
R0, R1, R2, R3, R4 = 18.0, 13.5, 7.5, 3.5, 0.0     # rows, top to bottom

BOX_W, BOX_H = 3.2, 1.9
DASH = "--"


def text(x, y, s, size=10, halign="center", valign="center", color="black"):
    elm.Label().at((x - 0.1, y + 0.1)).label(
        s, fontsize=size, halign=halign, valign=valign, color=color)


def part(x, y, name, kind, pins, w=BOX_W, h=BOX_H):
    """Draw a part outline centred at (x, y) with named pins along its bottom.

    pins: list of pin names, left to right. Returns {pin: (x, y)}.
    """
    elm.Rect(corner1=(0, 0), corner2=(w, h)).at((x - w / 2, y - h / 2)).right()
    text(x, y + h / 2 + 0.35, name, size=10.5)
    text(x, y + 0.35, kind, size=8, color="#555555")
    out = {}
    n = len(pins)
    for i, p in enumerate(pins):
        px = x - w / 2 + w * (i + 1) / (n + 1)
        py = y - h / 2
        elm.Dot().at((px, py))
        text(px, py + 0.4, p, size=7.5, color="#555555")
        out[p] = (px, py)
    return out


def wire(*pts, dashed=False, color="black"):
    for a, b in zip(pts, pts[1:]):
        ln = elm.Line().at(a).to(b).color(color)
        if dashed:
            ln.linestyle(DASH)


def lead(pin, net, dx=1.6, dy=-0.9, note=None, below=False):
    """Off-panel lead: stub down by dy, across by dx, ending in a node tag."""
    x, y = pin
    end = (x + dx, y + dy)
    wire(pin, (x, y + dy), end, color=NET[net])
    t = elm.Tag().at(end).fill(NET[net]).color(NET[net])
    (t.right() if dx >= 0 else t.left())
    t.label(net, color="white", fontsize=8.5)
    if note:
        tx = end[0] + (1.0 if dx >= 0 else -1.0)
        text(tx, end[1] + (-0.6 if below else 0.6), note, size=7, color="#555555")


schemdraw.config(fontsize=10, lw=1.2, margin=0.6)

with schemdraw.Drawing(show=False) as d:

    # ------------------------------------------------ panel outline
    elm.Rect(corner1=(0, 0), corner2=(C4 - C0 + 7.4, R0 - R4 + 7.4)).at(
        (C0 - 3.4, R4 - 4.8)).right().linestyle(":")
    text((C0 + C4) / 2, R0 + 3.6, TITLE, size=15)
    text((C0 + C4) / 2, R0 + 2.95,
         "Back view (front engraving mirrored).  Pencil labels in quotes.",
         size=9, color="#555555")

    # ------------------------------------------------ LOW-PASS FILTER (top)
    pb   = part(C0 + 2.5, R1, "Perfboard", "tie point only", ["pad"], w=4.6)
    fo   = part(C2, R1, "\"Signal out\"", "BNC  (front: filter OUT)", ["ctr", "shell"])
    fi   = part(C3, R1, "\"Signal in\"", "BNC  (front: filter IN)", ["ctr", "shell"])
    knob = part(C4, R1, "\"10 kΩ knob\"", "pot", ["1", "W", "3"])
    lh   = part(C4, R0, "\"Low / High\"", "slide switch", ["A", "C", "B"])

    P1 = R1 - BOX_H / 2                       # pin level of the filter row
    # Shells: filter OUT shell - filter IN shell, and OUT shell - perfboard (black)
    wire(fo["shell"], (fo["shell"][0], P1 - 1.0), (fi["shell"][0], P1 - 1.0), fi["shell"])
    wire(fo["shell"], (fo["shell"][0], P1 - 0.5), (pb["pad"][0], P1 - 0.5), pb["pad"])
    elm.Dot().at((fo["shell"][0], P1 - 0.5))

    # Knob middle + end lug soldered together, then to filter OUT centre
    wire(knob["W"], (knob["W"][0], P1 - 0.4), (knob["3"][0], P1 - 0.4), knob["3"])
    elm.Dot().at((knob["W"][0], P1 - 0.4))
    text(knob["3"][0] + 0.9, P1 - 0.4, "lugs W + 3\nsoldered", size=7, color="#555555")
    wire((knob["W"][0], P1 - 0.4), (knob["W"][0], P1 - 1.6),
         (fo["ctr"][0], P1 - 1.6), fo["ctr"])

    # Filter IN centre -> knob end lug 1, and -> Low/High common lug
    wire(fi["ctr"], (fi["ctr"][0], P1 - 0.6), (knob["1"][0] - 0.0, P1 - 0.6), knob["1"])
    elm.Dot().at((fi["ctr"][0], P1 - 0.6))
    xm = (fi["ctr"][0] + BOX_W + knob["1"][0]) / 2
    wire((xm, P1 - 0.6), (xm, R0 - BOX_H / 2 - 0.9), (lh["C"][0], R0 - BOX_H / 2 - 0.9), lh["C"])
    elm.Dot().at((xm, P1 - 0.6))

    # Off-panel leads (to capacitors on the old breadboard)
    lead(lh["A"], "C LOW", dx=-1.6, dy=-0.4)
    lead(lh["B"], "C HIGH", dx=1.6, dy=-0.4)
    lead(pb["pad"], "GND", dx=-1.8, dy=-1.5, note="green lead")
    # Front BNC cables
    lead(fo["ctr"], "V_OUT", dx=-1.9, dy=-0.0, note="front cable from amp")
    lead(fi["ctr"], "FILT", dx=1.6, dy=-2.4, note="front cable → DAQ+", below=True)

    # ------------------------------------------------ STRAIN AMPLIFIER (bottom)
    tm   = part(C0, R2, "\"Test −\"", "banana, black", ["lug"], w=2.6)
    tp   = part(C1, R2, "\"Test +\"", "banana, red", ["lug"], w=2.6)
    ao   = part(C2, R3, "\"Signal out\"", "BNC  (amp output)", ["ctr", "shell"])
    si   = part(C3, R3, "\"Strain in\"", "BNC  (gauge)", ["ctr", "shell"])
    sw   = part(C4, R2, "\"1x / 500x\"", "slide switch", ["A", "C", "B"])
    bal  = part(C4, R3 - 0.6, "\"Balance\" \"100 Ω\"", "pot", ["1", "W", "3"])
    vn   = part(C0 + 0.6, R4, "\"5V out\"", "banana, black (−)", ["lug"], w=2.6)
    vp   = part(C1 + 0.6, R4, "\"5V in\"", "banana, red (+)", ["lug"], w=2.6)

    # Strain in shell - amp Signal out shell (black, soldered)
    wire(si["shell"], (si["shell"][0], R3 - 1.4), (ao["shell"][0], R3 - 1.4), ao["shell"])
    # Balance lug 1 to Strain in centre: wire to be REMOVED (unsolder at Strain in)
    yb = R3 - BOX_H / 2 - 2.6
    wire((bal["1"][0], yb), (si["ctr"][0], yb), (si["ctr"][0], si["ctr"][1] - 1.5),
         dashed=True, color="#c0392b")
    text((bal["1"][0] + si["ctr"][0]) / 2, yb - 0.35, "✗  unsolder from Strain in centre",
         size=7.5, color="#c0392b")

    # Off-panel leads (ran to the old breadboard)
    lead(tm["lug"], "TP−", dx=-1.6, dy=-0.9)
    lead(tp["lug"], "TP+", dx=1.6, dy=-0.9)
    lead(si["ctr"], "TP+", dx=-1.8, dy=-1.5, note="2 red leads")
    lead(ao["ctr"], "V_OUT", dx=-1.8, dy=-0.6)
    lead(ao["shell"], "GND", dx=0.9, dy=-3.2, note="black lead", below=True)
    lead(sw["A"], "GAIN 1", dx=-1.6, dy=-0.6)
    lead(sw["C"], "GAIN 2", dx=2.6, dy=-0.6)
    text(sw["B"][0] + 0.2, sw["B"][1] - 0.35, "unused", size=7, color="#555555")
    lead(bal["1"], "BAL HI", dx=0.0, dy=-2.6 + 0.0, note=None)
    lead(bal["W"], "TP−", dx=2.6, dy=-1.5)
    lead(bal["3"], "BAL LO", dx=1.8, dy=-0.6)
    lead(vn["lug"], "GND", dx=-1.6, dy=-0.6)
    lead(vp["lug"], "+5 V", dx=1.6, dy=-0.6)

    # Section captions
    text(C2 + 2.8, R0 + 1.0, "LOW-PASS FILTER", size=11)
    text(C2 + 2.8, R0 - 0.2,
         "Low/High common and knob lug 1 are on the \"Signal in\" jack, so the capacitor sits on that side\n"
         "(the build guide has it on OUT). Feed V_OUT into \"Signal out\" and take DAQ+ from \"Signal in\".",
         size=7.5, color="#a04000")
    text(C2 + 2.8, R2 + 2.0, "STRAIN AMPLIFIER", size=11)
    text((C0 + C4) / 2, R4 - 4.4,
         "RESOLDER BEFORE USE: unsolder the wire on Balance lug 1 from the Strain in centre pin "
         "and run it to BAL HI (bottom of the top 4.7 kΩ).\n"
         "ADD: solder a new lead to Balance lug 3 and run it to BAL LO (top of the bottom 4.7 kΩ). "
         "The pot then sits in the reference arm as designed, with its wiper (W) on TP−.",
         size=9, color="#c0392b")

    # Legend
    lx, ly = C0 - 2.6, R0 + 1.5
    wire((lx, ly), (lx + 1.2, ly))
    wire((lx, ly - 1.6), (lx + 1.2, ly - 1.6), dashed=True, color="#c0392b")
    text(lx + 1.4, ly - 1.6, "existing wire to remove", size=8, halign="left")
    text(lx + 1.4, ly, "soldered on panel (stays)", size=8, halign="left")
    text(lx, ly - 0.6, "Tag = free lead (old breadboard wire);", size=8, halign="left")
    text(lx, ly - 1.1, "text = node it lands on in the new circuit", size=8, halign="left")

    out = Path(__file__).resolve().parents[1] / "outputs" / "figures" / "circuit"; out.mkdir(parents=True, exist_ok=True)
    for ext in ("pdf", "svg", "png"):
        d.save(str(out / f"{OUT_NAME}.{ext}"), dpi=200)

print(f"Saved {OUT_NAME}.pdf / .svg")
