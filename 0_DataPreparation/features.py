"""Shared lag-free feature engineering helpers for Bakery Sales Prediction.

All functions operate strictly within Canvas Block 6 (Known in advance):
no target lags, rolling sales targets, or future sales rows are used.
Learned imputation statistics must be fitted on training rows only.
"""

from __future__ import annotations

import datetime as dt
from dataclasses import dataclass
from typing import Iterable

import numpy as np
import pandas as pd

BASE_URL = (
    "https://raw.githubusercontent.com/opencampus-sh/"
    "intro-to-data-science-and-ml/main/data/bakery/"
)

TRAIN_END = pd.Timestamp("2017-07-31")
VAL_START = pd.Timestamp("2017-08-01")
VAL_END = pd.Timestamp("2018-07-31")
TEST_START = pd.Timestamp("2018-08-01")
TEST_END = pd.Timestamp("2019-07-31")

WEEKDAY_ORDER = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
]

SEASON_ORDER = ["Winter", "Spring", "Summer", "Autumn"]

WARENGRUPPE_NAMES = {
    1: "Bread",
    2: "Rolls",
    3: "Croissants",
    4: "Confectionery",
    5: "Cakes",
    6: "Seasonal bread",
}

WEATHER_COLS = ["Temperatur", "Bewoelkung", "Windgeschwindigkeit"]

# Verified official Schleswig-Holstein school vacations (2013-2019).
SH_SCHOOL_HOLIDAY_RANGES: list[tuple[str, str]] = [
    ("2013-06-24", "2013-08-03"),
    ("2013-10-04", "2013-10-18"),
    ("2013-12-23", "2014-01-04"),
    ("2014-04-14", "2014-04-26"),
    ("2014-05-30", "2014-05-30"),
    ("2014-07-14", "2014-08-23"),
    ("2014-10-13", "2014-10-25"),
    ("2014-12-22", "2015-01-06"),
    ("2015-04-01", "2015-04-17"),
    ("2015-05-15", "2015-05-15"),
    ("2015-07-20", "2015-08-29"),
    ("2015-10-05", "2015-10-17"),
    ("2015-12-23", "2016-01-06"),
    ("2016-03-25", "2016-04-02"),
    ("2016-05-06", "2016-05-07"),
    ("2016-07-25", "2016-09-03"),
    ("2016-10-04", "2016-10-15"),
    ("2016-12-23", "2017-01-06"),
    ("2017-04-10", "2017-04-22"),
    ("2017-05-26", "2017-05-26"),
    ("2017-07-24", "2017-09-02"),
    ("2017-10-16", "2017-10-27"),
    ("2017-12-27", "2018-01-06"),
    ("2018-03-26", "2018-04-07"),
    ("2018-05-11", "2018-05-11"),
    ("2018-07-02", "2018-08-11"),
    ("2018-10-04", "2018-10-19"),
    ("2018-12-21", "2019-01-04"),
    ("2019-04-04", "2019-04-18"),
    ("2019-05-31", "2019-05-31"),
    ("2019-07-01", "2019-08-10"),
    ("2019-10-04", "2019-10-18"),
    ("2019-12-23", "2020-01-06"),
]

# Explicit mapping from all WMO weather codes observed in wetter.csv to interpretable groups.
WETTERCODE_REGIME_MAP: dict[int, str] = {
    **{code: "clear_or_clouds" for code in (0, 1, 2, 3)},
    **{code: "mist_haze" for code in (5, 10)},
    **{code: "fog" for code in (28, 43, 45, 47, 49)},
    **{code: "rain" for code in (20, 21, 25, 51, 53, 55, 60, 61, 63, 65, 80, 81)},
    **{code: "snow_sleet" for code in (22, 26, 58, 68, 69, 71, 72, 73, 75, 77, 78, 79, 85)},
    **{code: "thunderstorm" for code in (13, 17, 29, 91, 95)},
}


@dataclass(frozen=True)
class WeatherImputerState:
    """Train-fitted medians for weather variables without validation/test leakage."""

    train_end: pd.Timestamp
    monthly_medians: dict[str, dict[int, float]]
    overall_medians: dict[str, float]


def load_raw_tables(
    base_url: str = BASE_URL,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Load raw sales, weather, and Kiel Week CSV files."""
    sales = pd.read_csv(base_url + "umsatzdaten_gekuerzt.csv", parse_dates=["Datum"])
    weather = pd.read_csv(base_url + "wetter.csv", parse_dates=["Datum"])
    kiwo = pd.read_csv(base_url + "kiwo.csv", parse_dates=["Datum"])
    return sales, weather, kiwo


def merge_bakery_tables(
    sales: pd.DataFrame, weather: pd.DataFrame, kiwo: pd.DataFrame
) -> pd.DataFrame:
    """Left-join sales with weather and Kiel Week on Datum, preserving all sales rows."""
    merged = sales.merge(weather, on="Datum", how="left").merge(kiwo, on="Datum", how="left")
    merged["KielerWoche"] = merged["KielerWoche"].fillna(0).astype(int)
    return merged


def split_by_date(
    df: pd.DataFrame,
    train_end: pd.Timestamp = TRAIN_END,
    val_start: pd.Timestamp = VAL_START,
    val_end: pd.Timestamp = VAL_END,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Split DataFrame chronologically into disjoint training and validation slices."""
    dates = pd.to_datetime(df["Datum"])
    train_df = df.loc[dates <= train_end].copy()
    val_df = df.loc[(dates >= val_start) & (dates <= val_end)].copy()
    return train_df, val_df


def easter_sunday(year: int) -> dt.date:
    """Return Gregorian Easter Sunday using the Anonymous Gregorian algorithm."""
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31
    day = ((h + l - 7 * m + 114) % 31) + 1
    return dt.date(year, month, day)


def get_sh_public_holidays(years: Iterable[int]) -> dict[dt.date, str]:
    """Return statutory public holidays in Schleswig-Holstein for the given years."""
    holidays: dict[dt.date, str] = {}
    for year in years:
        easter = easter_sunday(year)
        holidays[dt.date(year, 1, 1)] = "Neujahr"
        holidays[easter - dt.timedelta(days=2)] = "Karfreitag"
        holidays[easter] = "Ostersonntag"
        holidays[easter + dt.timedelta(days=1)] = "Ostermontag"
        holidays[dt.date(year, 5, 1)] = "Tag der Arbeit"
        holidays[easter + dt.timedelta(days=39)] = "Christi Himmelfahrt"
        holidays[easter + dt.timedelta(days=49)] = "Pfingstsonntag"
        holidays[easter + dt.timedelta(days=50)] = "Pfingstmontag"
        holidays[dt.date(year, 10, 3)] = "Tag der Deutschen Einheit"
        if year >= 2017:
            # 2017 nationwide 500th anniversary; permanent SH state holiday from 2018.
            holidays[dt.date(year, 10, 31)] = "Reformationstag"
        holidays[dt.date(year, 12, 25)] = "1. Weihnachtstag"
        holidays[dt.date(year, 12, 26)] = "2. Weihnachtstag"
    return holidays


def _school_holiday_date_set() -> set[dt.date]:
    dates: set[dt.date] = set()
    for start_str, end_str in SH_SCHOOL_HOLIDAY_RANGES:
        for d in pd.date_range(start_str, end_str, freq="D"):
            dates.add(d.date())
    return dates


def build_holiday_features(df: pd.DataFrame) -> pd.DataFrame:
    """Add calendar-known Schleswig-Holstein holiday, bridge-day, and payday features."""
    out = df.copy()
    dates = pd.to_datetime(out["Datum"])
    date_only = dates.dt.date
    years = range(int(dates.dt.year.min()) - 1, int(dates.dt.year.max()) + 2)
    holidays = get_sh_public_holidays(years)
    school_dates = _school_holiday_date_set()

    out["is_public_holiday"] = date_only.isin(holidays).astype(int)
    out["is_day_before_holiday"] = date_only.map(
        lambda d: (d + dt.timedelta(days=1)) in holidays
    ).astype(int)
    out["is_day_after_holiday"] = date_only.map(
        lambda d: (d - dt.timedelta(days=1)) in holidays
    ).astype(int)

    # Bridge day: Friday when Thursday is a public holiday, or Monday when Tuesday is one.
    out["is_bridge_day"] = date_only.map(
        lambda d: (
            (d.weekday() == 4 and (d - dt.timedelta(days=1)) in holidays and d not in holidays)
            or (d.weekday() == 0 and (d + dt.timedelta(days=1)) in holidays and d not in holidays)
        )
    ).astype(int)

    out["is_christmas_eve"] = ((dates.dt.month == 12) & (dates.dt.day == 24)).astype(int)
    out["is_new_years_eve"] = ((dates.dt.month == 12) & (dates.dt.day == 31)).astype(int)
    out["is_mothers_day"] = (
        (dates.dt.month == 5) & (dates.dt.weekday == 6) & (dates.dt.day.between(8, 14))
    ).astype(int)
    out["is_school_holiday"] = date_only.isin(school_dates).astype(int)
    out["is_payday_window"] = ((dates.dt.day >= 25) | (dates.dt.day <= 3)).astype(int)
    return out


def month_to_season(month: int) -> str:
    """Map month number (1-12) to meteorological season."""
    if month in (12, 1, 2):
        return "Winter"
    if month in (3, 4, 5):
        return "Spring"
    if month in (6, 7, 8):
        return "Summer"
    return "Autumn"


def _compute_kiwo_boundary_sets(kiwo_dates: Iterable[pd.Timestamp]) -> tuple[set[dt.date], set[dt.date]]:
    """Identify 1-2 calendar days right before festival start and after festival end."""
    active = {pd.Timestamp(d).date() for d in kiwo_dates}
    pre_days: set[dt.date] = set()
    post_days: set[dt.date] = set()
    for d in sorted(active):
        if (d - dt.timedelta(days=1)) not in active:
            pre_days.update({d - dt.timedelta(days=1), d - dt.timedelta(days=2)})
        if (d + dt.timedelta(days=1)) not in active:
            post_days.update({d + dt.timedelta(days=1), d + dt.timedelta(days=2)})
    return pre_days - active, post_days - active


def build_calendar_interaction_features(
    df: pd.DataFrame, kiwo_dates: Iterable[pd.Timestamp] | None = None
) -> pd.DataFrame:
    """Add Monday-Sunday calendar features, cyclical DOY, Kiel Week edges, and interactions."""
    out = df.copy()
    dates = pd.to_datetime(out["Datum"])
    date_only = dates.dt.date

    out["weekday"] = pd.Categorical(
        dates.dt.day_name(), categories=WEEKDAY_ORDER, ordered=True
    )
    out["weekday_num"] = dates.dt.weekday.astype(int)
    out["month"] = dates.dt.month.astype(int)
    out["season"] = pd.Categorical(
        out["month"].map(month_to_season), categories=SEASON_ORDER, ordered=True
    )
    out["is_weekend"] = (out["weekday_num"] >= 5).astype(int)
    out["day_of_year"] = dates.dt.dayofyear.astype(int)
    angle = 2 * np.pi * out["day_of_year"] / 365.25
    out["doy_sin"] = np.sin(angle)
    out["doy_cos"] = np.cos(angle)
    out["is_seasonal_bread_window"] = out["month"].isin([10, 11, 12, 1]).astype(int)

    if kiwo_dates is None:
        if "KielerWoche" in out.columns:
            kiwo_dates = dates.loc[out["KielerWoche"] == 1].unique()
        else:
            kiwo_dates = []
    pre_days, post_days = _compute_kiwo_boundary_sets(kiwo_dates)
    out["kiwo_pre"] = date_only.isin(pre_days).astype(int)
    out["kiwo_post"] = date_only.isin(post_days).astype(int)

    if "Warengruppe" in out.columns:
        out["weekday_warengruppe"] = (
            out["weekday"].astype(str) + "_wg" + out["Warengruppe"].astype(int).astype(str)
        )
        out["season_warengruppe"] = (
            out["season"].astype(str) + "_wg" + out["Warengruppe"].astype(int).astype(str)
        )
    return out


def map_wettercode_regime(code: float | int | None) -> str:
    """Map WMO present weather code into grouped category; preserve missingness explicitly."""
    if pd.isna(code):
        return "missing"
    return WETTERCODE_REGIME_MAP.get(int(code), "other")


def fit_weather_imputer(
    train_df: pd.DataFrame,
    train_end: pd.Timestamp = TRAIN_END,
    strict: bool = True,
) -> WeatherImputerState:
    """Fit monthly and overall fallback weather medians on training rows only."""
    dates = pd.to_datetime(train_df["Datum"])
    if strict and dates.max() > train_end:
        raise ValueError(
            f"Leakage guard triggered: max training date {dates.max().date()} exceeds {train_end.date()}."
        )

    work = train_df.copy()
    work["_month"] = dates.dt.month
    monthly_medians: dict[str, dict[int, float]] = {}
    overall_medians: dict[str, float] = {}
    for col in WEATHER_COLS:
        overall_medians[col] = float(work[col].median())
        col_monthly = work.groupby("_month")[col].median().to_dict()
        monthly_medians[col] = {int(k): float(v) for k, v in col_monthly.items() if pd.notna(v)}

    return WeatherImputerState(
        train_end=train_end,
        monthly_medians=monthly_medians,
        overall_medians=overall_medians,
    )


def _bin_temperature(temp: float) -> str:
    if temp < 5.0:
        return "frost"
    if temp < 15.0:
        return "cool"
    if temp < 22.0:
        return "warm"
    return "hot"


def _bin_cloud_cover(clouds: float) -> str:
    if clouds <= 2.0:
        return "clear"
    if clouds <= 5.0:
        return "partly_cloudy"
    return "overcast"


def transform_weather_features(
    df: pd.DataFrame, state: WeatherImputerState
) -> pd.DataFrame:
    """Add missingness flags, impute weather from training state, and bin regimes."""
    out = df.copy()
    months = pd.to_datetime(out["Datum"]).dt.month

    out["temper_missing"] = out["Temperatur"].isna().astype(int)
    out["cloud_missing"] = out["Bewoelkung"].isna().astype(int)
    out["wind_missing"] = out["Windgeschwindigkeit"].isna().astype(int)
    out["wettercode_missing"] = out["Wettercode"].isna().astype(int)
    out["weather_regime"] = out["Wettercode"].map(map_wettercode_regime)

    for col in WEATHER_COLS:
        month_fill = months.map(state.monthly_medians[col]).fillna(state.overall_medians[col])
        out[col] = out[col].fillna(month_fill)

    out["temper_bin"] = pd.Categorical(
        out["Temperatur"].map(_bin_temperature),
        categories=["frost", "cool", "warm", "hot"],
        ordered=True,
    )
    out["cloud_bin"] = pd.Categorical(
        out["Bewoelkung"].map(_bin_cloud_cover),
        categories=["clear", "partly_cloudy", "overcast"],
        ordered=True,
    )
    return out


def build_all_features(
    df: pd.DataFrame,
    weather_state: WeatherImputerState,
    kiwo_dates: Iterable[pd.Timestamp] | None = None,
) -> pd.DataFrame:
    """Apply all confirmed Phase C lag-free feature transformations in sequence."""
    out = build_holiday_features(df)
    out = build_calendar_interaction_features(out, kiwo_dates=kiwo_dates)
    out = transform_weather_features(out, weather_state)
    return out
