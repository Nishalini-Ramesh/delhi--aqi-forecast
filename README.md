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

## Next steps
Baseline model, LightGBM, time-based validation, SHAP explanations, prediction intervals, Streamlit app.