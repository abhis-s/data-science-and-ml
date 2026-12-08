"""Automated checks for Checkpoints 1b (weather bounds), 3 (features/leakage), and 4 (split)."""

import sys
from pathlib import Path

import pandas as pd
import pytest

PREP_DIR = Path(__file__).resolve().parents[1] / "0_DataPreparation"
if str(PREP_DIR) not in sys.path:
    sys.path.insert(0, str(PREP_DIR))

from features import (  # noqa: E402
    TEST_END,
    TEST_START,
    TRAIN_END,
    VAL_END,
    VAL_START,
    build_all_features,
    build_holiday_features,
    fit_weather_imputer,
    load_raw_tables,
    map_wettercode_regime,
    merge_bakery_tables,
    split_by_date,
)


def test_weather_domain_bounds_and_wettercode_mapping():
    """Checkpoint 1b: raw weather values stay in physically plausible ranges."""
    _, weather, _ = load_raw_tables()

    assert weather["Temperatur"].dropna().between(-30.0, 45.0).all()
    assert (weather["Windgeschwindigkeit"].dropna() >= 0).all()
    assert weather["Bewoelkung"].dropna().between(0.0, 8.0).all()

    unmapped = [
        code for code in weather["Wettercode"].dropna().unique()
        if map_wettercode_regime(code) == "other"
    ]
    assert unmapped == [], f"Unexpected unmapped Wettercodes: {unmapped}"


def test_chronological_split_invariants():
    """Checkpoint 4: train/val split is strictly chronological, disjoint, and complete."""
    sales, weather, kiwo = load_raw_tables()
    merged = merge_bakery_tables(sales, weather, kiwo)
    train_df, val_df = split_by_date(merged)

    assert len(train_df) + len(val_df) == len(merged) == 9334
    assert train_df["Datum"].max() == TRAIN_END
    assert val_df["Datum"].min() == VAL_START
    assert val_df["Datum"].max() == VAL_END
    assert train_df["Datum"].max() < val_df["Datum"].min() < TEST_START
    assert set(train_df["Datum"]).isdisjoint(set(val_df["Datum"]))
    assert val_df["Datum"].nunique() == 357
    assert sorted(train_df["Warengruppe"].unique()) == [1, 2, 3, 4, 5, 6]
    assert sorted(val_df["Warengruppe"].unique()) == [1, 2, 3, 4, 5, 6]


def test_holiday_features_against_independent_calendar_truth():
    """Checkpoint 3a: SH public holidays and school breaks match external calendar fixtures."""
    probe = pd.DataFrame(
        {
            "Datum": pd.to_datetime(
                [
                    "2014-04-18",  # Good Friday (Karfreitag)
                    "2016-10-31",  # Not a statutory holiday in SH before 2017
                    "2017-10-31",  # 500th Reformation Day (statutory in 2017)
                    "2018-10-31",  # Permanent SH statutory holiday from 2018
                    "2017-04-13",  # Day before Good Friday
                    "2014-05-02",  # Bridge day after Labour Day Thursday
                    "2014-07-15",  # Inside SH Sommerferien 2014
                    "2018-12-31",  # New Year's Eve
                ]
            )
        }
    )
    out = build_holiday_features(probe)

    assert out.loc[0, "is_public_holiday"] == 1
    assert out.loc[1, "is_public_holiday"] == 0
    assert out.loc[2, "is_public_holiday"] == 1
    assert out.loc[3, "is_public_holiday"] == 1
    assert out.loc[4, "is_day_before_holiday"] == 1
    assert out.loc[5, "is_bridge_day"] == 1
    assert out.loc[6, "is_school_holiday"] == 1
    assert out.loc[7, "is_new_years_eve"] == 1


def test_features_anti_leakage_and_full_test_year_coverage():
    """Checkpoint 3b: imputer ignores validation/test values and produces zero NaNs on test year."""
    sales, weather, kiwo = load_raw_tables()
    merged = merge_bakery_tables(sales, weather, kiwo)
    train_df, val_df = split_by_date(merged)

    # Guard must fail if validation rows are accidentally passed to fit_weather_imputer.
    with pytest.raises(ValueError, match="Leakage guard triggered"):
        fit_weather_imputer(merged, strict=True)

    state_clean = fit_weather_imputer(train_df, strict=True)

    # Build transformed train, validation, and full 365-day Kaggle window grid.
    kiwo_dates = kiwo["Datum"]
    feat_train = build_all_features(train_df, state_clean, kiwo_dates=kiwo_dates)
    feat_val = build_all_features(val_df, state_clean, kiwo_dates=kiwo_dates)

    test_grid = pd.MultiIndex.from_product(
        [pd.date_range(TEST_START, TEST_END, freq="D"), [1, 2, 3, 4, 5, 6]],
        names=["Datum", "Warengruppe"],
    ).to_frame(index=False)
    test_grid = test_grid.merge(weather, on="Datum", how="left").merge(kiwo, on="Datum", how="left")
    test_grid["KielerWoche"] = test_grid["KielerWoche"].fillna(0).astype(int)
    feat_test = build_all_features(test_grid, state_clean, kiwo_dates=kiwo_dates)

    # Verify zero target leakage columns and zero missing engineered features (even on 13 test weather gaps).
    feature_cols = [
        "Temperatur",
        "Bewoelkung",
        "Windgeschwindigkeit",
        "weather_regime",
        "temper_bin",
        "cloud_bin",
        "temper_missing",
        "cloud_missing",
        "wind_missing",
        "wettercode_missing",
        "is_public_holiday",
        "is_day_before_holiday",
        "is_day_after_holiday",
        "is_bridge_day",
        "is_christmas_eve",
        "is_new_years_eve",
        "is_mothers_day",
        "is_school_holiday",
        "is_payday_window",
        "weekday",
        "weekday_num",
        "month",
        "season",
        "is_weekend",
        "day_of_year",
        "doy_sin",
        "doy_cos",
        "is_seasonal_bread_window",
        "kiwo_pre",
        "kiwo_post",
        "weekday_warengruppe",
        "season_warengruppe",
    ]
    for frame in (feat_train, feat_val, feat_test):
        assert not frame[feature_cols].isna().any().any()
        assert not any("lag" in col or "rolling" in col for col in frame.columns)

    # Perturbing validation temperature cannot alter clean imputer statistics.
    corrupted_val = val_df.copy()
    corrupted_val["Temperatur"] = 999.0
    combined_then_resplit, _ = split_by_date(pd.concat([train_df, corrupted_val], ignore_index=True))
    state_after_corrupt_val = fit_weather_imputer(combined_then_resplit, strict=True)
    assert state_after_corrupt_val == state_clean
