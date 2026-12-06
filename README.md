# Delhi AQI Forecaster

Predict tomorrow's air quality (AQI) at Anand Vihar, Delhi, and explain what drives it.

## Problem
Delhi's air quality is among the worst in the world in winter. This project builds a model that forecasts the next day's AQI using past AQI, weather, farm-fire counts and festival dates.

## Data sources
- Hourly AQI: Anand Vihar station, 2017-2023, from OpenCity "Delhi Hourly Air Quality Reports"
- Weather: Open-Meteo Historical Weather API
- Farm fires: NASA FIRMS (VIIRS S-NPP, box around Punjab, Haryana and Delhi), low-confidence detections removed
- Diwali dates: checked against two public calendar sources

## What I did so far (Week 1)
- Converted a calendar-shaped CSV into a clean hourly table
- Merged AQI, weather and fire data into one daily table
- Kept days with at least 18 of 24 hourly readings (1843 days)
- Built lag features (yesterday's AQI, 7-day average, 3-day fire count) and the target (tomorrow's AQI), giving 1389 model-ready rows

## First findings
![AQI by month](images/02_aqi_by_month.png)
- Average daily AQI is highest in December (about 381) and November (about 379), and lowest in July (about 142).
- From October to February the monthly average stays above 300, which is the "Very Poor" range of the Indian AQI scale. From July to September it stays near 140 to 150.
- Farm-fire detections peak in October and November, right before the highest AQI months.
![Fires vs AQI](images/03_fires_vs_aqi.png)
- Around Diwali, AQI was already very high in most years (roughly 270 to 490), so the effect of the festival is hard to separate from weather. Diwali is one input to the model, not a guaranteed spike.

## Limitations
- One station only
- 713 of 2,556 days had no usable AQI (no data, or fewer than 18 hourly readings). Missing days per year: 2017: 327 (the station started on 17 October), 2018: 128, 2019: 45, 2020: 65, 2021: 60, 2022: 29, 2023: 59. The longest gap is 50 days.
- AQI is capped at 500, so very bad days look the same

## Week 2: first models (validation year 2022)
Train 2017-2021, validate 2022, test 2023 (test set not used yet).

| Model | MAE | RMSE | MAE vs "tomorrow = today" |
| --- | --- | --- | --- |
| Baseline: tomorrow = today | 45.4 | 61.8 | - |
| Baseline: 7-day average | 63.1 | 86.9 | 39.0% worse |
| **Linear Regression** | **44.1** | **58.3** | **2.9% better** |
| Random Forest | 48.5 | 62.6 | 6.8% worse |
| LightGBM | 49.8 | 64.0 | 9.7% worse |

Linear Regression is the best model so far. It improves MAE by 2.9% and RMSE by 5.7% over the "tomorrow = today" baseline. Its errors are largest in September (71 AQI points) and May (59), and smallest in July (18).

![Actual vs predicted](images/06_actual_vs_predicted.png)

### What I learned
- "Tomorrow = today" is a strong baseline because air quality changes slowly from day to day.
- The tree models (Random Forest, LightGBM) did not beat it. With only about 900 training days they could not learn more than the simple rule.
- In the Random Forest, today's AQI accounts for about 80% of the feature importance, followed by the 7-day average and rain. The models mostly follow today's value, and weather adds only a little so far.
- The 2.9% gain is small and was measured on 267 days, so I treat it as a first result and not as proof.

## Week 2: feature tests, tuning and model choice (validation year 2022)
Train 2017-2021, validate 2022, test 2023 (test set not used yet). Baseline = "tomorrow's AQI equals today's" (MAE 45.4, RMSE 61.8).

### Which inputs help? (MAE, lower is better)
| Model | A: base (14) | B: + tomorrow's weather (19) | C: + history (21) | D: + both (26) |
| --- | --- | --- | --- | --- |
| Linear Regression | 44.1 | 40.6 | 43.5 | **39.6** |
| Random Forest | 48.5 | 43.7 | 47.9 | 43.3 |
| LightGBM | 49.8 | 42.8 | 48.6 | 42.3 |

### Final comparison (feature set D, tuned with time-series cross-validation)
| Model | MAE | RMSE | MAE vs baseline |
| --- | --- | --- | --- |
| Baseline: tomorrow = today | 45.4 | 61.8 | - |
| **Linear Regression** | **39.6** | **52.8** | **12.8% better** |
| Ridge (tuned) | 39.7 | 52.9 | 12.6% better |
| LightGBM (tuned) | 42.4 | 55.6 | 6.6% better |

The best model beats the baseline on 61.4% of days.

### Important: two scenarios
- **With perfect knowledge of tomorrow's weather** (feature set D): 12.8% better than the baseline. This is an upper limit, because it uses the weather that actually happened, as if the forecast were perfect.
- **With no future information** (feature set C): 4.2% better (MAE 43.5). This is the safe, deployable number.
- A real weather forecast would land between the two.

### By season (best model vs baseline, MAE)
| Season | Model | Baseline |
| --- | --- | --- |
| Winter (Dec-Feb) | 36.0 | 46.7 |
| Summer (Mar-Jun) | 41.1 | 49.3 |
| Monsoon (Jul-Sep) | 44.0 | 44.5 |
| Post-monsoon (Oct-Nov) | 36.6 | 34.5 |

### What I learned
- About two-thirds of the improvement comes from tomorrow's weather. History features add a smaller gain.
- Tuning gave no real gain: with about 900 training days, a simple linear model works as well as tuned models.
- The model is clearly better in winter and summer, but slightly worse than the baseline in Oct-Nov, which I will investigate next.
- Results come from one validation year, so the final test on 2023 will be the real check.

## Next steps
SHAP explanations, a closer look at Oct-Nov errors, a forecast-error stress test, prediction intervals, one final test on 2023, a Streamlit app.