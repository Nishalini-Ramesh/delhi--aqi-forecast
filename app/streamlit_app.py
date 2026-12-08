import json
import joblib
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Delhi AQI Forecaster", layout="wide")


@st.cache_data
def load_data():
    return pd.read_csv("data/processed/model_data_full_v2.csv", parse_dates=["date"], index_col="date")


@st.cache_resource
def load_models():
    with open("models/final_models_info.json") as f:
        info = json.load(f)
    return info, joblib.load("models/final_model_C.joblib"), joblib.load("models/final_model_D.joblib")


def category(aqi):
    for limit, name in ((50, "Good"), (100, "Satisfactory"), (200, "Moderate"), (300, "Poor"), (400, "Very Poor")):
        if aqi <= limit:
            return name
    return "Severe"


def interval(pred, half_width):
    return max(0.0, pred - half_width), min(500.0, pred + half_width)


data = load_data()
info, model_C, model_D = load_models()

st.title("Delhi AQI Forecaster: Anand Vihar")
st.write("Predicts **tomorrow's** average AQI from today's AQI, recent history, weather and farm-fire counts.")

days = data.index[data.index >= "2023-01-01"]      # 2023 = the final-test year
chosen = st.selectbox("Choose a day (today)", days, index=len(days) // 2,
                      format_func=lambda d: d.strftime("%d %b %Y"))
row = data.loc[[chosen]]

today = float(row["AQI"].iloc[0])
actual = float(row[info["target"]].iloc[0])
pred_C = float(model_C.predict(row[info["features_C"]])[0])
pred_D = float(model_D.predict(row[info["features_D"]])[0])
lo_C, hi_C = interval(pred_C, info["q_C"])
lo_D, hi_D = interval(pred_D, info["q_D"])

c1, c2, c3, c4 = st.columns(4)
c1.metric("Today's AQI", f"{today:.0f}", category(today), delta_color="off")
c2.metric("Model C: no weather forecast needed", f"{pred_C:.0f}", f"90% range {lo_C:.0f} to {hi_C:.0f}", delta_color="off")
c3.metric("Model D: uses tomorrow's weather", f"{pred_D:.0f}", f"90% range {lo_D:.0f} to {hi_D:.0f}", delta_color="off")
c4.metric("Actual tomorrow", f"{actual:.0f}", category(actual), delta_color="off")

st.caption("Model D assumes tomorrow's weather is known in advance (a perfect forecast). "
           "Real forecasts have errors, so Model C is the safer number.")

st.subheader("AQI over the 30 days before the chosen day")
st.line_chart(data.loc[chosen - pd.Timedelta(days=30): chosen, ["AQI"]])