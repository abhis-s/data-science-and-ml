"""Extend the team's linear inputs by exactly one calendar feature."""
import numpy as np
import pandas as pd
from linear_pipeline import CARD_CONFIGS, _raw_design_frame
from surya_christmas import christmas_features


def matrix(frame, with_christmas=False, card='card3'):
    """Keep the shared input definitions and order intact."""
    cols = _raw_design_frame(frame, CARD_CONFIGS[card]).copy()
    if with_christmas:
        cols["bread_xmas"] = christmas_features(frame).bread_xmas
    return cols


def fit_ols(x, y, future):
    """Estimate coefficients without reading any future sales."""
    if not x.index.equals(y.index) or not x.columns.equals(future.columns):
        raise ValueError("Check training targets and prediction columns")
    beta, _, rank, _ = np.linalg.lstsq(x.to_numpy(), y.to_numpy(), rcond=None)
    if rank != x.shape[1]:
        raise ValueError("The model contains redundant inputs")
    coefficients = pd.Series(beta, index=x.columns)
    residual = y - x @ coefficients
    adj_r2 = 1 - (residual @ residual / (len(y) - rank)) / y.var()
    return (future @ coefficients).clip(lower=0), coefficients, adj_r2
