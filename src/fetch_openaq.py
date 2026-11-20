
import os
import requests
import pandas as pd


def fetch_openaq_data():
    api_key = os.environ.get("OPENAQ_API_KEY")

    if not api_key:
        raise ValueError("OPENAQ_API_KEY is not set.")

    url = (
        "https://api.openaq.org/v3/"
        "sensors/10141094/days"
    )

    headers = {"X-API-Key": api_key}

    params = {
        "date_from": "2025-01-01",
        "date_to": "2026-01-01",
        "limit": 1000
    }

    response = requests.get(
        url,
        headers=headers,
        params=params,
        timeout=30
    )
    response.raise_for_status()

    records = response.json().get("results", [])

    rows = []

    for record in records:
        date_info = record.get("period", {}).get(
            "datetimeFrom", {}
        )
        local_date = date_info.get("local", "")[:10]

        if not local_date.startswith("2025-"):
            continue

        rows.append({
            "date": local_date,
            "pm25": record.get("value")
        })

    df = pd.DataFrame(rows, columns=["date", "pm25"])

    df["date"] = pd.to_datetime(df["date"])
    df["pm25"] = pd.to_numeric(
        df["pm25"], errors="coerce"
    )

    df = df.dropna(subset=["date", "pm25"])
    df = df.drop_duplicates(subset=["date"])
    df = df.sort_values("date").reset_index(drop=True)

    return df


if __name__ == "__main__":
    df = fetch_openaq_data()

    print("PM2.5 records:", len(df))
    print(df.head())

    df.to_csv("data/openaq_2025.csv", index=False)
    print("Saved to data/openaq_2025.csv")
