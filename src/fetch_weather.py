
import requests
import pandas as pd


def fetch_weather_data():
    url = "https://archive-api.open-meteo.com/v1/archive"

    params = {
        "latitude": 34.06639,
        "longitude": -118.22667,
        "start_date": "2025-01-01",
        "end_date": "2025-12-31",
        "daily": [
            "temperature_2m_mean",
            "precipitation_sum",
            "wind_speed_10m_max"
        ],
        "timezone": "America/Los_Angeles"
    }

    response = requests.get(
        url,
        params=params,
        timeout=30
    )
    response.raise_for_status()

    daily = response.json()["daily"]

    df = pd.DataFrame({
        "date": daily["time"],
        "temperature": daily["temperature_2m_mean"],
        "precipitation": daily["precipitation_sum"],
        "wind_speed": daily["wind_speed_10m_max"]
    })

    df["date"] = pd.to_datetime(df["date"])

    return df


if __name__ == "__main__":
    df = fetch_weather_data()

    print("Weather records:", len(df))
    print(df.head())

    df.to_csv("data/weather_2025.csv", index=False)
    print("Saved to data/weather_2025.csv")
