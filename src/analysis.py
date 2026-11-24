"""Analyze daily Los Angeles PM2.5 and weather observations for 2025."""

import numpy as np
import pandas as pd


YEAR = 2025
MEASUREMENTS = ("pm25", "temperature", "precipitation", "wind_speed")


def load_data(path):
    """Read the merged CSV, keeping one row per local calendar date in 2025."""
    data = pd.read_csv(path)
    required = ["date", *MEASUREMENTS]
    missing = [column for column in required if column not in data]
    if missing:
        raise ValueError(f"Missing required CSV columns: {', '.join(missing)}")

    data = data[required].copy()
    data["date"] = pd.to_datetime(data["date"], format="%Y-%m-%d", errors="coerce")
    if data["date"].isna().any():
        raise ValueError("Every row must have a valid date in YYYY-MM-DD format.")

    data["date"] = data["date"].dt.normalize()
    data = data.loc[data["date"].dt.year.eq(YEAR)].copy()
    if data.empty:
        raise ValueError(f"The CSV has no dates in {YEAR}.")
    if data["date"].duplicated().any():
        raise ValueError(f"The CSV has duplicate dates in {YEAR}.")

    for column in MEASUREMENTS:
        values = pd.to_numeric(data[column], errors="coerce")
        if (data[column].notna() & values.isna()).any():
            raise ValueError(f"The {column} column contains nonnumeric values.")
        data[column] = values.where(np.isfinite(values))

    # Missing precipitation gives an unknown rain classification.
    precipitation = data["precipitation"]
    data["rainy_day"] = precipitation.gt(0).astype("boolean").where(precipitation.notna())
    return data.sort_values("date").reset_index(drop=True)


def pm25_summary(data):
    """Return the observed-day count, mean and sample standard deviation."""
    values = data["pm25"].dropna().to_numpy(dtype=float)
    days = len(values)
    return {
        "days": days,
        "mean": float(np.mean(values)) if days else np.nan,
        "std": float(np.std(values, ddof=1)) if days > 1 else np.nan,
    }


def monthly_pm25(data):
    """Summarize daily PM2.5 by calendar month, including unobserved months."""
    months = pd.date_range(f"{YEAR}-01-01", periods=12, freq="MS", name="month")
    monthly = data.groupby(pd.Grouper(key="date", freq="MS"))["pm25"].agg(
        days="count", mean="mean", std="std"
    )
    monthly = monthly.reindex(months)
    monthly["days"] = monthly["days"].fillna(0).astype(int)
    return monthly


def weather_correlation(data, variable):
    """Return the paired-day count and Pearson r for temperature or wind speed."""
    if variable not in ("temperature", "wind_speed"):
        raise ValueError("Choose temperature or wind_speed for correlation.")

    pairs = data[[variable, "pm25"]].to_numpy(dtype=float, na_value=np.nan)
    pairs = pairs[np.isfinite(pairs).all(axis=1)]
    days = len(pairs)
    if days < 2 or np.any(np.ptp(pairs, axis=0) == 0):
        return days, np.nan

    return days, float(np.corrcoef(pairs, rowvar=False)[0, 1])


def compare_rainy_days(data):
    """Summarize daily PM2.5 when precipitation is zero or greater than zero."""
    comparison = data.groupby("rainy_day")["pm25"].agg(
        days="count", mean="mean", std="std"
    )
    comparison = comparison.reindex([False, True])
    comparison.index = pd.Index(["Dry", "Rainy"], name="weather")
    comparison["days"] = comparison["days"].fillna(0).astype(int)
    return comparison
