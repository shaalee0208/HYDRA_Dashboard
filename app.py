
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import joblib

from pathlib import Path


# =====================================
# PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="HYDRA Dashboard",
    page_icon="💧",
    layout="wide"
)


# =====================================
# HYDRA DARK AQUA-GREEN THEME
# =====================================

st.markdown("""
<style>

/* MAIN BACKGROUND */

.stApp {
    background:
        radial-gradient(circle at 10% 10%,
        rgba(20, 83, 70, 0.30), transparent 35%),
        radial-gradient(circle at 90% 85%,
        rgba(14, 116, 144, 0.20), transparent 35%),
        linear-gradient(135deg, #101D1B, #142B29 55%, #132B38);

    color: #E2F5EF;
}

/* MAIN CONTENT */

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
}

/* HEADINGS */

h1, h2, h3, h4 {
    color: #F1F8F5 !important;
}

p, label, span {
    color: #D6E4DE;
}

/* HEADER */

.hydra-title {
    color: #65E6C1;
    font-size: 38px;
    font-weight: 800;
    letter-spacing: 1px;
    margin-bottom: 0;
}

.hydra-subtitle {
    color: #A7C9BD;
    font-size: 16px;
    margin-top: 5px;
    margin-bottom: 25px;
}

/* SECTION HEADINGS */

.section-title {
    color: #65E6C1;
    font-size: 23px;
    font-weight: 700;
    margin-top: 25px;
    margin-bottom: 15px;
}

/* METRIC CARDS */

[data-testid="stMetric"] {
    background: rgba(28, 48, 44, 0.92);
    border: 1px solid rgba(101, 230, 193, 0.25);
    border-radius: 16px;
    padding: 18px;
    box-shadow: 0 4px 15px rgba(0,0,0,0.15);
}

[data-testid="stMetricLabel"] {
    color: #A7C9BD !important;
    font-weight: 600;
}

[data-testid="stMetricValue"] {
    color: #65E6C1 !important;
    font-weight: 800;
}

[data-testid="stMetricDelta"] {
    color: #A7C9BD !important;
}

/* DATASET TABLE */

[data-testid="stDataFrame"] {
    background: #1C302C !important;
    border: 1px solid rgba(101, 230, 193, 0.25);
    border-radius: 14px;
    padding: 8px;
    overflow: hidden;
}

/* TABLE CONTAINER */

[data-testid="stTable"] {
    background: #1C302C !important;
    border: 1px solid rgba(101, 230, 193, 0.25);
    border-radius: 14px;
    overflow: hidden;
}

/* ALERTS */

[data-testid="stAlert"] {
    background: rgba(28, 48, 44, 0.90);
    border: 1px solid rgba(101, 230, 193, 0.25);
    border-radius: 12px;
    color: #E2F5EF;
}

/* INPUTS */

[data-baseweb="input"] {
    background-color: #1C302C;
    border-radius: 10px;
}

/* DIVIDER */

hr {
    border-color: rgba(101, 230, 193, 0.20);
}

/* CAPTION */

.stCaption {
    color: #9DBBB0 !important;
}

/* BUTTON */

.stButton button {
    background: linear-gradient(90deg, #168F78, #35C6A1);
    color: white;
    border: none;
    border-radius: 10px;
    font-weight: 600;
}

.stButton button:hover {
    background: linear-gradient(90deg, #117A68, #28A987);
    color: white;
}

/* EXPANDER */

[data-testid="stExpander"] {
    background: rgba(28, 48, 44, 0.85);
    border: 1px solid rgba(101, 230, 193, 0.20);
    border-radius: 12px;
}

/* FOOTER */

.footer {
    text-align: center;
    color: #86A99C;
    font-size: 13px;
    padding-top: 30px;
}

</style>
""", unsafe_allow_html=True)


# =====================================
# FILE PATHS
# =====================================

BASE_DIR = Path(__file__).parent

DATA_PATH = BASE_DIR / "hydra_period71.csv"
MODEL_PATH = BASE_DIR / "hydra_linear_regression.pkl"


# =====================================
# LOAD DATASET
# =====================================

@st.cache_data
def load_data():

    df = pd.read_csv(DATA_PATH)

    df["created_date"] = pd.to_datetime(
        df["created_date"],
        errors="coerce"
    )

    df = df.dropna(
        subset=["created_date"]
    )

    df = df.sort_values(
        "created_date"
    ).reset_index(drop=True)

    return df


# =====================================
# LOAD MACHINE LEARNING MODEL
# =====================================

@st.cache_resource
def load_models():

    models = joblib.load(MODEL_PATH)

    return models


# =====================================
# CHECK FILES
# =====================================

if not DATA_PATH.exists():

    st.error("Dataset file hydra_period71.csv not found.")

    st.stop()


if not MODEL_PATH.exists():

    st.error("Machine Learning model file not found.")

    st.stop()


try:

    df = load_data()

    models = load_models()

except Exception as e:

    st.error(f"Error loading project files: {e}")

    st.stop()


if len(df) < 6:

    st.error("At least 6 records are required for prediction.")

    st.stop()


required_columns = [
    "water_pH",
    "TDS",
    "water_temp",
    "created_date"
]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:

    st.error(
        f"Missing dataset columns: {missing_columns}"
    )

    st.stop()


# =====================================
# HEADER
# =====================================

st.markdown(
    '<div class="hydra-title">💧 Smart Hydroponic Monitoring Dashboard</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="hydra-subtitle">'
    'HYDRA | Smart Hydroponic Water and Nutrient Monitoring System'
    '</div>',
    unsafe_allow_html=True
)

st.success("Machine Learning models loaded successfully!")

st.success("Sample dataset loaded successfully!")


# =====================================
# LATEST DATA
# =====================================

latest_data = df.iloc[-1]

latest_time = latest_data["created_date"]

latest_ph = float(latest_data["water_pH"])

latest_tds = float(latest_data["TDS"])

latest_temp = float(latest_data["water_temp"])


# =====================================
# WATER QUALITY MONITORING
# =====================================

st.markdown(
    '<div class="section-title">🌱 Water Quality Monitoring</div>',
    unsafe_allow_html=True
)

col1, col2, col3, col4 = st.columns(4)

with col1:

    st.metric(
        label="💧 Water Level",
        value="-- cm"
    )

with col2:

    st.metric(
        label="⚡ TDS",
        value=f"{latest_tds:.2f} ppm"
    )

with col3:

    st.metric(
        label="🧪 pH Level",
        value=f"{latest_ph:.2f}"
    )

with col4:

    st.metric(
        label="🌡️ Water Temperature",
        value=f"{latest_temp:.2f} °C"
    )

st.caption(
    f"Latest dataset reading: {latest_time}"
)

st.caption(
    "Note: Water level data is currently unavailable in the sample dataset."
)


# =====================================
# DATASET INFORMATION
# =====================================

st.markdown("---")

st.markdown(
    '<div class="section-title">📊 Dataset Information</div>',
    unsafe_allow_html=True
)

data_col1, data_col2, data_col3 = st.columns(3)

with data_col1:

    st.metric(
        "Total Records",
        f"{len(df):,}"
    )

with data_col2:

    st.metric(
        "Parameters",
        "3"
    )

with data_col3:

    st.metric(
        "Latest Reading",
        latest_time.strftime("%d %b %Y, %H:%M")
    )


st.markdown("#### Dataset Preview")

st.dataframe(
    df.tail(5).reset_index(drop=True),
    use_container_width=True,
    hide_index=True
)

st.caption(
    "The dataset contains water pH, Total Dissolved Solids (TDS), "
    "and water temperature measurements."
)


# =====================================
# DARK PLOTLY THEME
# =====================================

def apply_dark_chart(
    fig,
    title,
    x_title,
    y_title,
    height=350
):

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
# HISTORICAL TREND ANALYSIS
# =====================================

st.markdown("---")

st.markdown(
    '<div class="section-title">📈 Historical Water Quality Trend Analysis</div>',
    unsafe_allow_html=True
)

history = df.tail(60).copy()


# =====================================
# TREND ANALYSIS FUNCTION
# =====================================

def analyse_trend(data, column, tolerance):

    values = data[column].dropna()

    if len(values) < 2:

        return None

    starting = float(values.iloc[0])

    latest = float(values.iloc[-1])

    minimum = float(values.min())

    maximum = float(values.max())

    difference = latest - starting

    if abs(difference) <= tolerance:

        direction = "Relatively Stable"

    elif difference > 0:

        direction = "Increasing"

    else:

        direction = "Decreasing"

    return {
        "starting": starting,
        "latest": latest,
        "minimum": minimum,
        "maximum": maximum,
        "difference": difference,
        "direction": direction
    }


trend_settings = {

    "water_pH": {
        "name": "pH",
        "tolerance": 0.02,
        "unit": ""
    },

    "TDS": {
        "name": "TDS",
        "tolerance": 1.0,
        "unit": " ppm"
    },

    "water_temp": {
        "name": "Water Temperature",
        "tolerance": 0.05,
        "unit": " °C"
    }

}


trend_results = {}

for column, settings in trend_settings.items():

    trend_results[column] = analyse_trend(
        history,
        column,
        settings["tolerance"]
    )


stable_count = sum(

    1 for result in trend_results.values()

    if result is not None
    and result["direction"] == "Relatively Stable"

)


if stable_count == 3:

    st.info(
        "All three monitored parameters show relatively stable "
        "trends within the selected observation period."
    )

else:

    st.info(
        f"{stable_count} out of 3 monitored parameters show "
        "relatively stable trends within the selected observation period."
    )


# =====================================
# HISTORICAL CHART FUNCTION
# =====================================

def create_history_chart(
    data,
    column,
    title,
    color,
    unit
):

    fig = go.Figure()

    fig.add_trace(

        go.Scatter(

            x=data["created_date"],

            y=data[column],

            mode="lines",

            name=title,

            line=dict(
                color=color,
                width=2.5
            )

        )

    )

    fig.update_layout(

        xaxis_title="Time",

        yaxis_title=unit

    )

    fig = apply_dark_chart(

        fig,

        title,

        "Time",

        unit

    )

    return fig


# =====================================
# HISTORICAL TDS
# =====================================

st.markdown("#### ⚡ TDS Trend")

fig_tds = create_history_chart(

    history,
    "TDS",
    "Historical TDS Trend",
    "#42D6B2",
    "TDS (ppm)"

)

st.plotly_chart(
    fig_tds,
    use_container_width=True
)


tds_trend = trend_results["TDS"]

if tds_trend:

    st.write(
        f"**Trend:** {tds_trend['direction']}"
    )

    st.caption(

        f"Starting: {tds_trend['starting']:.2f} ppm | "
        f"Latest: {tds_trend['latest']:.2f} ppm | "
        f"Minimum: {tds_trend['minimum']:.2f} ppm | "
        f"Maximum: {tds_trend['maximum']:.2f} ppm"

    )


# =====================================
# HISTORICAL pH
# =====================================

st.markdown("#### 🧪 pH Trend")

fig_ph = create_history_chart(

    history,
    "water_pH",
    "Historical pH Trend",
    "#A78BFA",
    "pH Level"

)

st.plotly_chart(
    fig_ph,
    use_container_width=True
)


ph_trend = trend_results["water_pH"]

if ph_trend:

    st.write(
        f"**Trend:** {ph_trend['direction']}"
    )

    st.caption(

        f"Starting: {ph_trend['starting']:.2f} | "
        f"Latest: {ph_trend['latest']:.2f} | "
        f"Minimum: {ph_trend['minimum']:.2f} | "
        f"Maximum: {ph_trend['maximum']:.2f}"

    )


# =====================================
# HISTORICAL WATER TEMPERATURE
# =====================================

st.markdown("#### 🌡️ Water Temperature Trend")

fig_temp = create_history_chart(

    history,
    "water_temp",
    "Historical Water Temperature Trend",
    "#FBBF24",
    "Temperature (°C)"

)

st.plotly_chart(
    fig_temp,
    use_container_width=True
)


temp_trend = trend_results["water_temp"]

if temp_trend:

    st.write(
        f"**Trend:** {temp_trend['direction']}"
    )

    st.caption(

        f"Starting: {temp_trend['starting']:.2f} °C | "
        f"Latest: {temp_trend['latest']:.2f} °C | "
        f"Minimum: {temp_trend['minimum']:.2f} °C | "
        f"Maximum: {temp_trend['maximum']:.2f} °C"

    )


st.caption(
    "Trend descriptions are based on the latest 60 records. "
    "They describe changes over time and do not determine water safety."
)


# =====================================
# WATER QUALITY PREDICTION
# =====================================

st.markdown("---")

st.markdown(
    '<div class="section-title">🔮 Water Quality Prediction</div>',
    unsafe_allow_html=True
)

st.write(
    "The Linear Regression models estimate future water quality "
    "values based on the latest readings and previous five records."
)


# =====================================
# PREPARE MODEL FEATURES
# =====================================

feature_names = [

    "water_pH",
    "TDS",
    "water_temp",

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


# Latest reading

latest_ph = float(df.iloc[-1]["water_pH"])

latest_tds = float(df.iloc[-1]["TDS"])

latest_temp = float(df.iloc[-1]["water_temp"])


# Previous five readings

feature_values = [

    latest_ph,
    latest_tds,
    latest_temp

]


# pH lags

for lag in range(1, 6):

    feature_values.append(
        float(df.iloc[-(lag + 1)]["water_pH"])
    )


# TDS lags

for lag in range(1, 6):

    feature_values.append(
        float(df.iloc[-(lag + 1)]["TDS"])
    )


# Temperature lags

for lag in range(1, 6):

    feature_values.append(
        float(df.iloc[-(lag + 1)]["water_temp"])
    )


X_latest = pd.DataFrame(

    [feature_values],

    columns=feature_names

)


# =====================================
# MAKE PREDICTIONS
# =====================================

try:

    predicted_ph = float(

        models["water_pH_future"].predict(X_latest)[0]

    )

    predicted_tds = float(

        models["TDS_future"].predict(X_latest)[0]

    )

    predicted_temp = float(

        models["water_temp_future"].predict(X_latest)[0]

    )

except Exception as e:

    st.error(
        f"Prediction error: {e}"
    )

    st.stop()


# =====================================
# PREDICTION CARDS
# =====================================

st.markdown("#### Predicted Values (5 Minutes Ahead)")

pred_col1, pred_col2, pred_col3 = st.columns(3)


with pred_col1:

    st.metric(

        label="🧪 Predicted pH",

        value=f"{predicted_ph:.2f}",

        delta=f"{predicted_ph - latest_ph:+.2f}"

    )


with pred_col2:

    st.metric(

        label="⚡ Predicted TDS",

        value=f"{predicted_tds:.2f} ppm",

        delta=f"{predicted_tds - latest_tds:+.2f} ppm"

    )


with pred_col3:

    st.metric(

        label="🌡️ Predicted Temperature",

        value=f"{predicted_temp:.2f} °C",

        delta=f"{predicted_temp - latest_temp:+.2f} °C"

    )


# =====================================
# PREDICTION INSIGHTS
# =====================================

st.markdown("#### 💡 Prediction Insights")


def prediction_insight(
    name,
    current,
    predicted,
    tolerance,
    unit
):

    difference = predicted - current

    if abs(difference) <= tolerance:

        message = (
            f"{name} is predicted to remain relatively stable."
        )

    elif difference > 0:

        message = (
            f"{name} is predicted to increase."
        )

    else:

        message = (
            f"{name} is predicted to decrease."
        )

    return (

        f"**{name}:** {message} "
        f"Current value: {current:.2f}{unit}; "
        f"predicted value: {predicted:.2f}{unit}."

    )


st.info(

    prediction_insight(
        "pH",
        latest_ph,
        predicted_ph,
        0.02,
        ""
    )

)


st.info(

    prediction_insight(
        "TDS",
        latest_tds,
        predicted_tds,
        1.0,
        " ppm"
    )

)


st.info(

    prediction_insight(
        "Water Temperature",
        latest_temp,
        predicted_temp,
        0.05,
        " °C"
    )

)


# =====================================
# FORECAST CHART FUNCTION
# =====================================

def create_forecast_chart(

    data,
    column,
    title,
    color,
    predicted_value,
    unit

):

    fig = go.Figure()

    # Historical data

    fig.add_trace(

        go.Scatter(

            x=data["created_date"],

            y=data[column],

            mode="lines",

            name="Historical Data",

            line=dict(
                color=color,
                width=2.5
            )

        )

    )


    # Prediction timestamp

    prediction_time = (

        data["created_date"].iloc[-1]
        + pd.Timedelta(minutes=5)

    )


    # Forecast connection

    fig.add_trace(

        go.Scatter(

            x=[
                data["created_date"].iloc[-1],
                prediction_time
            ],

            y=[
                data[column].iloc[-1],
                predicted_value
            ],

            mode="lines",

            name="Prediction",

            line=dict(
                color="#FBBF24",
                width=2.5,
                dash="dash"
            )

        )

    )


    # Prediction point

    fig.add_trace(

        go.Scatter(

            x=[prediction_time],

            y=[predicted_value],

            mode="markers+text",

            name="Predicted Value",

            marker=dict(

                color="#FBBF24",

                size=12,

                symbol="diamond"

            ),

            text=[
                f"{predicted_value:.2f}{unit}"
            ],

            textposition="top center",

            textfont=dict(
                color="#FBBF24"
            )

        )

    )


    fig = apply_dark_chart(

        fig,

        title,

        "Time",

        unit

    )


    return fig


# =====================================
# PREDICTION FORECAST CHARTS
# =====================================

st.markdown("---")

st.markdown(
    "#### 📉 Forecast Visualization"
)


forecast_ph = create_forecast_chart(

    history,
    "water_pH",
    "pH Prediction Forecast",
    "#A78BFA",
    predicted_ph,
    ""

)

st.plotly_chart(

    forecast_ph,

    use_container_width=True

)


forecast_tds = create_forecast_chart(

    history,
    "TDS",
    "TDS Prediction Forecast",
    "#42D6B2",
    predicted_tds,
    " ppm"

)

st.plotly_chart(

    forecast_tds,

    use_container_width=True

)


forecast_temp = create_forecast_chart(

    history,
    "water_temp",
    "Water Temperature Prediction Forecast",
    "#FBBF24",
    predicted_temp,
    " °C"

)

st.plotly_chart(

    forecast_temp,

    use_container_width=True

)


# =====================================
# MODEL INFORMATION
# =====================================

st.markdown("---")

st.markdown(
    '<div class="section-title">🤖 Machine Learning Information</div>',
    unsafe_allow_html=True
)


st.write(
    """
    - **Algorithm:** Linear Regression
    - **Prediction Parameters:** Water pH, TDS and water temperature
    - **Prediction Horizon:** 5 minutes ahead
    - **Input Features:** Current readings and previous five readings
    - **Dataset:** Aquaponic water quality sample dataset
    """
)


st.warning(

    "The predictions are preliminary experimental estimates based on "
    "the sample dataset. The model does not automatically retrain "
    "when new sensor readings arrive. Prediction accuracy should be "
    "validated using actual hydroponic system data."

)


# =====================================
# FOOTER
# =====================================

st.markdown(

    """
    <div class="footer">
        HYDRA | Smart Hydroponic Monitoring Dashboard<br>
        IoT-Based Water Quality Monitoring and Predictive Analytics
    </div>
    """,

    unsafe_allow_html=True

)
