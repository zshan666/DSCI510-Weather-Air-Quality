"""Run the Los Angeles weather and PM2.5 analyses from the command line."""

import argparse
import math
import sys
from pathlib import Path

import matplotlib

from src.analysis import (
    compare_rainy_days,
    load_data,
    monthly_pm25,
    pm25_summary,
    weather_correlation,
)


PROJECT_DIR = Path(__file__).resolve().parent
PM25_UNIT = "µg/m³"
TOPICS = {
    "trend": "PM2.5 over the year",
    "temperature": "Mean temperature and PM2.5",
    "wind_speed": "Maximum wind speed and PM2.5",
    "rain": "Rainy vs dry days",
}


def format_number(value, digits=2):
    return f"{value:.{digits}f}" if math.isfinite(value) else "N/A"


def print_group_summary(groups, heading):
    print(f"{heading:<10}{'Days':>6}{'Mean':>9}{'Sample SD':>12}")
    for label, row in groups.iterrows():
        print(
            f"{label:<10}{int(row['days']):>6}"
            f"{format_number(row['mean']):>9}{format_number(row['std']):>12}"
        )


def print_results(data, topic):
    print(f"\n{TOPICS[topic]}")
    if topic == "trend":
        annual = pm25_summary(data)
        print(
            f"2025 mean {format_number(annual['mean'])} {PM25_UNIT}, "
            f"sample SD {format_number(annual['std'])} {PM25_UNIT} "
            f"({annual['days']} days with PM2.5)."
        )
        observed = data.dropna(subset=["pm25"])
        if not observed.empty:
            peak = observed.loc[observed["pm25"].idxmax()]
            print(
                f"Highest daily value {peak['pm25']:.2f} {PM25_UNIT} "
                f"on {peak['date']:%Y-%m-%d}."
            )
        monthly = monthly_pm25(data)
        monthly.index = monthly.index.strftime("%b")
        print(f"Monthly mean and sample SD are in {PM25_UNIT}.")
        print_group_summary(monthly, "Month")
    elif topic == "rain":
        groups = compare_rainy_days(data)
        print(f"Rainy days have precipitation above 0 mm. Mean and SD are in {PM25_UNIT}.")
        print_group_summary(groups, "Weather")
        difference = groups.loc["Dry", "mean"] - groups.loc["Rainy", "mean"]
        print(f"Dry minus rainy mean {format_number(difference)} {PM25_UNIT}.")
    else:
        days, correlation = weather_correlation(data, topic)
        print(f"Pearson r = {format_number(correlation, 3)} ({days} paired days).")
        print("Pearson r measures the direction and strength of a linear association.")


def run_menu(run_topic):
    options = dict(zip("1234", TOPICS))
    while True:
        print("\nChoose an analysis")
        for number, topic in options.items():
            print(f"  {number}. {TOPICS[topic]}")
        print("  5. Run all four analyses\n  0. Exit")
        try:
            choice = input("Selection: ").strip()
        except EOFError:
            print()
            return
        if choice == "0":
            return
        if choice == "5":
            for topic in TOPICS:
                run_topic(topic)
        elif choice in options:
            run_topic(options[choice])
        else:
            print("Enter a number from 0 to 5.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--all", action="store_true", help="Run all analyses without the menu.")
    parser.add_argument("--show", action="store_true", help="Also open each chart in a window.")
    parser.add_argument(
        "--data", type=Path, default=PROJECT_DIR / "data" / "merged_2025.csv",
        help="Path to the merged daily CSV.",
    )
    parser.add_argument(
        "--output-dir", type=Path, default=PROJECT_DIR / "figures",
        help="Directory for generated PNG files.",
    )
    args = parser.parse_args()

    if not args.show:
        matplotlib.use("Agg")
    from matplotlib import pyplot as plt
    from src.visualization import PLOT_FILENAMES, build_plot

    can_show = args.show and matplotlib.get_backend().lower() != "agg"
    if args.show and not can_show:
        print("Chart windows are unavailable here. PNG files will still be saved.", file=sys.stderr)

    def run_topic(topic):
        print_results(data, topic)
        args.output_dir.mkdir(parents=True, exist_ok=True)
        output = (args.output_dir / PLOT_FILENAMES[topic]).resolve()
        figure = build_plot(data, topic)
        try:
            figure.savefig(output, dpi=160)
            print(f"Chart saved to {output}")
            if can_show:
                plt.show()
        finally:
            plt.close(figure)

    try:
        data = load_data(args.data)
        print(f"Los Angeles weather and air quality in 2025 | {len(data)} daily records")
        if args.all:
            for topic in TOPICS:
                run_topic(topic)
        else:
            run_menu(run_topic)
    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\nExiting.")
        return 130
    return 0


if __name__ == "__main__":
    sys.exit(main())
