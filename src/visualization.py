"""Matplotlib charts for the four Los Angeles air quality questions."""

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .analysis import compare_rainy_days, monthly_pm25, weather_correlation


PLOT_FILENAMES = {
    "trend": "pm25_trend.png",
    "temperature": "temperature_pm25.png",
    "wind_speed": "wind_speed_pm25.png",
    "rain": "rainy_vs_dry_pm25.png",
}

WEATHER_LABELS = {
    "temperature": "Daily mean temperature (°C)",
    "wind_speed": "Daily maximum wind speed (km/h)",
}

PM25_LABEL = "PM2.5 (µg/m³)"
TEXT = "#1d2b3b"
BLUE = "#156a92"
GRID = "#e2e9ef"


def _style_axis(ax, title):
    ax.set_title(title, loc="left", fontsize=13, fontweight="bold", color=TEXT)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color=GRID)
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color("#a9b6c3")
    ax.tick_params(colors=TEXT)
    ax.set_ylabel(PM25_LABEL, color=TEXT)


def _trend_plot(data):
    monthly = monthly_pm25(data)
    months = monthly.index
    first_day = months[0]
    last_day = months[-1] + pd.offsets.MonthEnd()
    dates = pd.date_range(first_day, last_day, freq="D")
    daily = data.set_index("date")["pm25"].reindex(dates)

    fig, (daily_ax, monthly_ax) = plt.subplots(
        2, 1, sharex=True, figsize=(9, 6.5), layout="constrained"
    )
    fig.suptitle("Daily and monthly PM2.5 in Los Angeles", fontweight="bold", color=TEXT)
    daily_ax.plot(daily.index, daily, color=BLUE, linewidth=1.1, marker=".", markersize=2)
    monthly_ax.plot(
        months + pd.Timedelta(days=14), monthly["mean"],
        color=BLUE, marker="o", markersize=5, linewidth=2,
    )
    _style_axis(daily_ax, "Daily concentration")
    _style_axis(monthly_ax, "Monthly mean concentration")
    daily_ax.set_ylim(bottom=0)
    monthly_ax.set_ylim(bottom=0)
    monthly_ax.set_xlim(first_day, last_day)
    monthly_ax.xaxis.set_major_locator(mdates.MonthLocator(bymonthday=15))
    monthly_ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
    monthly_ax.set_xlabel(str(first_day.year), color=TEXT)
    return fig


def _weather_plot(data, variable):
    pairs = data[[variable, "pm25"]].to_numpy(dtype=float, na_value=np.nan)
    pairs = pairs[np.isfinite(pairs).all(axis=1)]
    count, correlation = weather_correlation(data, variable)

    fig, ax = plt.subplots(figsize=(8, 4.8), layout="constrained")
    ax.scatter(pairs[:, 0], pairs[:, 1], s=18, color=BLUE, alpha=0.55, linewidths=0)
    title = {
        "temperature": "Daily temperature and PM2.5",
        "wind_speed": "Daily wind speed and PM2.5",
    }[variable]
    _style_axis(ax, title)
    ax.set_xlabel(WEATHER_LABELS[variable], color=TEXT)
    ax.set_ylim(bottom=0)
    correlation_label = "Pearson r unavailable"
    if np.isfinite(correlation):
        correlation_label = f"Pearson r = {correlation:.3f}"
    ax.set_title(
        f"{correlation_label}  |  {count} paired days", loc="right", fontsize=10, color=TEXT,
    )
    return fig


def _rain_plot(data):
    groups = compare_rainy_days(data)
    fig, ax = plt.subplots(figsize=(7, 4.8), layout="constrained")
    positions = [0, 1]
    ax.bar(positions, groups["mean"], width=0.52, color=["#875330", BLUE])
    labels = [f"{group}\n{days} days" for group, days in groups["days"].items()]
    ax.set_xticks(positions, labels)
    ax.margins(x=0.28, y=0.18)
    _style_axis(ax, "Mean PM2.5 on dry and rainy days")
    ax.set_xlabel("Rainy days recorded more than 0 mm of precipitation", color=TEXT)
    ax.set_ylim(bottom=0)
    for position, mean in zip(positions, groups["mean"]):
        observed = np.isfinite(mean)
        label = f"{mean:.2f}" if observed else "No observations"
        ax.annotate(
            label, (position, mean if observed else 0), xytext=(0, 5),
            textcoords="offset points", ha="center", color=TEXT,
        )
    return fig


def build_plot(data, topic):
    """Return a figure suitable for display or saving by the application."""
    if topic == "trend":
        return _trend_plot(data)
    if topic in WEATHER_LABELS:
        return _weather_plot(data, topic)
    if topic == "rain":
        return _rain_plot(data)
    raise ValueError(f"Unknown plot topic: {topic}")
