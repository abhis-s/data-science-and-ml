"""Card 6 checks. No network access or model training required."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
CARD = ROOT / "3_Model/card-6-team-network"
for folder in [ROOT / "0_DataPreparation", CARD]:
    sys.path.insert(0, str(folder))

from features import split_by_date
from week7_tools import inputs, submission


def test_known_day_and_product():
    rows = pd.DataFrame({"Datum": pd.to_datetime(["2017-12-24"]), "Warengruppe": [6]})
    x = inputs(rows)
    assert x.shape == (1, 29)
    assert x[0, :25].sum() == 3
    assert x[0, 5] == x[0, 12] == x[0, 24] == 1  # group 6, Sunday, December
    assert x[0, -2] == 1  # Christmas Eve


def test_no_target_leakage():
    rows = pd.DataFrame({"Datum": pd.date_range("2017-07-30", periods=5),
                         "Warengruppe": [1, 2, 4, 5, 6], "Umsatz": [10, 20, 30, 40, 50]})
    train, valid = split_by_date(rows)
    assert len(train) == 2 and len(valid) == 3 and train.Datum.max() < valid.Datum.min()
    assert np.array_equal(inputs(valid), inputs(valid.assign(Umsatz=-999)))
    assert np.array_equal(inputs(valid), inputs(valid.drop(columns="Umsatz")))


def test_invalid_input_rejected():
    with pytest.raises(ValueError):
        inputs(pd.DataFrame({"Datum": [pd.NaT], "Warengruppe": [1]}))
    with pytest.raises(ValueError):
        inputs(pd.DataFrame({"Datum": [pd.Timestamp("2018-01-01")], "Warengruppe": [7]}))


def test_calendar_and_export_order():
    # Synthetic IDs only. The real Kaggle test set is private.
    grid = pd.MultiIndex.from_product([pd.date_range("2018-08-01", "2019-07-31"), range(1,7)],
                                      names=["Datum", "Warengruppe"]).to_frame(index=False)
    assert inputs(grid).shape == (2190,29)
    grid["id"] = (grid.Datum.dt.strftime("%y%m%d") + grid.Warengruppe.astype(str)).astype(int)
    test = grid.iloc[:1830].copy()
    template = test[["id"]].iloc[::-1].reset_index(drop=True).assign(Umsatz=0)
    amounts = np.arange(1,1831)
    result = submission(test,template,amounts)
    assert result.id.equals(template.id)
    np.testing.assert_array_equal(result.Umsatz,amounts[::-1])
    template.loc[0,"id"] = 9999999
    with pytest.raises(ValueError):
        submission(test,template,amounts)


def test_saved_runs():
    history = pd.read_csv(CARD / "loss-history.csv")
    run = json.loads((CARD / "results.json").read_text())
    assert set(history.seed) == {17,42,83}
    assert np.isfinite(history.values).all()
    for seed, part in history.groupby("seed"):
        assert part.epoch.tolist() == list(range(1,31))
        assert part.training.iloc[-1] < part.training.iloc[0]
        report = run["reports"][str(seed)]
        assert report["n_val"] == 1841 and len(report["mape_by_group"]) == 6
        weighted = sum(v*report["n_by_group"][k] for k,v in report["mape_by_group"].items())/1841
        assert abs(weighted-report["overall_mape"]) < .00011


def test_saved_forecasts_on_each_date():
    sales_file = ROOT / "scratch/sales.csv"
    predictions = ROOT / "scratch/card6/validation.csv"
    if not sales_file.exists() or not predictions.exists():
        pytest.skip("Needs local course sales and the output of the notebook")
    _, val = split_by_date(pd.read_csv(sales_file,parse_dates=["Datum"]))
    saved = pd.read_csv(predictions)
    assert val.id.tolist() == saved.id.tolist()
    reports = json.loads((CARD / "results.json").read_text())["reports"]
    actual = val.Umsatz.to_numpy()
    for seed, report in reports.items():
        errors = 100 * np.abs(saved[seed].to_numpy() - actual) / actual
        assert errors.mean() == pytest.approx(report["overall_mape"], abs=.0001)
        for group, score in report["mape_by_group"].items():
            mask = val.Warengruppe.to_numpy() == int(group)
            assert errors[mask].mean() == pytest.approx(score, abs=.0001)
