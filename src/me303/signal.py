"""Signal steps of notebook 02: 10 Hz bins, load edges, steady mask.

Each function is one step and is explained in the notebook cell that calls it.
"""
import numpy as np
import pandas as pd

from . import constants as K


def bin10(t, v, dt=K.DT):
    """Average the raw samples in 0.1 s bins. Returns bin centre times and bin means."""
    k = np.floor((t - t[0]) / dt).astype(np.int64)
    n = int(k.max()) + 1
    s = np.bincount(k, v, n)
    c = np.bincount(k, None, n)
    ok = c > 0
    tb = t[0] + (np.arange(n) + 0.5) * dt
    return tb[ok], s[ok] / c[ok]


def contrast(vb, avg=K.EDGE_AVG, gap=K.EDGE_GAP):
    """D[i] = mean of the bins just after bin i  -  mean of the bins just before it.

    'Just after' is avg seconds starting gap seconds after bin i (and the mirror image
    before). D peaks where the signal steps up (load on) and dips where it steps down.
    """
    n = len(vb)
    nl, ng = int(round(avg / K.DT)), int(round(gap / K.DT))
    c = np.r_[0.0, np.cumsum(vb)]
    i = np.arange(n)
    a1, b1, a0, b0 = i + ng, i + ng + nl, i - ng - nl, i - ng
    ok = (a0 >= 0) & (b1 <= n)
    D = np.full(n, np.nan)
    D[ok] = (c[b1[ok]] - c[a1[ok]] - c[b0[ok]] + c[a0[ok]]) / nl
    return D


def find_edge(tb, vb, D, t_lo, t_hi, sign, min_dv):
    """Largest step of the right sign (+1 up, -1 down) between t_lo and t_hi.

    Returns the time the signal crosses half-way between the levels before and after
    the step, or None if the largest step is smaller than min_dv volts.
    """
    m = (tb >= t_lo) & (tb <= t_hi) & np.isfinite(D)
    if not m.any():
        return None
    idx = np.where(m)[0]
    j = idx[np.argmax(sign * D[idx])]
    if sign * D[j] < min_dv:
        return None
    pre = vb[(tb >= tb[j] - 3) & (tb < tb[j] - 0.5)].mean()
    post = vb[(tb > tb[j] + 0.5) & (tb <= tb[j] + 3)].mean()
    mid = 0.5 * (pre + post)
    w = np.where((tb >= tb[j] - 1.5) & (tb <= tb[j] + 1.5))[0]
    cross = w[sign * (vb[w] - mid) > 0]
    return float(tb[cross[0]] if len(cross) else tb[j])


def detect_edges(tb, vb, steps, k, t_ready, t_end):
    """Detected on- and off-edge of every step (NaN where none is found).

    Steps are searched in order. The on-edge is searched from ON_SEARCH around the typed
    'on', but not before 3 s after the previous off-edge; the off-edge from OFF_SEARCH
    around the typed 'off', but not before 8 s after this on-edge and not after 3 s
    before the next typed 'on'.
    """
    D = contrast(vb)
    t_ready = tb[0] if t_ready is None else t_ready
    t_end = tb[-1] if t_end is None else t_end
    on, off = [], []
    prev_off = t_ready
    rows = steps.to_dict("records")
    for i, s in enumerate(rows):
        min_dv = max(K.EDGE_MIN_V, K.EDGE_MIN_FRAC * s["mass_g"] / 1000 * K.EDGE_UE_PER_KG / k)
        next_on_typed = rows[i + 1]["t_on_typed"] if i + 1 < len(rows) else t_end
        lo = max(prev_off + 3, s["t_on_typed"] + K.ON_SEARCH[0])
        hi = min(s["t_off_typed"] - 5, s["t_on_typed"] + K.ON_SEARCH[1])
        t_on = find_edge(tb, vb, D, lo, hi, +1, min_dv)
        base = t_on if t_on is not None else s["t_on_typed"]
        lo = max(base + 8, s["t_off_typed"] + K.OFF_SEARCH[0])
        hi = min(next_on_typed - 3, s["t_off_typed"] + K.OFF_SEARCH[1])
        t_off = find_edge(tb, vb, D, lo, hi, -1, min_dv)
        prev_off = t_off if t_off is not None else s["t_off_typed"]
        on.append(np.nan if t_on is None else t_on)
        off.append(np.nan if t_off is None else t_off)
    return np.array(on), np.array(off)


def rolling_std(vb, length=K.STEADY_LEN):
    return pd.Series(vb).rolling(int(round(length / K.DT)), center=True, min_periods=5).std().to_numpy()


def steady_mask(tb, vb, steps, t_ready, t_end, excl):
    """True for bins where nobody is touching the beam.

    1. rolling standard deviation over STEADY_LEN seconds
    2. quiet reference q = its median over the unloaded part of the run (from 3 s before
       each on-edge to POST_SKIP s after each off-edge counts as loaded)
    3. steady = rolling std < STEADY_FACTOR × q
    4. logged disturbances (load log 'exclude' rows) are never steady
    Returns (steady, q).
    """
    rs = rolling_std(vb)
    t_ready = tb[0] if t_ready is None else t_ready
    t_end = tb[-1] if t_end is None else t_end
    loaded = np.zeros(len(tb), bool)
    for _, s in steps.iterrows():
        a = s.t_on_detected if np.isfinite(s.t_on_detected) else s.t_on_typed - 10
        b = s.t_off_detected if np.isfinite(s.t_off_detected) else s.t_off_typed + 5
        loaded |= (tb >= a - 3) & (tb <= b + K.POST_SKIP)
    unloaded = ~loaded & (tb >= t_ready) & (tb <= t_end)
    q = np.nanmedian(rs[unloaded]) if unloaded.sum() > 50 else np.nanmedian(rs)
    steady = rs < K.STEADY_FACTOR * q
    for x0, x1 in excl:
        steady &= ~((tb >= x0) & (tb <= x1))
    return steady, q
