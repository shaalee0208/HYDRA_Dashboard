
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import joblib


# =====================================
# PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="HYDRA Dashboard",
    page_icon="💧",
    layout="wide"
)


# =====================================
# HYDRA DARK AQUA THEME
# =====================================

st.markdown("""
<style>

/* Main Application Background */

.stApp {
    background:
        radial-gradient(
            circle at 5% 5%,
            rgba(45, 212, 191, 0.08),
            transparent 30%
        ),
        radial-gradient(
            circle at 95% 90%,
            rgba(56, 189, 248, 0.07),
            transparent 30%
        ),
        #101D1B !important;
    color: #F1F5F3 !important;
}

/* Main Content Area */

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
}

/* General Text */

.stApp,
.stApp p,
.stApp label,
.stApp span,
.stApp li {
    color: #D6E4DE;
}

/* Headings */

h1, h2, h3, h4, h5 {
    color: #F1F5F3 !important;
    font-weight: 700 !important;
}

.stApp h1 {
    letter-spacing: -1px;
}

.stApp h2, .stApp h3 {
    color: #C8F5E6 !important;
}

/* Subtitle and Captions */

[data-testid="stCaptionContainer"] p {
    color: #9BB5AA !important;
}

/* Floating Aqua Bubbles */

.stApp::before {
    content: "";
    position: fixed;
    width: 180px;
    height: 180px;
    top: 15%;
    left: 8%;
    border-radius: 50%;
    background: rgba(45, 212, 191, 0.045);
    box-shadow: 0 0 50px rgba(45, 212, 191, 0.06);
    animation: bubbleFloat 8s ease-in-out infinite;
    pointer-events: none;
    z-index: 0;
}

.stApp::after {
    content: "";
    position: fixed;
    width: 120px;
    height: 120px;
    bottom: 12%;
    right: 10%;
    border-radius: 50%;
    background: rgba(56, 189, 248, 0.045);
    box-shadow: 0 0 40px rgba(56, 189, 248, 0.06);
    animation: bubbleFloat 10s ease-in-out infinite reverse;
    pointer-events: none;
    z-index: 0;
}

/* Metric Cards */

div[data-testid="stHorizontalBlock"] div[data-testid="stMetric"] {
    background: #1C302C !important;
    border: 1px solid #344B44;
    border-radius: 18px;
    padding: 22px 18px;
    box-shadow: 0 6px 20px rgba(0, 0, 0, 0.20);
    transition: all 0.3s ease;
}

div[data-testid="stHorizontalBlock"] div[data-testid="stMetric"]:hover {
    transform: translateY(-4px);
    border-color: #42D6B2;
    box-shadow: 0 10px 25px rgba(0, 0, 0, 0.30);
}

/* Metric Text */

[data-testid="stMetricLabel"] {
    color: #A7BDB5 !important;
}

[data-testid="stMetricValue"] {
    color: #FFFFFF !important;
}

[data-testid="stMetricDelta"] {
    color: #42D6B2 !important;
}

/* Metric Card Accent Colours */

div[data-testid="stHorizontalBlock"] > div:nth-child(1)
[data-testid="stMetric"] {
    border-left: 5px solid #42D6B2;
}

div[data-testid="stHorizontalBlock"] > div:nth-child(2)
[data-testid="stMetric"] {
    border-left: 5px solid #38BDF8;
}

/* Dataframe Container */

[data-testid="stDataFrame"] {
    background: #1C302C !important;
    border: 1px solid #344B44;
    border-radius: 14px;
    overflow: hidden;
}

/* Alerts */

[data-testid="stAlert"] {
    background: #1C302C !important;
    border: 1px solid #344B44 !important;
    border-radius: 14px;
}

[data-testid="stAlert"] p {
    color: #E2F0EA !important;
}

/* Info, Success and Warning Text */

.stAlert [data-testid="stMarkdownContainer"] {
    color: #E2F0EA !important;
}

/* Buttons */

.stButton > button {
    background: #174D43 !important;
    color: #FFFFFF !important;
    border: 1px solid #42D6B2 !important;
    border-radius: 12px;
    transition: all 0.3s ease;
}

.stButton > button:hover {
    background: #237563 !important;
    color: #FFFFFF !important;
    border-color: #42D6B2 !important;
}

/* Links */

.stApp a {
    color: #42D6B2 !important;
}

/* Divider */

hr {
    border-color: #344B44 !important;
}

/* Dataframe and Table Text */

[data-testid="stDataFrame"] *,
[data-testid="stTable"] * {
    color: #E2F0EA;
}

/* Selectbox and Input Fields */

.stApp input,
.stApp textarea {
    background-color: #1C302C !important;
    color: #F1F5F3 !important;
    border-color: #344B44 !important;
}

/* Bubble Animation */

@keyframes bubbleFloat {
    0%, 100% {
        transform: translateY(0);
    }

    50% {
        transform: translateY(-35px);
    }
}

</style>
""", unsafe_allow_html=True)


# =====================================
# PLOTLY DARK CHART THEME
# =====================================

def apply_dark_chart(fig, title, x_title, y_title, height=350):

    fig.update_layout(
        title=dict(
            text=title,
            font=dict(
                color="#F1F5F3",
                size=18
            )
        ),
        paper_bgcolor="#101D1B",
        plot_bgcolor="#1C302C",
        font=dict(
            color="#D6E4DE",
            family="Arial"
        ),
        xaxis=dict(
            title=x_title,
            color="#A7BDB5",
            gridcolor="#344B44",
            linecolor="#344B44",
            zerolinecolor="#344B44"
        ),
        yaxis=dict(
            title=y_title,
            color="#A7BDB5",
            gridcolor="#344B44",
            linecolor="#344B44",
            zerolinecolor="#344B44"
        ),
        legend=dict(
            font=dict(color="#D6E4DE"),
            bgcolor="rgba(28,48,44,0.5)"
        ),
        height=height,
        hovermode="x unified",
        hoverlabel=dict(
            bgcolor="#263D36",
            font_color="#FFFFFF",
            bordercolor="#42D6B2"
        ),
        margin=dict(
            l=30,
            r=30,
            t=65,
            b=40
        )
    )

    return fig


# =====================================
# DASHBOARD HEADER
# =====================================

st.title("💧 Smart Hydroponic Monitoring Dashboard")

st.subheader(
    "HYDRA | Smart Hydroponic Water and Nutrient Monitoring System"
)

st.markdown("---")


# =====================================
# LOAD DATASET
# =====================================

@st.cache_data
def load_data():

    df = pd.read_csv("hydra_period71.csv")

    df["created_date"] = pd.to_datetime(
        df["created_date"]
    )

    df = df.sort_values("created_date")

    return df


df = load_data()


# =====================================
# LOAD MACHINE LEARNING MODELS
# =====================================

models = joblib.load(
    "hydra_linear_regression.pkl"
)

st.success("Machine Learning models loaded successfully!")
st.success("Sample dataset loaded successfully!")


# =====================================
# LATEST SENSOR READINGS
# =====================================

latest_ph = df["water_pH"].iloc[-1]
latest_tds = df["TDS"].iloc[-1]
latest_temp = df["water_temp"].iloc[-1]


# =====================================
# WATER QUALITY MONITORING
# =====================================

st.header("📊 Water Quality Monitoring")

col1, col2 = st.columns(2)

col1.metric(
    "💧 Water Level",
    "-- cm"
)

col2.metric(
    "🧪 TDS",
    f"{latest_tds:.2f} ppm"
)

col3, col4 = st.columns(2)

col3.metric(
    "⚗️ Water pH",
    f"{latest_ph:.2f}"
)

col4.metric(
    "🌡️ Water Temperature",
    f"{latest_temp:.2f} °C"
)

st.caption(
    "Water level data is not available in the current sample dataset."
)

st.markdown("---")


# =====================================
# DATASET INFORMATION
# =====================================

st.header("📁 Dataset Information")

col1, col2 = st.columns(2)

col1.metric(
    "Total Records",
    f"{len(df):,}"
)

col2.metric(
    "Parameters",
    "3"
)

st.write("Latest sensor readings:")

st.dataframe(
    df.tail(5),
    use_container_width=True
)


# =====================================
# HISTORICAL DATA
# =====================================

history = df.tail(60).copy()


# =====================================
# TREND ANALYSIS FUNCTION
# =====================================

def analyse_trend(data, column, tolerance):

    first_value = data[column].iloc[0]
    last_value = data[column].iloc[-1]

    difference = last_value - first_value

    if difference > tolerance:
        direction = "Increasing"
        icon = "📈"

    elif difference < -tolerance:
        direction = "Decreasing"
        icon = "📉"

    else:
        direction = "Relatively Stable"
        icon = "➡️"

    return {
        "first": first_value,
        "latest": last_value,
        "difference": difference,
        "direction": direction,
        "icon": icon,
        "minimum": data[column].min(),
        "maximum": data[column].max()
    }


# =====================================
# OVERALL WATER QUALITY SUMMARY
# =====================================

st.markdown("---")

st.header("💧 Overall Water Quality Summary")

st.write(
    "A summary of the latest readings and historical "
    "changes based on the selected 60-record window."
)

tds_trend = analyse_trend(
    history, "TDS", 1.0
)

ph_trend = analyse_trend(
    history, "water_pH", 0.02
)

temp_trend = analyse_trend(
    history, "water_temp", 0.05
)

trend_results = [
    ("TDS", tds_trend),
    ("Water pH", ph_trend),
    ("Water Temperature", temp_trend)
]

stable_count = sum(
    1 for name, result in trend_results
    if result["direction"] == "Relatively Stable"
)

if stable_count == 3:

    st.success(
        "All three monitored parameters show relatively "
        "stable changes over the selected period."
    )

elif stable_count >= 1:

    st.info(
        f"{stable_count} out of 3 parameters show relatively "
        "stable changes. Other parameters show an increasing "
        "or decreasing trend."
    )

else:

    st.warning(
        "Changes are observed in all three monitored parameters. "
        "Continue monitoring their readings."
    )


# Overall Parameter Summary

col1, col2, col3 = st.columns(3)

with col1:

    st.subheader("🧪 TDS")

    st.metric(
        "Latest Reading",
        f"{latest_tds:.2f} ppm"
    )

    st.write(
        f"{tds_trend['icon']} {tds_trend['direction']}"
    )

with col2:

    st.subheader("⚗️ Water pH")

    st.metric(
        "Latest Reading",
        f"{latest_ph:.2f}"
    )

    st.write(
        f"{ph_trend['icon']} {ph_trend['direction']}"
    )

with col3:

    st.subheader("🌡️ Temperature")

    st.metric(
        "Latest Reading",
        f"{latest_temp:.2f} °C"
    )

    st.write(
        f"{temp_trend['icon']} {temp_trend['direction']}"
    )

st.caption(
    "Trend direction is calculated by comparing the first "
    "and latest readings in the selected historical window. "
    "It does not represent a water quality safety assessment."
)


# =====================================
# HISTORICAL DATA VISUALIZATION
# =====================================

st.markdown("---")

st.header("📈 Water Quality Trends")

st.info(
    "Historical trends display the latest 60 records "
    "from the sample dataset."
)


# =====================================
# TDS HISTORICAL TREND
# =====================================

fig_tds = go.Figure()

fig_tds.add_trace(
    go.Scatter(
        x=history["created_date"],
        y=history["TDS"],
        mode="lines",
        name="Historical TDS",
        line=dict(
            color="#42D6B2",
            width=2.5
        )
    )
)

apply_dark_chart(
    fig_tds,
    "TDS Historical Trend",
    "Time",
    "TDS (ppm)"
)

st.plotly_chart(
    fig_tds,
    use_container_width=True
)


# TDS Trend Summary

st.markdown("#### 🔍 TDS Trend Analysis")

st.write(
    f"""
    - **Trend:** {tds_trend['icon']} {tds_trend['direction']}
    - **Starting value:** {tds_trend['first']:.2f} ppm
    - **Latest value:** {tds_trend['latest']:.2f} ppm
    - **Minimum value:** {tds_trend['minimum']:.2f} ppm
    - **Maximum value:** {tds_trend['maximum']:.2f} ppm
    """
)

if tds_trend["direction"] == "Increasing":

    st.info(
        "TDS concentration has increased over the selected "
        "period. Monitor changes in dissolved substances."
    )

elif tds_trend["direction"] == "Decreasing":

    st.info(
        "TDS concentration has decreased over the selected "
        "period. Continue observing the nutrient solution."
    )

else:

    st.success(
        "TDS readings show relatively small changes "
        "over the selected period."
    )


# =====================================
# pH HISTORICAL TREND
# =====================================

fig_ph = go.Figure()

fig_ph.add_trace(
    go.Scatter(
        x=history["created_date"],
        y=history["water_pH"],
        mode="lines",
        name="Historical pH",
        line=dict(
            color="#A78BFA",
            width=2.5
        )
    )
)

apply_dark_chart(
    fig_ph,
    "Water pH Historical Trend",
    "Time",
    "pH Value"
)

st.plotly_chart(
    fig_ph,
    use_container_width=True
)


# pH Trend Summary

st.markdown("#### 🔍 Water pH Trend Analysis")

st.write(
    f"""
    - **Trend:** {ph_trend['icon']} {ph_trend['direction']}
    - **Starting value:** {ph_trend['first']:.2f}
    - **Latest value:** {ph_trend['latest']:.2f}
    - **Minimum value:** {ph_trend['minimum']:.2f}
    - **Maximum value:** {ph_trend['maximum']:.2f}
    """
)

if ph_trend["direction"] == "Increasing":

    st.info(
        "The pH level has increased over the selected period, "
        "indicating a shift towards higher pH values."
    )

elif ph_trend["direction"] == "Decreasing":

    st.info(
        "The pH level has decreased over the selected period, "
        "indicating a shift towards lower pH values."
    )

else:

    st.success(
        "The pH readings show relatively small changes "
        "over the selected period."
    )


# =====================================
# TEMPERATURE HISTORICAL TREND
# =====================================

fig_temp = go.Figure()

fig_temp.add_trace(
    go.Scatter(
        x=history["created_date"],
        y=history["water_temp"],
        mode="lines",
        name="Historical Temperature",
        line=dict(
            color="#FBBF24",
            width=2.5
        )
    )
)

apply_dark_chart(
    fig_temp,
    "Water Temperature Historical Trend",
    "Time",
    "Temperature (°C)"
)

st.plotly_chart(
    fig_temp,
    use_container_width=True
)


# Temperature Trend Summary

st.markdown("#### 🔍 Water Temperature Trend Analysis")

st.write(
    f"""
    - **Trend:** {temp_trend['icon']} {temp_trend['direction']}
    - **Starting value:** {temp_trend['first']:.2f} °C
    - **Latest value:** {temp_trend['latest']:.2f} °C
    - **Minimum value:** {temp_trend['minimum']:.2f} °C
    - **Maximum value:** {temp_trend['maximum']:.2f} °C
    """
)

if temp_trend["direction"] == "Increasing":

    st.info(
        "Water temperature has increased over the selected "
        "period. Monitor the temperature for further changes."
    )

elif temp_trend["direction"] == "Decreasing":

    st.info(
        "Water temperature has decreased over the selected "
        "period. Continue observing temperature variations."
    )

else:

    st.success(
        "Water temperature shows relatively small changes "
        "over the selected period."
    )


# =====================================
# WATER QUALITY PREDICTION
# =====================================

st.markdown("---")

st.header("🤖 Water Quality Prediction")

st.info(
    "Prediction for the next 5 minutes using Linear Regression."
)


# =====================================
# PREPARE PREDICTION INPUT
# =====================================

latest_data = df[
    ["water_pH", "TDS", "water_temp"]
].iloc[-1]

st.write("Current readings used for prediction:")

st.write(latest_data)


# =====================================
# GENERATE PREDICTION
# =====================================

feature_names = [
    "water_pH", "TDS", "water_temp",

    "water_pH_lag_1",
    "water_pH_lag_2",
    "water_pH_lag_3",
    "water_pH_lag_4",
    "water_pH_lag_5",

    "TDS_lag_1",
    "TDS_lag_2",
    "TDS_lag_3",
    "TDS_lag_4",
    "TDS_lag_5",

    "water_temp_lag_1",
    "water_temp_lag_2",
    "water_temp_lag_3",
    "water_temp_lag_4",
    "water_temp_lag_5"
]

sensor_cols = [
    "water_pH",
    "TDS",
    "water_temp"
]

input_data = []

# Current readings

input_data.extend(
    df[sensor_cols].iloc[-1].values
)

# Previous 5 readings grouped by parameter

for col in sensor_cols:

    for lag in range(1, 6):

        input_data.append(
            df[col].iloc[-(lag + 1)]
        )

input_df = pd.DataFrame(
    [input_data],
    columns=feature_names
)


# =====================================
# PREDICT FUTURE WATER QUALITY
# =====================================

pred_ph = models[
    "water_pH_future"
].predict(input_df)[0]

pred_tds = models[
    "TDS_future"
].predict(input_df)[0]

pred_temp = models[
    "water_temp_future"
].predict(input_df)[0]


# =====================================
# DISPLAY PREDICTION RESULTS
# =====================================

st.subheader(
    "🔮 Predicted Readings (Next 5 Minutes)"
)

col1, col2, col3 = st.columns(3)

col1.metric(
    "⚗️ Predicted pH",
    f"{pred_ph:.2f}",
    delta=f"{pred_ph - latest_ph:+.2f}"
)

col2.metric(
    "🧪 Predicted TDS",
    f"{pred_tds:.2f} ppm",
    delta=f"{pred_tds - latest_tds:+.2f} ppm"
)

col3.metric(
    "🌡️ Predicted Temperature",
    f"{pred_temp:.2f} °C",
    delta=f"{pred_temp - latest_temp:+.2f} °C"
)


# =====================================
# PREDICTION INSIGHTS
# =====================================

st.markdown("---")

st.header("💡 Prediction Insights")

st.write(
    "The following insights compare the latest readings "
    "with the model's predicted values for the next 5 minutes."
)


def prediction_direction(current, predicted, tolerance):

    difference = predicted - current

    if difference > tolerance:
        return "Increase", difference

    elif difference < -tolerance:
        return "Decrease", difference

    else:
        return "Remain relatively stable", difference


prediction_results = [
    (
        "Water pH",
        latest_ph,
        pred_ph,
        0.02,
        ""
    ),
    (
        "TDS",
        latest_tds,
        pred_tds,
        1.0,
        " ppm"
    ),
    (
        "Water Temperature",
        latest_temp,
        pred_temp,
        0.05,
        " °C"
    )
]

for name, current, predicted, tolerance, unit in prediction_results:

    direction, difference = prediction_direction(
        current,
        predicted,
        tolerance
    )

    st.markdown(f"**{name}**")

    st.write(
        f"Current: {current:.2f}{unit} "
        f"→ Predicted: {predicted:.2f}{unit}"
    )

    if direction == "Increase":

        st.info(
            f"{name} is predicted to increase by "
            f"{abs(difference):.2f}{unit} within 5 minutes."
        )

    elif direction == "Decrease":

        st.info(
            f"{name} is predicted to decrease by "
            f"{abs(difference):.2f}{unit} within 5 minutes."
        )

    else:

        st.success(
            f"{name} is predicted to remain relatively stable "
            "within 5 minutes."
        )


st.caption(
    "Prediction insights are generated from model outputs "
    "and should be interpreted as preliminary estimates."
)


# =====================================
# FORECAST TIME
# =====================================

last_time = df["created_date"].iloc[-1]

future_time = last_time + pd.Timedelta(minutes=5)


# =====================================
# CURRENT VS PREDICTED FORECAST
# =====================================

st.markdown("---")

st.header("📊 Water Quality Forecast")

st.info(
    "Solid lines represent historical readings. "
    "Dashed lines connect the latest reading to the "
    "predicted point 5 minutes ahead."
)


# =====================================
# FUNCTION TO CREATE FORECAST CHART
# =====================================

def create_forecast_chart(
    data,
    column,
    prediction,
    chart_title,
    y_axis_title,
    line_color
):

    fig = go.Figure()

    # Historical readings

    fig.add_trace(
        go.Scatter(
            x=data["created_date"],
            y=data[column],
            mode="lines",
            name="Historical Reading",
            line=dict(
                color=line_color,
                width=2.5,
                dash="solid"
            )
        )
    )

    # Forecast line

    current_value = data[column].iloc[-1]

    fig.add_trace(
        go.Scatter(
            x=[
                last_time,
                future_time
            ],
            y=[
                current_value,
                prediction
            ],
            mode="lines+markers",
            name="Forecast",
            line=dict(
                color="#F97316",
                width=3,
                dash="dash"
            ),
            marker=dict(
                size=9,
                symbol="circle"
            )
        )
    )

    # Predicted point

    fig.add_trace(
        go.Scatter(
            x=[future_time],
            y=[prediction],
            mode="markers+text",
            name="Predicted Point",
            text=[f"{prediction:.2f}"],
            textposition="top center",
            textfont=dict(
                color="#FFFFFF"
            ),
            marker=dict(
                color="#F97316",
                size=12,
                symbol="diamond"
            )
        )
    )

    apply_dark_chart(
        fig,
        chart_title,
        "Time",
        y_axis_title,
        height=400
    )

    return fig


# =====================================
# pH FORECAST
# =====================================

st.subheader("⚗️ Water pH Forecast")

fig_ph_forecast = create_forecast_chart(
    history,
    "water_pH",
    pred_ph,
    "Water pH: Historical vs Forecast",
    "pH Value",
    "#A78BFA"
)

st.plotly_chart(
    fig_ph_forecast,
    use_container_width=True
)


# =====================================
# TDS FORECAST
# =====================================

st.subheader("🧪 TDS Forecast")

fig_tds_forecast = create_forecast_chart(
    history,
    "TDS",
    pred_tds,
    "TDS: Historical vs Forecast",
    "TDS (ppm)",
    "#42D6B2"
)

st.plotly_chart(
    fig_tds_forecast,
    use_container_width=True
)


# =====================================
# TEMPERATURE FORECAST
# =====================================

st.subheader("🌡️ Water Temperature Forecast")

fig_temp_forecast = create_forecast_chart(
    history,
    "water_temp",
    pred_temp,
    "Water Temperature: Historical vs Forecast",
    "Temperature (°C)",
    "#FBBF24"
)

st.plotly_chart(
    fig_temp_forecast,
    use_container_width=True
)


# =====================================
# END OF DASHBOARD
# =====================================

st.markdown("---")

st.caption(
    "HYDRA | Smart Hydroponic Water and Nutrient Monitoring System"
)
