"""Windows and strain: automatic windows (notebook 02), the trim sheet and the
final windows (notebook 03), and the window-mean → strain calculation both use.
"""
import numpy as np
import pandas as pd

from . import constants as K
from . import paths as P


# ---------------------------------------------------------------- strain from three windows
def window_mean(tb, vb, steady, a, b):
    """Mean of the steady 10 Hz bins with a <= t < b, and how many there were.
    NaN if fewer than MIN_BINS steady bins."""
    m = (tb >= a) & (tb < b) & steady
    n = int(m.sum())
    return (float(vb[m].mean()) if n >= K.MIN_BINS else np.nan), n


def strain(sig, k, load, pre, post):
    """Drift-corrected strain of one step.

    sig  (tb, vb, steady): the 10 Hz signal and steady mask
    load, pre, post: (start, end) absolute times of the three windows

    V_load, V_pre, V_post = window means. The baseline is the straight line through
    (pre-window centre, V_pre) and (post-window centre, V_post), read at the load-window
    centre; this removes slow drift. If one zero window has no steady data, the other
    is used alone. strain = k × (V_load − baseline).
    """
    tb, vb, steady = sig
    v_load, n_load = window_mean(tb, vb, steady, *load)
    v_pre, n_pre = window_mean(tb, vb, steady, *pre)
    v_post, n_post = window_mean(tb, vb, steady, *post)
    t_load, t_pre, t_post = (0.5 * (a + b) for a, b in (load, pre, post))
    if np.isfinite(v_pre) and np.isfinite(v_post):
        v_base = v_pre + (v_post - v_pre) * (t_load - t_pre) / (t_post - t_pre)
    else:
        v_base = v_pre if np.isfinite(v_pre) else v_post
    return dict(V_load=v_load, V_pre=v_pre, V_post=v_post, V_baseline=v_base,
                eps_ue=k * (v_load - v_base), n_load=n_load, n_pre=n_pre, n_post=n_post)


# ---------------------------------------------------------------- automatic windows (notebook 02)
def automatic_windows(steps, t_ready, t_end):
    """Default windows of every step, as absolute times.

    load  LOAD_START to LOAD_END s after the on-edge (ends 1 s before the off-edge if sooner)
    pre   PRE_LEN s ending PRE_GAP s before the on-edge (starts no earlier than POST_SKIP s
          after the previous off-edge)
    post  POST_LEN s starting POST_SKIP s after the off-edge (ends no later than PRE_GAP s
          before the next on-edge)
    """
    rows = steps.to_dict("records")
    out = []
    for i, s in enumerate(rows):
        ton, toff = s["t_on"], s["t_off"]
        prev_off = rows[i - 1]["t_off"] if i else t_ready - 1e9
        next_on = rows[i + 1]["t_on"] if i + 1 < len(rows) else t_end + 1e9
        load_a = ton + K.LOAD_START
        load_b = min(ton + K.LOAD_END, toff - 1.0)
        pre_a = max(ton - K.PRE_GAP - K.PRE_LEN, prev_off + K.POST_SKIP)
        pre_b = ton - K.PRE_GAP
        post_a = toff + K.POST_SKIP
        post_b = min(post_a + K.POST_LEN, next_on - K.PRE_GAP)
        out.append(dict(load_a=load_a, load_b=load_b, pre_a=pre_a, pre_b=pre_b, post_a=post_a, post_b=post_b))
    return pd.DataFrame(out, index=steps.index)


# ---------------------------------------------------------------- trim sheet (notebook 03)
def read_trim_sheet():
    """The team's decision for every window: keep, trim (new start/end) or drop.

    Times in the sheet are seconds relative to the step's on-edge. Rows of steps that
    were already dropped on test day carry already_dropped = yes and count as drop.
    Adds 'start' and 'end': the window that is finally used.
    """
    d = pd.read_excel(P.TRIM_SHEET)
    d = d[d["beam"].notna()].copy()
    d["action"] = d["action"].fillna("").astype(str).str.strip().str.lower()
    d["already_dropped"] = d["already_dropped"].fillna("").astype(str).str.strip().str.lower()
    d.loc[(d["action"] == "") & (d["already_dropped"] == "yes"), "action"] = "drop"
    bad = d[~d["action"].isin(["keep", "trim", "drop"])]
    assert bad.empty, f"sheet rows without a keep/trim/drop action:\n{bad[['beam', 'trial', 'window']]}"
    d["reason"] = d["reason"].fillna("").astype(str).str.strip()
    trim = d["action"] == "trim"
    d["start"] = np.where(trim, d["new_start_s"], d["current_start_s"]).astype(float)
    d["end"] = np.where(trim, d["new_end_s"], d["current_end_s"]).astype(float)
    return d


def shared_target(s):
    """'also the pre-zero of trial3 (302.18 g)' -> 'trial3'."""
    if not isinstance(s, str) or "pre-zero of" not in s:
        return None
    return s.split("pre-zero of")[1].split("(")[0].strip()


def sheet_rows(sheet, beam, ftag):
    """The load, pre-zero and post-zero rows of one step.

    When two steps are close together, one zero window serves as the post-zero of the
    first and the pre-zero of the second. The sheet then has a single row (the first
    step's post-zero, with shared_with = 'also the pre-zero of ...'), whose times are
    relative to the first step's on-edge. Returns (load, pre, post, ftag the pre-zero
    times are relative to).
    """
    S = sheet[sheet["beam"] == beam]
    rs = S[S["trial"] == ftag]
    get = lambda w: rs[rs["window"] == w].iloc[0]  # noqa: E731
    load, post = get("load"), get("post-zero")
    if (rs["window"] == "pre-zero").any():
        return load, get("pre-zero"), post, ftag
    src = S[(S["window"] == "post-zero") & (S["shared_with"].map(shared_target) == ftag)]
    assert len(src) == 1, f"{beam} {ftag}: no pre-zero row found"
    pre = src.iloc[0]
    return load, pre, post, pre["trial"]
