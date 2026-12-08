"""Checks verifying the merged bakery dataset invariants and calendar coverage."""

import pandas as pd

BASE_URL = (
    "https://raw.githubusercontent.com/opencampus-sh/"
    "intro-to-data-science-and-ml/main/data/bakery/"
)


def load_merged_bakery_data() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Load the three raw CSVs and apply the documented left join on Datum."""
    sales = pd.read_csv(BASE_URL + "umsatzdaten_gekuerzt.csv", parse_dates=["Datum"])
    weather = pd.read_csv(BASE_URL + "wetter.csv", parse_dates=["Datum"])
    kiwo = pd.read_csv(BASE_URL + "kiwo.csv", parse_dates=["Datum"])

    merged = sales.merge(weather, on="Datum", how="left").merge(kiwo, on="Datum", how="left")
    merged["KielerWoche"] = merged["KielerWoche"].fillna(0).astype(int)
    return sales, weather, kiwo, merged


def test_left_join_preserves_sales_rows_and_unique_keys():
    """Verify merged dataset keeps exact sales row count and unique (Datum, Warengruppe)."""
    sales, weather, kiwo, merged = load_merged_bakery_data()

    assert weather["Datum"].is_unique
    assert kiwo["Datum"].is_unique
    assert len(merged) == len(sales) == 9334
    assert not merged.duplicated(["Datum", "Warengruppe"]).any()
    assert merged["Umsatz"].notna().all()


def test_kiel_week_and_calendar_coverage():
    """Verify Kiel Week match counts, binary encoding, and known calendar gaps."""
    sales, _, kiwo, merged = load_merged_bakery_data()

    assert set(merged["KielerWoche"].unique()) == {0, 1}
    assert merged["KielerWoche"].isna().sum() == 0

    in_range_kiwo = kiwo[
        (kiwo["Datum"] >= sales["Datum"].min()) & (kiwo["Datum"] <= sales["Datum"].max())
    ]
    assert len(in_range_kiwo) == 45
    assert merged.loc[merged["KielerWoche"] == 1, "Datum"].nunique() == 45
    assert int((merged["KielerWoche"] == 1).sum()) == 223

    full_calendar = pd.date_range(sales["Datum"].min(), sales["Datum"].max(), freq="D")
    assert len(full_calendar) - sales["Datum"].nunique() == 38
