"""Checks verifying Checkpoints 5 (Predictions) and 6 (Metrics) for Card 1 baseline."""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
PREP_DIR = ROOT / "0_DataPreparation"
BASE_DIR = ROOT / "2_BaselineModel"
for path in (PREP_DIR, BASE_DIR):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from baseline import fit_card1_baseline, predict_card1  # noqa: E402
from features import load_raw_tables, split_by_date  # noqa: E402

# Accepted benchmark reference values recorded in experiments/LOG.md (Checkpoint 6 anchor)
CARD1_REFERENCE_OVERALL_MAPE = 22.0423
CARD1_REFERENCE_OVERALL_MEDIAN_APE = 16.9179
CARD1_REFERENCE_OVERALL_MAE = 37.3785
CARD1_REFERENCE_GROUP_MAPE = {
    "1": 19.9141,
    "2": 18.871,
    "3": 21.0304,
    "4": 25.6551,
    "5": 19.6796,
    "6": 54.3068,
}


def test_card1_submission_matches_kaggle_template_and_predictions():
    """Checkpoint 5: Card 1 Kaggle CSV matches template IDs and predict_card1 output."""
    sub_path = ROOT / "scratch" / "submissions" / "card1_baseline.csv"
    template_path = ROOT / "scratch" / "kaggle" / "sample_submission.csv"
    test_path = ROOT / "scratch" / "kaggle" / "test.csv"

    assert template_path.exists(), f"Missing Kaggle template: {template_path}"
    assert test_path.exists(), f"Missing Kaggle test file: {test_path}"
    assert sub_path.exists(), f"Missing Card 1 submission file: {sub_path}"

    sub = pd.read_csv(sub_path)
    template = pd.read_csv(template_path)
    test_df = pd.read_csv(test_path, parse_dates=["Datum"])

    assert list(sub.columns) == ["id", "Umsatz"]
    assert len(sub) == len(template) == len(test_df) == 1830
    assert sub["id"].tolist() == template["id"].tolist()
    assert not sub["Umsatz"].isna().any()
    assert np.isfinite(sub["Umsatz"]).all()
    assert (sub["Umsatz"] > 0).all()
    assert sub["Umsatz"].between(5.0, 1500.0).all()

    sales, _, _ = load_raw_tables()
    train_df, _ = split_by_date(sales)
    state = fit_card1_baseline(train_df, strict=True)
    expected_test_preds = predict_card1(test_df, state)
    assert np.allclose(sub["Umsatz"].to_numpy(), expected_test_preds.to_numpy(), rtol=0, atol=1e-6)


def test_card1_validation_metrics_and_anti_leakage():
    """Checkpoint 6: Card 1 reproduces independent cell means and pinned validation metrics."""
    sales, _, _ = load_raw_tables()
    train_df, val_df = split_by_date(sales)

    with pytest.raises(ValueError, match="Leakage guard triggered"):
        fit_card1_baseline(sales, strict=True)

    # Corrupt validation targets directly and ensure guard catches combined frame.
    bad_combined = pd.concat([train_df, val_df.assign(Umsatz=99999.0)], ignore_index=True)
    with pytest.raises(ValueError, match="Leakage guard triggered"):
        fit_card1_baseline(bad_combined, strict=True)

    state = fit_card1_baseline(train_df, strict=True)
    resplit_train, _ = split_by_date(bad_combined)
    assert fit_card1_baseline(resplit_train, strict=True) == state

    # Independent pure-pandas lookup across all validation rows (zero helper logic reused).
    train_keyed = train_df.assign(
        wd=train_df["Datum"].dt.weekday,
        mo=train_df["Datum"].dt.month,
    )
    independent_table = (
        train_keyed.groupby(["Warengruppe", "wd", "mo"], as_index=False)["Umsatz"]
        .mean()
        .rename(columns={"Umsatz": "ind_pred"})
    )
    val_keyed = val_df.assign(
        wd=val_df["Datum"].dt.weekday,
        mo=val_df["Datum"].dt.month,
    ).merge(independent_table, on=["Warengruppe", "wd", "mo"], how="left")

    assert not val_keyed["ind_pred"].isna().any()
    val_preds = predict_card1(val_df, state)
    assert np.allclose(val_preds.to_numpy(), val_keyed["ind_pred"].to_numpy(), rtol=0, atol=1e-6)

    # Compare recorded JSON artifact against both independent computation and pinned reference anchor.
    metrics_path = BASE_DIR / "card1_validation_metrics.json"
    assert metrics_path.exists(), f"Missing validation metrics artifact: {metrics_path}"
    recorded = json.loads(metrics_path.read_text())

    signed_bias = val_preds - val_df["Umsatz"]
    abs_err = signed_bias.abs()
    ape = abs_err / val_df["Umsatz"] * 100.0

    assert recorded["n_val"] == len(val_df) == 1841
    assert recorded["overall_mape"] == pytest.approx(float(ape.mean()), abs=0.01)
    assert recorded["overall_mape"] == pytest.approx(CARD1_REFERENCE_OVERALL_MAPE, abs=0.01)
    assert recorded["overall_median_ape"] == pytest.approx(float(ape.median()), abs=0.01)
    assert recorded["overall_median_ape"] == pytest.approx(CARD1_REFERENCE_OVERALL_MEDIAN_APE, abs=0.01)
    assert recorded["overall_mae"] == pytest.approx(float(abs_err.mean()), abs=0.01)
    assert recorded["overall_mae"] == pytest.approx(CARD1_REFERENCE_OVERALL_MAE, abs=0.01)

    for wg in [1, 2, 3, 4, 5, 6]:
        key = str(wg)
        mask = val_df["Warengruppe"] == wg
        expected_n = 56 if wg == 6 else 357
        assert recorded["n_by_group"][key] == int(mask.sum()) == expected_n
        assert recorded["mape_by_group"][key] == pytest.approx(float(ape.loc[mask].mean()), abs=0.01)
        assert recorded["mape_by_group"][key] == pytest.approx(CARD1_REFERENCE_GROUP_MAPE[key], abs=0.01)
        assert recorded["median_ape_by_group"][key] == pytest.approx(float(ape.loc[mask].median()), abs=0.01)
        assert recorded["mae_by_group"][key] == pytest.approx(float(abs_err.loc[mask].mean()), abs=0.01)
        assert recorded["bias_by_group"][key] == pytest.approx(float(signed_bias.loc[mask].mean()), abs=0.01)
