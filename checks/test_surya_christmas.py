"""Offline checks for the personal Christmas feature and linear experiment."""
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / d) for d in ("0_DataPreparation", "3_Model")]
from surya_christmas import christmas_features
from surya_linear import fit_ols, matrix
from features import build_all_features, fit_weather_imputer, merge_bakery_tables, split_by_date


def test_boundaries_and_product():
    dates = ["2016-11-26", "2016-11-27", "2016-12-11", "2016-12-24",
             "2016-12-25", "2016-12-26", "2017-01-01", "2016-12-24"]
    frame = pd.DataFrame({"Datum": dates, "Warengruppe": [6]*7+[4]}, index=range(100,108))
    out = christmas_features(frame)
    assert out.index.equals(frame.index)
    np.testing.assert_allclose(out.bread_xmas, [0,0,.5,27/28,1,0,0,0])
    assert out.days_to_christmas.tolist() == [29,28,14,1,0,-1,358,1]
    assert out.equals(christmas_features(frame.assign(Umsatz=999)))


def test_missing_input():
    with pytest.raises(ValueError):
        christmas_features(pd.DataFrame({"Datum": [None], "Warengruppe": [6]}))


def test_full_future_calendar():
    grid = pd.MultiIndex.from_product([pd.date_range("2018-08-01","2019-07-31"),range(1,7)],
                                       names=["Datum","Warengruppe"]).to_frame(index=False)
    values = christmas_features(grid).bread_xmas
    assert values.between(0,1).all() and values.gt(0).sum() == 28


def test_ols_recovers_known_line():
    x = pd.DataFrame({"constant": [1.]*4, "score": [0.,1.,2.,3.]})
    predicted, coef, adj = fit_ols(x, 5+2*x.score, x)
    np.testing.assert_allclose(coef,[5,2])
    np.testing.assert_allclose(predicted,[5,7,9,11])
    assert adj == pytest.approx(1)


def test_validation_revenue_cannot_change_forecast():
    files = [ROOT / "scratch" / f for f in ("sales.csv","wetter.csv","kiwo.csv")]
    if not all(f.exists() for f in files):
        pytest.skip("Local course CSVs required for offline integration check")
    train, val = split_by_date(merge_bakery_tables(*(pd.read_csv(f,parse_dates=["Datum"]) for f in files)))
    state = fit_weather_imputer(train)
    def design(d):
        return matrix(build_all_features(d,state),True)
    x = design(train)
    z = design(val)
    assert z.equals(design(val.assign(Umsatz=-100)))
    assert list(x.columns.difference(matrix(build_all_features(train,state)).columns)) == ["bread_xmas"]
    p, _, _ = fit_ols(x,train.Umsatz,z)
    assert np.isfinite(p).all() and len(p)==1841
    assert (100*(p-val.Umsatz).abs()/val.Umsatz).mean()==pytest.approx(23.820,abs=.001)


@pytest.mark.parametrize("card, score", [("card2", 31.6879), ("card3", 23.820)])
def test_team_regression_matches_numpy(card, score):
    import statsmodels.api as sm
    from linear_pipeline import CARD_CONFIGS, fit_linear_card, transform_linear_design
    files = [ROOT / "scratch" / f for f in ("sales.csv","wetter.csv","kiwo.csv")]
    if not all(f.exists() for f in files):
        pytest.skip("Local course CSVs required for offline integration check")
    sales, weather, festival = [pd.read_csv(f, parse_dates=["Datum"]) for f in files]
    train, valid = split_by_date(merge_bakery_tables(sales, weather, festival))
    fit = fit_linear_card(train, CARD_CONFIGS[card], kiwo_dates=festival.Datum)
    a, b = [transform_linear_design(d, fit, kiwo_dates=festival.Datum) for d in (train, valid)]
    for X, df in [(a, train), (b, valid)]:
        X["bread_xmas"] = christmas_features(df).bread_xmas
        alt = matrix(build_all_features(df, fit.weather_state, kiwo_dates=festival.Datum), True, card)
        pd.testing.assert_frame_equal(X, alt)
    p, coef, adj = fit_ols(a, train.Umsatz, b)
    ols = sm.OLS(train.Umsatz, a).fit()
    np.testing.assert_allclose(ols.predict(b).clip(lower=0), p, rtol=1e-8)
    assert adj == pytest.approx(ols.rsquared_adj)
    assert (100*(p-valid.Umsatz).abs()/valid.Umsatz).mean() == pytest.approx(score, abs=.001)
