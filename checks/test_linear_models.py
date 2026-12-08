"""Automated checks for Phase E linear regression cards (Cards 2-5 in 3_Model/)."""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
PREP_DIR = ROOT / "0_DataPreparation"
MODEL_DIR = ROOT / "3_Model"
for path in (PREP_DIR, MODEL_DIR):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from features import load_raw_tables, merge_bakery_tables, split_by_date  # noqa: E402

CARD_SPECS = [
    ("card2", "card2_linear_core.csv"),
    ("card3", "card3_linear_interactions.csv"),
    ("card4", "card4_linear_holidays.csv"),
    ("card5", "card5_linear_weather.csv"),
]

PINNED_LINEAR_REF = {
    "card2": {"n_params": 25, "overall_mape": 31.8636, "overall_median_ape": 23.0456, "overall_mae": 48.6407, "r2_train": 0.7366},
    "card3": {"n_params": 70, "overall_mape": 23.8211, "overall_median_ape": 18.2920, "overall_mae": 39.1986, "r2_train": 0.8155},
    "card4": {"n_params": 79, "overall_mape": 24.5992, "overall_median_ape": 18.2829, "overall_mae": 38.4688, "r2_train": 0.8481},
    "card5": {"n_params": 78, "overall_mape": 23.8647, "overall_median_ape": 19.0203, "overall_mae": 39.2109, "r2_train": 0.8163},
}


def test_linear_pipeline_strict_train_guard_and_full_rank():
    """Verify strict train guards, target-drop invariance, full rank, and independent lstsq match."""
    from linear_pipeline import CARD_CONFIGS, fit_linear_card, predict_linear_card, transform_linear_design  # noqa: E402

    sales, weather, kiwo = load_raw_tables()
    merged = merge_bakery_tables(sales, weather, kiwo)
    train_df, val_df = split_by_date(merged)

    with pytest.raises(ValueError, match="Leakage guard triggered"):
        fit_linear_card(merged, CARD_CONFIGS["card2"], kiwo_dates=kiwo["Datum"], strict=True)

    # Corrupted combined frame must be rejected cleanly without strict bypass.
    corrupted = pd.concat([train_df, val_df.assign(Umsatz=99999.0)], ignore_index=True)
    with pytest.raises(ValueError, match="Leakage guard triggered"):
        fit_linear_card(corrupted, CARD_CONFIGS["card2"], kiwo_dates=kiwo["Datum"], strict=True)

    val_no_target = val_df.drop(columns=["Umsatz"])
    for card_id, _ in CARD_SPECS:
        fitted = fit_linear_card(train_df, CARD_CONFIGS[card_id], kiwo_dates=kiwo["Datum"], strict=True)
        X_train = transform_linear_design(train_df, fitted, kiwo_dates=kiwo["Datum"])
        X_val = transform_linear_design(val_no_target, fitted, kiwo_dates=kiwo["Datum"])

        assert list(X_train.columns) == list(X_val.columns) == fitted.feature_columns
        assert len(fitted.feature_columns) == PINNED_LINEAR_REF[card_id]["n_params"]
        assert not X_train.isna().any().any() and not X_val.isna().any().any()
        assert np.linalg.matrix_rank(X_train.to_numpy(dtype=float)) == X_train.shape[1]

        # Independent np.linalg.lstsq solver check without reusing statsmodels wrapper
        beta_indep, *_ = np.linalg.lstsq(X_train.to_numpy(dtype=float), train_df["Umsatz"].to_numpy(dtype=float), rcond=None)
        preds_indep = np.clip(X_val.to_numpy(dtype=float) @ beta_indep, 0.0, None)
        preds_pipe = predict_linear_card(val_no_target, fitted, kiwo_dates=kiwo["Datum"])
        assert np.allclose(preds_pipe.to_numpy(), preds_indep, rtol=0, atol=1e-6)
        assert np.allclose(
            predict_linear_card(val_no_target.iloc[[0]], fitted, kiwo_dates=kiwo["Datum"]).to_numpy(),
            preds_pipe.to_numpy()[:1],
            rtol=0,
            atol=1e-6,
        )


@pytest.mark.parametrize("card_id,sub_filename", CARD_SPECS)
def test_linear_card_metrics_and_kaggle_submission(card_id: str, sub_filename: str):
    """Verify validation metrics match independent calculations, pinned anchors, and 1,830-row CSV."""
    from linear_pipeline import CARD_CONFIGS, fit_linear_card, predict_linear_card  # noqa: E402

    metrics_path = MODEL_DIR / f"{card_id}_validation_metrics.json"
    sub_path = ROOT / "scratch" / "submissions" / sub_filename
    test_path = ROOT / "scratch" / "kaggle" / "test.csv"
    template_path = ROOT / "scratch" / "kaggle" / "sample_submission.csv"

    assert metrics_path.exists(), f"Missing validation metrics artifact: {metrics_path}"
    assert sub_path.exists(), f"Missing Kaggle submission artifact: {sub_path}"
    assert test_path.exists() and template_path.exists()

    sales, weather, kiwo = load_raw_tables()
    merged = merge_bakery_tables(sales, weather, kiwo)
    train_df, val_df = split_by_date(merged)

    fitted = fit_linear_card(train_df, CARD_CONFIGS[card_id], kiwo_dates=kiwo["Datum"], strict=True)
    val_preds = predict_linear_card(val_df.drop(columns=["Umsatz"]), fitted, kiwo_dates=kiwo["Datum"])
    assert len(val_preds) == len(val_df) == 1841
    assert np.isfinite(val_preds).all() and (val_preds >= 0).all()

    recorded = json.loads(metrics_path.read_text())
    ref = PINNED_LINEAR_REF[card_id]
    signed_bias = val_preds - val_df["Umsatz"]
    abs_err = signed_bias.abs()
    ape = abs_err / val_df["Umsatz"] * 100.0

    assert recorded["n_val"] == 1841
    assert recorded["full_rank"] is True
    assert recorded["n_params"] == recorded["matrix_rank"] == ref["n_params"]
    assert recorded["r2_train"] == pytest.approx(ref["r2_train"], abs=0.0005)
    assert recorded["overall_mape"] == pytest.approx(float(ape.mean()), abs=0.01) == pytest.approx(ref["overall_mape"], abs=0.01)
    assert recorded["overall_median_ape"] == pytest.approx(float(ape.median()), abs=0.01) == pytest.approx(ref["overall_median_ape"], abs=0.01)
    assert recorded["overall_mae"] == pytest.approx(float(abs_err.mean()), abs=0.01) == pytest.approx(ref["overall_mae"], abs=0.01)

    for wg in [1, 2, 3, 4, 5, 6]:
        key = str(wg)
        mask = val_df["Warengruppe"] == wg
        expected_n = 56 if wg == 6 else 357
        assert recorded["n_by_group"][key] == expected_n
        assert recorded["mape_by_group"][key] == pytest.approx(float(ape.loc[mask].mean()), abs=0.01)
        assert recorded["median_ape_by_group"][key] == pytest.approx(float(ape.loc[mask].median()), abs=0.01)
        assert recorded["mae_by_group"][key] == pytest.approx(float(abs_err.loc[mask].mean()), abs=0.01)
        assert recorded["bias_by_group"][key] == pytest.approx(float(signed_bias.loc[mask].mean()), abs=0.01)

    test_raw = pd.read_csv(test_path, parse_dates=["Datum"])
    test_merged = merge_bakery_tables(test_raw, weather, kiwo)
    template = pd.read_csv(template_path)
    sub = pd.read_csv(sub_path)

    assert list(sub.columns) == ["id", "Umsatz"]
    assert len(sub) == len(template) == 1830
    assert sub["id"].tolist() == template["id"].tolist()
    assert np.isfinite(sub["Umsatz"]).all() and (sub["Umsatz"] > 0).all()
    assert sub["Umsatz"].between(5.0, 1500.0).all()

    expected_test_preds = predict_linear_card(test_merged, fitted, kiwo_dates=kiwo["Datum"])
    assert np.allclose(sub["Umsatz"].to_numpy(), expected_test_preds.to_numpy(), rtol=0, atol=1e-4)
