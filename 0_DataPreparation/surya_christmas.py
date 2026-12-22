"""Surya's date features. No sales or fitted parameters required."""
import pandas as pd


def christmas_features(df: pd.DataFrame) -> pd.DataFrame:
    """Return signed days to Dec 25 of the calendar year and a bread-only ramp."""
    dates = pd.to_datetime(df["Datum"], errors="raise").dt.normalize()
    if dates.isna().any() or df["Warengruppe"].isna().any():
        raise ValueError("A date and product group are required for every row.")
    countdown = (pd.to_datetime(dates.dt.year.astype(str) + "-12-25") - dates).dt.days
    active = df["Warengruppe"].eq(6) & countdown.between(0, 28)
    score = (1 - countdown / 28).where(active, 0.0)
    return pd.DataFrame({"days_to_christmas": countdown, "bread_xmas": score}, index=df.index)
