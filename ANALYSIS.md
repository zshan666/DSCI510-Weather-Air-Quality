# Weather and PM2.5 in Los Angeles in 2025

The analysis used 365 matched daily observations from January 1 through December 31, 2025. The merged data pairs daily OpenAQ PM2.5 measurements from one Los Angeles monitoring site with daily mean temperature, total precipitation, and maximum wind speed from Open-Meteo for the study area. Across the year, daily PM2.5 averaged 13.28 µg/m³.

## Methods

The analysis starts from `data/merged_2025.csv`, which combines the two source series by local calendar date. We used pandas to organize observations by date, group daily PM2.5 values by month, and split observations into rainy and dry days. A day counted as rainy when its precipitation total exceeded 0 mm. We used NumPy to calculate descriptive statistics and Pearson correlation coefficients. The correlations paired one weather value and one PM2.5 value per day. Pearson’s *r* describes the direction and strength of a linear relationship. Matplotlib plots show the time series, the two weather relationships, and the rainy-day comparison.

## How PM2.5 changed over the year in Los Angeles?

January had the highest monthly mean at 20.56 µg/m³ across 31 days. The mean then fell to 11.90 in February and reached its annual low of 8.44 in March across 31 days. Monthly means rose through spring and early summer to 15.34 in July, then reached 16.61 in December. The highest individual day was July 5 at 130.0 µg/m³. The daily and monthly plots show how individual spikes can occur even in months whose averages are below January’s. [Daily and monthly PM2.5](figures/pm25_trend.png)

## Is there a relationship between daily average temperature and Pm2.5 concentration?

Daily mean temperature and PM2.5 had a Pearson correlation of *r* = 0.009 across 365 matched days. The result indicates almost no linear association at this site over the year. PM2.5 concentrations varied widely at some similar temperatures. [Temperature and PM2.5 scatter plot](figures/temperature_pm25.png)

## How does wind speed relate to PM2.5 concentration?

Daily maximum wind speed and PM2.5 had a Pearson correlation of *r* = −0.141 across 365 matched days. Higher maximum wind speeds were weakly associated with lower daily PM2.5, with substantial variation at similar speeds. A day's peak wind speed gives little information about how long windy conditions lasted. [Wind speed and PM2.5 scatter plot](figures/wind_speed_pm25.png)

## Is there a difference in PM2.5 concentration between rainy and non-rainy days?

Mean PM2.5 was 7.02 µg/m³ on 59 rainy days and 14.49 µg/m³ on 306 dry days, a difference of 7.47 µg/m³. The sample standard deviation was 3.28 µg/m³ on rainy days and 11.07 µg/m³ on dry days, indicating greater day-to-day variation during dry conditions. Rainy days were unevenly distributed across the year. March had 12 rainy days, while August had zero, so seasonal differences could contribute to the gap between groups. [Rainy and dry day PM2.5 comparison](figures/rainy_vs_dry_pm25.png)

## Limitations and reproduction

The results describe one monitoring site for one year. The comparisons use daily observations and do not control for season, emissions, or weather variables acting together. Unusually high PM2.5 days can affect monthly means and Pearson correlations. Extending the analysis to more sites and years and comparing rainy and dry days within the same season would help assess how broadly these findings apply.

From the repository root, with the project dependencies installed, run `python main.py --all` to reproduce the summaries and figures from the bundled data.
