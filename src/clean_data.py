
from pathlib import Path
import pandas as pd


DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def clean_and_merge_data():
    air_path = DATA_DIR / "openaq_2025.csv"
    weather_path = DATA_DIR / "weather_2025.csv"

    air = pd.read_csv(air_path, parse_dates=["date"])
    weather = pd.read_csv(
        weather_path, parse_dates=["date"]
    )

    print("Air quality records:", len(air))
    print("Weather records:", len(weather))

    # Remove missing values and duplicate dates
    air = air.dropna(subset=["date", "pm25"])
    air = air.drop_duplicates(subset=["date"])

    weather = weather.dropna(
        subset=["date", "temperature",
                "precipitation", "wind_speed"]
    )
    weather = weather.drop_duplicates(subset=["date"])

    # Merge both datasets by date
    merged = pd.merge(
        air,
        weather,
        on="date",
        how="inner",
        validate="one_to_one"
    )

    merged = merged.sort_values("date")
    merged = merged.reset_index(drop=True)

    # Identify rainy and non-rainy days
    merged["rainy_day"] = (
        merged["precipitation"] > 0
    )

    print("Merged records:", len(merged))
    print("Missing values:")
    print(merged.isnull().sum())
    print(merged.head())

    return merged


if __name__ == "__main__":
    df = clean_and_merge_data()

    output_path = DATA_DIR / "merged_2025.csv"
    df.to_csv(output_path, index=False)

    print("Saved to:", output_path)
