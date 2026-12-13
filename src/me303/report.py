"""Small helpers for saving report tables, figures and numbers in one place."""
import json
import pandas as pd
from . import paths as P


def save_table(df: pd.DataFrame, name: str) -> pd.DataFrame:
    """Write a report table to outputs/tables/<name>.csv and return it (so the notebook shows it)."""
    df.to_csv(P.TABLES / f"{name}.csv", index=False, encoding="utf-8-sig")
    return df


def save_fig(fig, name: str, dpi: int = 220):
    """Write a figure to outputs/figures/<name>.png."""
    path = P.FIGS / f"{name}.png"
    fig.savefig(path, dpi=dpi)
    return path


def save_values(values: dict, name: str):
    """Write the numbers a notebook produced to outputs/intermediate/<name>.json (read by later notebooks)."""
    with open(P.INTERMEDIATE / f"{name}.json", "w", encoding="utf-8") as f:
        json.dump(values, f, indent=1, default=float)


def load_values(name: str) -> dict:
    with open(P.INTERMEDIATE / f"{name}.json", encoding="utf-8") as f:
        return json.load(f)
