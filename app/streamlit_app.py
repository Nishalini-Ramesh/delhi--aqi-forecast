import json
import joblib
import altair as alt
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
st.write("Predicts **tomorrow's** average AQI from today's AQI, the last hours of today, recent history, weather and farm-fire counts. "
         "The 90% range shows how far off a typical prediction can be.")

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
c1.metric("Today's AQI", f"{today:.0f}")
c1.caption(category(today))
c2.metric("Model C: no weather forecast needed", f"{pred_C:.0f}")
c2.caption(f"90% range: {lo_C:.0f} to {hi_C:.0f}")
c3.metric("Model D: uses tomorrow's weather", f"{pred_D:.0f}")
c3.caption(f"90% range: {lo_D:.0f} to {hi_D:.0f}")
c4.metric("Actual tomorrow", f"{actual:.0f}")
c4.caption(category(actual))

st.caption("Model D assumes tomorrow's weather is known in advance (a perfect forecast). "
           "Real forecasts have errors, so Model C is the safer number.")

st.subheader("AQI over the 30 days before the chosen day")
chart_data = data.loc[chosen - pd.Timedelta(days=30): chosen, ["AQI"]].reset_index()
chart = alt.Chart(chart_data).mark_line(point=True).encode(
    x=alt.X("date:T", title="Date"),
    y=alt.Y("AQI:Q", title="AQI", scale=alt.Scale(domain=[0, 500])),
)
st.altair_chart(chart, use_container_width=True)

st.divider()
st.subheader("How good is it? Final test on 2023")
st.write("The models were fitted on 2017 to 2022 and tested once on 2023, which they had never seen. "
         "The baseline is the simple guess \"tomorrow = today\".")
results = pd.read_csv("data/processed/final_test_results.csv")
st.dataframe(results, hide_index=True, use_container_width=True)
st.image("images/15_final_test_2023.png", caption="2023 final test: actual vs predicted")

st.subheader("Limitations")
st.markdown(
    "- The app replays past days of 2023. It does not fetch live data.\n"
    "- Model D assumes tomorrow's weather is known exactly. With realistic forecast errors, Model C is the safer choice.\n"
    "- In Oct to Nov (post-monsoon) the models are slightly worse than the baseline.\n"
    "- The 90% ranges are wide (about ±78 AQI points). Predictions are estimates, not exact values.\n"
    "- Results are for one station (Anand Vihar) and only the days of 2023 with enough hourly readings (229 days)."
)