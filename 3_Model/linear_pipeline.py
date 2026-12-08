"""Shared statsmodels OLS regression pipeline for Phase E (Cards 2-5 in 3_Model/).

Reuses 0_DataPreparation/features.py for leakage-safe feature construction and
2_BaselineModel/baseline.py for uniform MAPE/MAE/bias reporting.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[1]
PREP_DIR = ROOT / "0_DataPreparation"
BASE_DIR = ROOT / "2_BaselineModel"
for path in (PREP_DIR, BASE_DIR):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from baseline import compute_mape_report  # noqa: E402
from features import (  # noqa: E402
    SEASON_ORDER,
    TRAIN_END,
    WEEKDAY_ORDER,
    WeatherImputerState,
    build_all_features,
    fit_weather_imputer,
)


@dataclass(frozen=True)
class LinearCardConfig:
    """Declarative feature specification for a Phase E linear experiment card."""

    card_id: str
    title: str
    include_interactions: bool = False
    include_holidays: bool = False
    include_weather_regimes: bool = False


CARD_CONFIGS: dict[str, LinearCardConfig] = {
    "card2": LinearCardConfig(
        card_id="card2",
        title="Card 2: Core Linear Regression (OLS main effects)",
        include_interactions=False,
        include_holidays=False,
        include_weather_regimes=False,
    ),
    "card3": LinearCardConfig(
        card_id="card3",
        title="Card 3: Linear Regression + Weekday/Season x Warengruppe interactions",
        include_interactions=True,
        include_holidays=False,
        include_weather_regimes=False,
    ),
    "card4": LinearCardConfig(
        card_id="card4",
        title="Card 4: Best Linear Regression + Holidays, Silvester & School Breaks",
        include_interactions=True,
        include_holidays=True,
        include_weather_regimes=False,
    ),
    "card5": LinearCardConfig(
        card_id="card5",
        title="Card 5: Best Linear Regression (Card 3) + Weather Regimes & Missingness",
        include_interactions=True,
        include_holidays=False,
        include_weather_regimes=True,
    ),
}


@dataclass(frozen=True)
class FittedLinearCard:
    """Fitted OLS model, training imputer state, and exact training column order."""

    config: LinearCardConfig
    train_end: pd.Timestamp
    weather_state: WeatherImputerState
    feature_columns: list[str]
    model: sm.regression.linear_model.RegressionResultsWrapper
    n_train: int
    matrix_rank: int
    n_train_clipped_negatives: int


def _raw_design_frame(
    feat_df: pd.DataFrame, config: LinearCardConfig
) -> pd.DataFrame:
    """Construct unaligned design columns from engineered features (no constant added yet)."""
    cols: dict[str, pd.Series] = {}

    # Core main effects present in Card 2+
    wg_str = feat_df["Warengruppe"].astype(int).astype(str)
    for wg in ("2", "3", "4", "5", "6"):
        cols[f"wg_{wg}"] = (wg_str == wg).astype(float)

    wd_str = feat_df["weekday"].astype(str)
    for wd in WEEKDAY_ORDER[1:]:  # Monday is reference
        cols[f"wd_{wd}"] = (wd_str == wd).astype(float)

    mo_int = feat_df["month"].astype(int)
    for mo in range(2, 13):  # January is reference
        cols[f"month_{mo}"] = (mo_int == mo).astype(float)

    cols["KielerWoche"] = feat_df["KielerWoche"].astype(float)
    cols["Temperatur"] = feat_df["Temperatur"].astype(float)

    # Card 3: Calendar x Product-group interactions + cyclical day-of-year
    if config.include_interactions:
        cols["doy_sin"] = feat_df["doy_sin"].astype(float)
        cols["doy_cos"] = feat_df["doy_cos"].astype(float)

        for wg in ("2", "3", "4", "5", "6"):
            is_wg = (wg_str == wg).astype(float)
            for wd in WEEKDAY_ORDER[1:]:
                cols[f"wd_{wd}_x_wg_{wg}"] = ((wd_str == wd).astype(float)) * is_wg

        season_str = feat_df["season"].astype(str)
        for wg in ("2", "3", "4", "5", "6"):
            is_wg = (wg_str == wg).astype(float)
            for season in SEASON_ORDER[1:]:  # Winter is reference
                # Seasonal bread (wg=6) never sells in Spring or Summer; omit zero interactions.
                if wg == "6" and season in ("Spring", "Summer"):
                    continue
                cols[f"season_{season}_x_wg_{wg}"] = ((season_str == season).astype(float)) * is_wg

    # Card 4: Lag-free Schleswig-Holstein holidays & special days
    if config.include_holidays:
        for h_col in (
            "is_public_holiday",
            "is_day_before_holiday",
            "is_day_after_holiday",
            "is_bridge_day",
            "is_christmas_eve",
            "is_new_years_eve",
            "is_mothers_day",
            "is_school_holiday",
            "is_payday_window",
        ):
            cols[h_col] = feat_df[h_col].astype(float)

    # Card 5: Grouped WMO weather regimes (incl. 'missing') + clouds & wind
    if config.include_weather_regimes:
        regime_str = feat_df["weather_regime"].astype(str)
        for regime in ("missing", "rain", "mist_haze", "fog", "snow_sleet", "thunderstorm"):
            cols[f"regime_{regime}"] = (regime_str == regime).astype(float)
        cols["Bewoelkung"] = feat_df["Bewoelkung"].astype(float)
        cols["Windgeschwindigkeit"] = feat_df["Windgeschwindigkeit"].astype(float)

    X = pd.DataFrame(cols, index=feat_df.index)
    return sm.add_constant(X, has_constant="add")


def fit_linear_card(
    train_df: pd.DataFrame,
    config: LinearCardConfig,
    kiwo_dates: Iterable[pd.Timestamp] | None = None,
    train_end: pd.Timestamp = TRAIN_END,
    strict: bool = True,
) -> FittedLinearCard:
    """Fit train-only weather imputer and full-rank OLS regression on training rows."""
    dates = pd.to_datetime(train_df["Datum"])
    if strict and dates.max() > train_end:
        raise ValueError(
            f"Leakage guard triggered: max training date {dates.max().date()} exceeds {train_end.date()}."
        )

    weather_state = fit_weather_imputer(train_df, train_end=train_end, strict=strict)
    feat_train = build_all_features(train_df, weather_state, kiwo_dates=kiwo_dates)
    X_train = _raw_design_frame(feat_train, config)

    # Drop any zero-variance non-constant columns cleanly before rank check
    keep_cols = [
        c for c in X_train.columns
        if c == "const" or X_train[c].nunique(dropna=False) > 1
    ]
    X_train = X_train[keep_cols]

    rank = int(np.linalg.matrix_rank(X_train.to_numpy(dtype=float)))
    if rank != X_train.shape[1]:
        raise ValueError(
            f"{config.card_id} design matrix is rank-deficient: rank={rank} < cols={X_train.shape[1]}"
        )

    y_train = train_df["Umsatz"].astype(float)
    ols_model = sm.OLS(y_train, X_train).fit()
    raw_train_pred = pd.Series(ols_model.predict(X_train), index=train_df.index)

    return FittedLinearCard(
        config=config,
        train_end=train_end,
        weather_state=weather_state,
        feature_columns=list(X_train.columns),
        model=ols_model,
        n_train=int(len(train_df)),
        matrix_rank=rank,
        n_train_clipped_negatives=int((raw_train_pred < 0).sum()),
    )


def transform_linear_design(
    df: pd.DataFrame,
    fitted: FittedLinearCard,
    kiwo_dates: Iterable[pd.Timestamp] | None = None,
) -> pd.DataFrame:
    """Build design matrix matching the exact fitted training column order."""
    feat_df = build_all_features(df, fitted.weather_state, kiwo_dates=kiwo_dates)
    X = _raw_design_frame(feat_df, fitted.config)
    return X.reindex(columns=fitted.feature_columns, fill_value=0.0)


def predict_linear_card(
    df: pd.DataFrame,
    fitted: FittedLinearCard,
    kiwo_dates: Iterable[pd.Timestamp] | None = None,
    clip_non_negative: bool = True,
) -> pd.Series:
    """Predict daily turnover using fitted OLS model (optionally floored at 0)."""
    X = transform_linear_design(df, fitted, kiwo_dates=kiwo_dates)
    preds = pd.Series(fitted.model.predict(X), index=df.index, dtype=float, name="Umsatz")
    if clip_non_negative:
        preds = preds.clip(lower=0.0)
    return preds


def compute_date_bootstrap_ci(
    df: pd.DataFrame,
    ape: pd.Series,
    n_boot: int = 2000,
    seed: int = 42,
) -> tuple[float, float]:
    """Compute day-clustered 95% bootstrap CI around overall MAPE over open dates."""
    day_stats = (
        pd.DataFrame({"Datum": pd.to_datetime(df["Datum"]), "ape": ape.astype(float)})
        .groupby("Datum")["ape"]
        .agg(["sum", "count"])
    )
    sums = day_stats["sum"].to_numpy()
    counts = day_stats["count"].to_numpy()
    n_days = len(sums)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, n_days, size=(n_boot, n_days))
    boot_mapes = sums[idx].sum(axis=1) / counts[idx].sum(axis=1)
    low, high = np.percentile(boot_mapes, [2.5, 97.5])
    return round(float(low), 2), round(float(high), 2)


def evaluate_linear_card(
    val_df: pd.DataFrame,
    fitted: FittedLinearCard,
    kiwo_dates: Iterable[pd.Timestamp] | None = None,
) -> tuple[pd.Series, dict]:
    """Evaluate fitted linear card on held-out validation rows and return diagnostics."""
    raw_preds = predict_linear_card(val_df, fitted, kiwo_dates=kiwo_dates, clip_non_negative=False)
    clipped_preds = raw_preds.clip(lower=0.0)
    report = compute_mape_report(val_df, clipped_preds)
    ape = (val_df["Umsatz"].astype(float) - clipped_preds).abs() / val_df["Umsatz"].astype(float) * 100.0
    ci_low, ci_high = compute_date_bootstrap_ci(val_df, ape)
    report.update(
        {
            "card_id": fitted.config.card_id,
            "n_params": len(fitted.feature_columns),
            "matrix_rank": fitted.matrix_rank,
            "full_rank": fitted.matrix_rank == len(fitted.feature_columns),
            "r2_train": round(float(fitted.model.rsquared), 4),
            "adj_r2_train": round(float(fitted.model.rsquared_adj), 4),
            "n_val_clipped_negatives": int((raw_preds < 0).sum()),
            "val_mape_ci95": [ci_low, ci_high],
        }
    )
    return clipped_preds, report
