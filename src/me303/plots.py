"""Plots of the signal: the whole run (notebook 02) and each final window (notebook 03).

`run` is a dict with t, v (raw 100 Hz), tb, vb, steady (10 Hz signal) and excl
(logged disturbances). `r` is one row of the step table.
"""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.transforms import blended_transform_factory
from matplotlib.ticker import MultipleLocator

from .rawdata import hms
from . import constants as K

UE = "µε"
C_TRACE, C_RAW, C_UNST = "#333333", "#c8c8c8", "#d62728"
C_WIN, C_ZERO, C_DROP, C_EXCL = "#1f77b4", "#7f7f7f", "#9e9e9e", "#f0a030"
C_ON, C_OFF = "#2ca02c", "#9467bd"
WIN_SIZE = (15, 6.2)   # every window figure: same size, dpi and plot area
DPI = 130
WIN_MARGINS = dict(left=0.06, right=0.91, top=0.85, bottom=0.24)
STYLE = {"font.size": 11, "axes.titlesize": 12, "axes.labelsize": 11,
         "xtick.labelsize": 10, "ytick.labelsize": 10, "legend.fontsize": 9.5,
         "axes.spines.top": False, "axes.spines.right": False,
         "axes.grid": True, "grid.alpha": 0.25, "grid.linewidth": 0.6}


# ---------------------------------------------------------------- whole run
def plot_run(run, steps, path=None):
    """The whole record of one beam, with the detected edges and the automatic windows."""
    t0 = run["t"][0]
    m = lambda x: (np.asarray(x) - t0) / 60  # noqa: E731  minutes since the start of the record
    with plt.rc_context(STYLE):
        fig, ax = plt.subplots(figsize=(14, 4.8))
        ax.plot(m(run["t"]), run["v"], color=C_RAW, lw=0.4)
        ax.plot(m(run["tb"]), run["vb"], color=C_TRACE, lw=0.8)
        for _, s in steps.iterrows():
            ax.axvspan(m(s.load_a), m(s.load_b), color=C_WIN, alpha=0.25, lw=0)
            for a, b in ((s.pre_a, s.pre_b), (s.post_a, s.post_b)):
                ax.axvspan(m(a), m(b), color=C_ZERO, alpha=0.25, lw=0)
            ax.axvline(m(s.t_on), color=C_ON, lw=0.8)
            ax.axvline(m(s.t_off), color=C_OFF, lw=0.8)
            ax.text(m(s.t_on), 1.0, f" {s.lab}", transform=blended_transform_factory(ax.transData, ax.transAxes),
                    va="bottom", fontsize=9, color=C_TRACE)
        for e0, e1 in run["excl"]:
            ax.axvspan(m(e0), m(e1), color=C_EXCL, alpha=0.35, lw=0)
        ax.set_xlabel("time since start of record (min)"); ax.set_ylabel("AD620 output (V)")
        ax.set_title(f"{run['beam']}: whole run with the automatic windows", loc="left", pad=16)
        ax.legend(handles=[Line2D([], [], color=C_RAW, lw=1.5, label="raw 100 Hz"),
                           Line2D([], [], color=C_TRACE, lw=1.2, label="10 Hz means"),
                           Line2D([], [], color=C_ON, label="on-edge"), Line2D([], [], color=C_OFF, label="off-edge"),
                           Patch(color=C_WIN, alpha=0.4, label="load window"),
                           Patch(color=C_ZERO, alpha=0.4, label="zero windows"),
                           Patch(color=C_EXCL, alpha=0.4, label="logged disturbance")],
                  loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=7, frameon=False)
        fig.tight_layout()
        if path:
            fig.savefig(path, dpi=DPI)
    return fig


# ---------------------------------------------------------------- single windows
def _fine_x(a, x0, x1):
    """x axis readable to ~0.2 s: hairline grid every 0.2 s, medium every 1 s, heavy every 5 s."""
    a.set_xlim(x0, x1)
    a.xaxis.set_major_locator(MultipleLocator(1.0 if x1 - x0 <= 50 else 2.0))
    a.xaxis.set_minor_locator(MultipleLocator(0.2))
    a.tick_params(axis="x", which="major", labelsize=9, length=5)
    a.tick_params(axis="x", which="minor", length=2.5)
    a.grid(False, axis="x", which="both")
    for x in np.arange(np.ceil(x0 / 0.2) * 0.2, x1, 0.2):
        n = int(round(x / 0.2))
        c, w, z = (("#4a4a4a", 1.3, 0.6) if n % 25 == 0 else ("#7a7a7a", 0.75, 0.5) if n % 5 == 0
                   else ("#a6a6a6", 0.4, 0.4))
        a.axvline(x, color=c, lw=w, zorder=z)
    a.figure.canvas.draw()
    for t in a.get_xticklabels():   # bold the 5 s labels
        try:
            if abs(float(t.get_text().replace("−", "-")) % 5) < 1e-9:
                t.set_fontweight("bold")
        except ValueError:
            pass


def _value_tag(a, y, text, color):
    tr = blended_transform_factory(a.transAxes, a.transData)
    a.text(1.01, y, text, transform=tr, ha="left", va="center", fontsize=10.5, color=color,
           fontweight="bold", clip_on=False)


def _ylim(y, ref, pad_min):
    lo, hi = (np.percentile(y, 1), np.percentile(y, 99)) if len(y) else (ref, ref)
    pad = max(pad_min, 0.2 * (hi - lo))
    return min(lo, ref) - pad, max(hi, ref) + pad


def _trace(a, run, xa, xb, x0, yfun):
    t, v, tb, vb, steady = run["t"], run["v"], run["tb"], run["vb"], run["steady"]
    sr, s = (t >= xa) & (t <= xb), (tb >= xa) & (tb <= xb)
    a.plot(t[sr] - x0, yfun(v[sr]), lw=0.5, color=C_RAW, zorder=1)
    a.plot(tb[s] - x0, yfun(vb[s]), lw=1.0, color=C_TRACE, zorder=2)
    u = s & ~steady
    a.plot(tb[u] - x0, yfun(vb[u]), ".", ms=3.5, color=C_UNST, zorder=3)
    for e0, e1 in run["excl"]:
        if e1 > xa and e0 < xb:
            a.axvspan(max(e0, xa) - x0, min(e1, xb) - x0, color=C_EXCL, alpha=0.3, lw=0, zorder=0.1)


def _legend(a, extra):
    hand = [Line2D([], [], color=C_RAW, lw=1.5, label="raw 100 Hz"),
            Line2D([], [], color=C_TRACE, lw=1.2, label="10 Hz means"),
            Line2D([], [], marker=".", ls="", ms=8, color=C_UNST, label="not steady (left out of the mean)")]
    a.legend(handles=hand + extra, loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=3, frameon=False)


def plot_load_window(run, r, k, path):
    """One load window: strain (relative to the step's baseline) from 3 s before the
    on-edge to 3 s after the off-edge, with the averaging window and its mean."""
    ton, toff, eps = r.t_on, r.t_off, r.eps_ue
    cw = C_DROP if r.decision == "drop" else C_WIN
    with plt.rc_context(STYLE):
        fig, a = plt.subplots(figsize=WIN_SIZE)
        fig.subplots_adjust(**WIN_MARGINS)
        yf = lambda x: (x - r.V_baseline) * k  # noqa: E731
        _trace(a, run, ton - 3, toff + 3, ton, yf)
        a.axvspan(r.load_a - ton, r.load_b - ton, color=cw, alpha=0.18, lw=0, zorder=0.1)
        for x in (r.load_a, r.load_b):
            a.axvline(x - ton, color=cw, lw=2.0, ls="--", zorder=2)
        a.axvline(0, color=C_ON, lw=1.0, zorder=2)
        a.axvline(toff - ton, color=C_OFF, lw=1.0, zorder=2)
        a.plot([r.load_a - ton, r.load_b - ton], [eps, eps], color=cw, lw=2.4, zorder=4)
        a.axhline(eps, color=cw, lw=0.8, ls=":", zorder=1)
        _value_tag(a, eps, f"mean\n{eps:.1f} {UE}", cw)
        tb, vb = run["tb"], run["vb"]
        hold = (tb >= ton + 2) & (tb <= toff - 1)
        a.set_ylim(*_ylim(yf(vb[hold]), eps, 10.0))
        _fine_x(a, -3, toff - ton + 3)
        a.set_xlabel("time after load on (s)")
        a.set_ylabel(f"strain ({UE})")
        sub = [f"Load window {hms(r.load_a)} – {hms(r.load_b)}  "
               f"(+{r.load_a - ton:.1f} to +{r.load_b - ton:.1f} s after load on)"]
        note = []
        if not r.on_edge_found:
            note.append("on-edge not found: typed 'on' time used as load on")
        if r.decision == "drop":
            note.append("dropped in the trim sheet")
        if note:
            sub.append("; ".join(note))
        a.set_title(f"{r.beam}  |  {r.ttag}  |  {r.mass_g:.2f} g\n" + "\n".join(sub))
        _legend(a, [Patch(color=cw, alpha=0.3, label="averaging window"),
                    Line2D([], [], color=cw, lw=2.4, label=f"window mean = {eps:.1f} {UE}"),
                    Line2D([], [], color=C_ON, lw=1.0, label="load on (detected)"),
                    Line2D([], [], color=C_OFF, lw=1.0, label="load off (detected)")])
        fig.savefig(path, dpi=DPI)
        plt.close(fig)


def plot_zero_window(run, r, which, k, path):
    """One zero window (pre or post) with 10 s either side; y = strain relative to the
    window's own mean, so the mean line sits at 0."""
    ton, toff = r.t_on, r.t_off
    za, zb, z, nused = ((r.pre_a, r.pre_b, r.V_pre, r.n_pre) if which == "pre"
                        else (r.post_a, r.post_b, r.V_post, r.n_post))
    tb, vb = run["tb"], run["vb"]
    ctx = (tb >= za - 10) & (tb <= zb + 10)
    ref = z if np.isfinite(z) else float(np.median(vb[ctx]))
    yf = lambda x: (x - ref) * k  # noqa: E731
    with plt.rc_context(STYLE):
        fig, a = plt.subplots(figsize=WIN_SIZE)
        fig.subplots_adjust(**WIN_MARGINS)
        _trace(a, run, za - 10, zb + 10, ton, yf)
        a.axvspan(za - ton, zb - ton, color=C_ZERO, alpha=0.18, lw=0, zorder=0.1)
        for x in (za, zb):
            a.axvline(x - ton, color="#555555", lw=2.0, ls="--", zorder=2)
        for x, c in ((ton, C_ON), (toff, C_OFF)):
            if za - 10 <= x <= zb + 10:
                a.axvline(x - ton, color=c, lw=1.0, zorder=2)
        extra = [Patch(color=C_ZERO, alpha=0.3, label="zero window")]
        if np.isfinite(z):
            a.plot([za - ton, zb - ton], [0, 0], color=C_ZERO, lw=2.4, zorder=4)
            _value_tag(a, 0, f"mean\n{z:.4f} V", "#555555")
            extra.append(Line2D([], [], color=C_ZERO, lw=2.4, label=f"zero mean = {z:.4f} V"))
        if any(e1 > za - 10 and e0 < zb + 10 for e0, e1 in run["excl"]):
            extra.append(Patch(color=C_EXCL, alpha=0.35, label="logged exclusion"))
        extra.append(Line2D([], [], color=C_ON if which == "pre" else C_OFF, lw=1.0,
                            label="load on (detected)" if which == "pre" else "load off (detected)"))
        a.set_ylim(*_ylim(yf(vb[ctx]), 0.0, 10.0))
        _fine_x(a, za - 10 - ton, zb + 10 - ton)
        a.set_xlabel("time after load on (s)")
        a.set_ylabel(f"strain relative to zero mean ({UE})")
        label = "Pre-load zero window" if which == "pre" else "Post-load zero window"
        sub = f"{label} {hms(za)} – {hms(zb)}  ({zb - za:.1f} s, {nused * K.DT:.0f} s of steady data used)"
        if not np.isfinite(z):
            sub += "\nno steady data in this window: not used for the baseline"
        a.set_title(f"{r.beam}  |  {r.ttag}  |  {r.mass_g:.2f} g\n{sub}")
        _legend(a, extra)
        fig.savefig(path, dpi=DPI)
        plt.close(fig)


def window_figures(run, steps, k, folder):
    """Load, pre-zero and post-zero plot of every step of one beam, into folder/<beam>/."""
    lw, zw = folder / run["beam"] / "load_windows", folder / run["beam"] / "zero_windows"
    for p in (lw, zw):
        p.mkdir(parents=True, exist_ok=True)
    for _, r in steps.iterrows():
        stem = f"{r.beam}_{r.ftag}_{r.mass_g:.2f}g"
        plot_load_window(run, r, k, lw / f"{stem}_load.png")
        plot_zero_window(run, r, "pre", k, zw / f"{stem}_pre-zero.png")
        plot_zero_window(run, r, "post", k, zw / f"{stem}_post-zero.png")
