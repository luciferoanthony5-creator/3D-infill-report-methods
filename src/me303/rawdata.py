"""Read one beam's raw files: the DAQ voltage record and the load log.

Times are seconds since local midnight (EST), so the DAQ time stamps and the
times typed in the load log line up.
"""
import json
import numpy as np
import pandas as pd

from . import paths as P
from . import constants as K


def parse_hms(x):
    """'13:52:31.9' -> seconds since midnight."""
    h, m, s = str(x).split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def hms(s):
    """Seconds since midnight -> 'HH:MM:SS.s'."""
    s = float(s)
    return f"{int(s // 3600):02d}:{int(s % 3600 // 60):02d}:{s % 60:04.1f}"


def read_voltage(path):
    """FlexLogger CSV (time stamp, volts) -> t (s since midnight), v (V)."""
    d = pd.read_csv(path, encoding="utf-8-sig").dropna()   # FlexLogger ends each file with an empty row
    ts = pd.to_datetime(d.iloc[:, 0], format="%m/%d/%Y %H:%M:%S.%f")
    t = (ts - ts.dt.normalize()).dt.total_seconds().to_numpy()
    v = d.iloc[:, 1].to_numpy(float)
    return t, v


def read_load_log(path):
    """Load log -> (events table, one row per load step).

    A step is an 'on' row paired with the next 'off' row. A 'correction' row
    (note 'step=<n>') replaces the mass of step n. Rows are taken in time order.
    """
    ev = pd.read_csv(path, dtype=str, keep_default_na=False)
    ev["t"] = ev["pc_time"].map(parse_hms)
    ev = ev.assign(_s=ev["seq"].astype(int)).sort_values(["t", "_s"], kind="stable").drop(columns="_s")
    steps, cur = [], None
    for _, r in ev.iterrows():
        e = r["event"].strip().lower()
        if e == "on":
            cur = dict(n=len(steps) + 1, mass_g=float(r["mass_g"]), t_on_typed=r["t"], note=r["note"])
        elif e == "off" and cur is not None:
            cur["t_off_typed"] = r["t"]
            steps.append(cur)
            cur = None
        elif e == "correction":
            n = int(r["note"].split("step=")[1].split()[0])
            steps[n - 1]["mass_g"] = float(r["mass_g"])
            steps[n - 1]["note"] += f" | mass corrected to {r['mass_g']}"
    return ev, pd.DataFrame(steps)


def exclusions(ev):
    """'exclude' rows (note 'from=HH:MM:SS to=HH:MM:SS reason') -> [(t0, t1), ...]:
    stretches someone disturbed the beam; they are never used as data."""
    out = []
    for _, r in ev[ev["event"].str.lower() == "exclude"].iterrows():
        p = dict(x.split("=") for x in r["note"].split() if x.startswith(("from=", "to=")))
        out.append((parse_hms(p["from"]), parse_hms(p["to"])))
    return out


def event_time(ev, name):
    """Time of the last event called `name`, or None."""
    m = ev[ev["event"].str.lower() == name]
    return None if m.empty else float(m["t"].iloc[-1])


def trial_labels(steps):
    """Name each step by its place in the load list, so a redone load keeps its number.

    lab   '4' for trial 4; an earlier attempt of a redone load is '4*'; a mass not on
          the load list (the 60% beam's 876.4 g ceiling test) is 'test'.
    ftag  the name used in the trim sheet and the plot files: 'trial4', 'trial5_attempt1'.
    ttag  the same, written out for plot titles.
    """
    lab, ftag, ttag = [], [], []
    for _, r in steps.iterrows():
        hit = [i for i, m in enumerate(K.LOADS_G) if abs(m - r.mass_g) < 0.05]
        if not hit:
            lab.append("test"); ftag.append("test"); ttag.append("ceiling test (not on the load list)")
            continue
        num = hit[0] + 1
        same = steps[(steps.mass_g - r.mass_g).abs() < 0.05].n.tolist()
        if len(same) == 1:
            lab.append(str(num)); ftag.append(f"trial{num}"); ttag.append(f"trial {num}")
        else:
            k = same.index(r.n) + 1
            last = k == len(same)
            lab.append(f"{num}" if last else f"{num}*")
            ftag.append(f"trial{num}_attempt{k}")
            ttag.append(f"trial {num}" + (f" (redo, attempt {k} of {len(same)})" if last
                                         else f"* (attempt {k} of {len(same)}, redone)"))
    return steps.assign(lab=lab, ftag=ftag, ttag=ttag)


def load_beam(beam):
    """Everything recorded for one beam.

    Returns a dict: t, v (raw 100 Hz record), events (load log), steps (one row per
    load step, with trial labels), excl (logged disturbances), t_ready / t_end (the
    'ready' and 'stop' events, which bound the usable part of the run).
    beam.json lists the raw file(s); its k value (808 µε/V) is not used, see notebook 01.
    """
    d = P.RAW / beam
    meta = json.loads((d / "beam.json").read_text())
    parts = [read_voltage(d / f) for f in meta["raw"]]
    t = np.concatenate([p[0] for p in parts]); v = np.concatenate([p[1] for p in parts])
    o = np.argsort(t, kind="stable")
    ev, steps = read_load_log(d / "load_log.csv")
    return dict(beam=beam, t=t[o], v=v[o], events=ev, steps=trial_labels(steps),
                excl=exclusions(ev),
                t_ready=event_time(ev, "ready") or event_time(ev, "zero"),
                t_end=event_time(ev, "stop"))
