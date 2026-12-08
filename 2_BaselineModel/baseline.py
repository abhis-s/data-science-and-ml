"""Card 1 lag-free baseline model: historical mean per (Warengruppe, weekday, month)."""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

PREP_DIR = Path(__file__).resolve().parents[1] / "0_DataPreparation"
if str(PREP_DIR) not in sys.path:
    sys.path.insert(0, str(PREP_DIR))

from features import TRAIN_END, WARENGRUPPE_NAMES  # noqa: E402


@dataclass(frozen=True)
class Card1BaselineState:
    """Train-fitted lookup tables for the lag-free Card 1 baseline."""

    train_end: pd.Timestamp
    cell_means: dict[tuple[int, int, int], float]
    group_month_means: dict[tuple[int, int], float]
    group_means: dict[int, float]
    global_mean: float


def fit_card1_baseline(
    train_df: pd.DataFrame,
    train_end: pd.Timestamp = TRAIN_END,
    strict: bool = True,
) -> Card1BaselineState:
    """Fit hierarchical mean Umsatz lookup tables strictly on training rows."""
    dates = pd.to_datetime(train_df["Datum"])
    if strict and dates.max() > train_end:
        raise ValueError(
            f"Leakage guard triggered: max training date {dates.max().date()} exceeds {train_end.date()}."
        )

    work = pd.DataFrame(
        {
            "wg": train_df["Warengruppe"].astype(int),
            "wd": dates.dt.weekday.astype(int),
            "mo": dates.dt.month.astype(int),
            "umsatz": train_df["Umsatz"].astype(float),
        }
    )

    cell_means = {
        (int(k[0]), int(k[1]), int(k[2])): float(v)
        for k, v in work.groupby(["wg", "wd", "mo"])["umsatz"].mean().items()
    }
    group_month_means = {
        (int(k[0]), int(k[1])): float(v)
        for k, v in work.groupby(["wg", "mo"])["umsatz"].mean().items()
    }
    group_means = {
        int(k): float(v)
        for k, v in work.groupby("wg")["umsatz"].mean().items()
    }

    return Card1BaselineState(
        train_end=train_end,
        cell_means=cell_means,
        group_month_means=group_month_means,
        group_means=group_means,
        global_mean=float(work["umsatz"].mean()),
    )


def predict_card1(df: pd.DataFrame, state: Card1BaselineState) -> pd.Series:
    """Predict Umsatz using (Warengruppe, weekday, month) mean with hierarchical fallback."""
    dates = pd.to_datetime(df["Datum"])
    wgs = df["Warengruppe"].astype(int)
    wds = dates.dt.weekday.astype(int)
    mos = dates.dt.month.astype(int)

    preds = [
        state.cell_means.get(
            (wg, wd, mo),
            state.group_month_means.get(
                (wg, mo),
                state.group_means.get(wg, state.global_mean),
            ),
        )
        for wg, wd, mo in zip(wgs, wds, mos)
    ]
    return pd.Series(preds, index=df.index, dtype=float, name="Umsatz")


def compute_mape_report(df: pd.DataFrame, preds: pd.Series) -> dict:
    """Compute overall and per-Warengruppe validation MAPE, median APE, MAE, and bias."""
    actual = df["Umsatz"].astype(float)
    wgs = df["Warengruppe"].astype(int)
    signed_bias = preds - actual
    abs_err = signed_bias.abs()
    ape = abs_err / actual * 100.0

    mape_by_group: dict[str, float] = {}
    median_ape_by_group: dict[str, float] = {}
    mae_by_group: dict[str, float] = {}
    bias_by_group: dict[str, float] = {}
    n_by_group: dict[str, int] = {}

    for wg in sorted(WARENGRUPPE_NAMES):
        mask = wgs == wg
        if mask.any():
            mape_by_group[str(wg)] = round(float(ape.loc[mask].mean()), 4)
            median_ape_by_group[str(wg)] = round(float(ape.loc[mask].median()), 4)
            mae_by_group[str(wg)] = round(float(abs_err.loc[mask].mean()), 4)
            bias_by_group[str(wg)] = round(float(signed_bias.loc[mask].mean()), 4)
            n_by_group[str(wg)] = int(mask.sum())

    return {
        "n_val": int(len(df)),
        "overall_mape": round(float(ape.mean()), 4),
        "overall_median_ape": round(float(ape.median()), 4),
        "overall_mae": round(float(abs_err.mean()), 4),
        "mape_by_group": mape_by_group,
        "median_ape_by_group": median_ape_by_group,
        "mae_by_group": mae_by_group,
        "bias_by_group": bias_by_group,
        "n_by_group": n_by_group,
    }
