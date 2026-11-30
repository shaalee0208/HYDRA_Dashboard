
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import joblib

from pathlib import Path


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="HYDRA | PhotoCycle Dashboard",
    page_icon="💧",
    layout="wide"
)


# ==========================================
# THEME SELECTION
# ==========================================

if "hydra_theme" not in st.session_state:
    st.session_state.hydra_theme = "Dark"

st.markdown("""
<style>
/* Theme toggle container */
div[data-testid="stSegmentedControl"] {
    max-width: 420px;
}
</style>
""", unsafe_allow_html=True)

st.markdown("### 🎨 PhotoCycle Theme")

theme_choice = st.segmented_control(
    "Choose dashboard appearance",
    options=["Light", "Dark"],
    format_func=lambda x: (
        "☀️ DayMist" if x == "Light"
        else "🌙 ChlorophyllGlow"
    ),
    default=st.session_state.hydra_theme,
    key="theme_selector"
)

if theme_choice is not None:
    st.session_state.hydra_theme = theme_choice

THEME = st.session_state.hydra_theme


# ==========================================
# THEME COLOUR TOKENS
# ==========================================

if THEME == "Light":

    BG = "#F3F7F5"
    CARD = "rgba(255,255,255,0.88)"
    CARD_SOLID = "#FFFFFF"
    PRIMARY = "#059669"
    SECONDARY = "#0891B2"
    TEXT = "#0F2922"
    MUTED = "#64776F"
    BORDER = "#D5E5DF"
    GRID = "#DCE9E3"
    ALERT = "#F59E0B"
    SURFACE = "#E8F2ED"

    GRADIENT = """
        radial-gradient(circle at 10% 10%,
        rgba(167,243,208,0.45), transparent 35%),
        radial-gradient(circle at 90% 85%,
        rgba(186,230,253,0.40), transparent 35%),
        linear-gradient(135deg,#F3F7F5,#E6F4F8)
    """

    PLOT_BG = "#FFFFFF"
    PAPER_BG = "#F3F7F5"

else:

    BG = "#081210"
    CARD = "rgba(15,32,28,0.82)"
    CARD_SOLID = "#0F201C"
    PRIMARY = "#34D399"
    SECONDARY = "#0891B2"
    TEXT = "#ECFDF5"
    MUTED = "#A7BDB5"
    BORDER = "rgba(52,211,153,0.20)"
    GRID = "#29443A"
    ALERT = "#FB923C"
    SURFACE = "#142B24"

    GRADIENT = """
        radial-gradient(circle at 10% 10%,
        rgba(13,43,36,0.80), transparent 38%),
        radial-gradient(circle at 90% 85%,
        rgba(10,31,40,0.80), transparent 40%),
        linear-gradient(135deg,#081210,#0A1F18)
    """

    PLOT_BG = "#0F201C"
    PAPER_BG = "#081210"


# ==========================================
# APPLY GLOBAL CSS
# ==========================================

st.markdown(f"""
<style>

/* GLOBAL BACKGROUND */

.stApp {{
    background: {GRADIENT};
    color: {TEXT};
}}

/* MAIN CONTENT */

.block-container {{
    padding-top: 2rem;
    padding-bottom: 3rem;
}}

/* TEXT */

h1, h2, h3, h4, h5 {{
    color: {TEXT} !important;
}}

p, label, span {{
    color: {TEXT};
}}

/* HEADER */

.hydra-title {{
    color: {PRIMARY};
    font-size: 38px;
    font-weight: 800;
    letter-spacing: 1px;
    margin-bottom: 0;
}}

.hydra-subtitle {{
    color: {MUTED};
    font-size: 16px;
    margin-top: 5px;
    margin-bottom: 25px;
}}

/* SECTION TITLE */

.section-title {{
    color: {PRIMARY};
    font-size: 23px;
    font-weight: 750;
    margin-top: 20px;
    margin-bottom: 15px;
}}

/* METRIC CARDS */

[data-testid="stMetric"] {{
    background: {CARD};
    border: 1px solid {BORDER};
    border-radius: 16px;
    padding: 18px;
    box-shadow: 0 5px 18px rgba(0,0,0,0.08);
}}

[data-testid="stMetricLabel"] {{
    color: {MUTED} !important;
    font-weight: 600;
}}

[data-testid="stMetricValue"] {{
    color: {PRIMARY} !important;
    font-weight: 800;
}}

[data-testid="stMetricDelta"] {{
    color: {MUTED} !important;
}}

/* DATAFRAME */

[data-testid="stDataFrame"] {{
    background: {CARD};
    border: 1px solid {BORDER};
    border-radius: 14px;
    overflow: hidden;
}}

/* TABLE */

[data-testid="stTable"] {{
    background: {CARD};
    border: 1px solid {BORDER};
    border-radius: 14px;
    overflow: hidden;
}}

/* ALERT */

[data-testid="stAlert"] {{
    background: {CARD};
    border: 1px solid {BORDER};
    border-radius: 12px;
}}

/* INPUT */

[data-baseweb="input"] {{
    background-color: {CARD_SOLID};
    border-radius: 10px;
}}

/* DIVIDER */

hr {{
    border-color: {BORDER};
}}

/* CAPTION */

[data-testid="stCaptionContainer"] {{
    color: {MUTED} !important;
}}

/* BUTTON */

.stButton button {{
    background: linear-gradient(
        90deg,
        {PRIMARY},
        {SECONDARY}
    );
    color: white;
    border: none;
    border-radius: 10px;
    font-weight: 600;
}}

.stButton button:hover {{
    filter: brightness(1.08);
    color: white;
}}

/* EXPANDER */

[data-testid="stExpander"] {{
    background: {CARD};
    border: 1px solid {BORDER};
    border-radius: 12px;
}}

/* SELECTED THEME LABEL */

.theme-label {{
    display: inline-block;
    padding: 7px 14px;
    border-radius: 20px;
    background: {CARD};
    border: 1px solid {BORDER};
    color: {PRIMARY};
    font-weight: 700;
    font-size: 13px;
    margin-bottom: 12px;
}}

/* FOOTER */

.footer {{
    text-align: center;
    color: {MUTED};
    font-size: 13px;
    padding-top: 30px;
}}

</style>
""", unsafe_allow_html=True)


# ==========================================
# FILE PATHS
# ==========================================

BASE_DIR = Path(__file__).parent

DATA_PATH = BASE_DIR / "hydra_period71.csv"

MODEL_PATH = BASE_DIR / "hydra_linear_regression.pkl"


# ==========================================
# LOAD DATASET
# ==========================================

@st.cache_data
def load_data():

    data = pd.read_csv(DATA_PATH)

    data["created_date"] = pd.to_datetime(
        data["created_date"],
        errors="coerce"
    )

    data = data.dropna(
        subset=["created_date"]
    )

    data = data.sort_values(
        "created_date"
    ).reset_index(drop=True)

    return data


# ==========================================
# LOAD ML MODEL
# ==========================================

@st.cache_resource
def load_models():

    return joblib.load(MODEL_PATH)


# ==========================================
# CHECK FILES
# ==========================================

if not DATA_PATH.exists():

    st.error("Dataset file hydra_period71.csv not found.")

    st.stop()


if not MODEL_PATH.exists():

    st.error("Model file hydra_linear_regression.pkl not found.")

    st.stop()


try:

    df = load_data()

    models = load_models()

except Exception as error:

    st.error(f"Unable to load project files: {error}")

    st.stop()


# ==========================================
# CHECK REQUIRED COLUMNS
# ==========================================

required_columns = [
    "created_date",
    "water_pH",
    "TDS",
    "water_temp"
]

missing_columns = [
    column
    for column in required_columns
    if column not in df.columns
]

if missing_columns:

    st.error(f"Missing columns: {missing_columns}")

    st.stop()


if len(df) < 6:

    st.error("At least 6 records are required.")

    st.stop()


# ==========================================
# HEADER
# ==========================================

st.markdown(
    '<div class="hydra-title">💧 HYDRA</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="hydra-subtitle">'
    'Smart Hydroponic Water and Nutrient Monitoring System'
    '</div>',
    unsafe_allow_html=True
)

theme_name = (
    "DayMist ☀️"
    if THEME == "Light"
    else "ChlorophyllGlow 🌙"
)

st.markdown(
    f'<div class="theme-label">PhotoCycle | {theme_name}</div>',
    unsafe_allow_html=True
)

st.success("Machine Learning models loaded successfully!")

st.success("Sample dataset loaded successfully!")


# ==========================================
# LATEST READINGS
# ==========================================

latest_data = df.iloc[-1]

latest_time = latest_data["created_date"]

latest_ph = float(latest_data["water_pH"])

latest_tds = float(latest_data["TDS"])

latest_temp = float(latest_data["water_temp"])


# ==========================================
# WATER QUALITY MONITORING
# ==========================================

st.markdown(
    '<div class="section-title">🌱 Water Quality Monitoring</div>',
    unsafe_allow_html=True
)

col1, col2, col3, col4 = st.columns(4)

with col1:

    st.metric(
        "💧 Water Level",
        "-- cm"
    )

with col2:

    st.metric(
        "⚡ TDS",
        f"{latest_tds:.2f} ppm"
    )

with col3:

    st.metric(
        "🧪 pH Level",
        f"{latest_ph:.2f}"
    )

with col4:

    st.metric(
        "🌡️ Water Temperature",
        f"{latest_temp:.2f} °C"
    )

st.caption(
    f"Latest dataset reading: {latest_time}"
)

st.caption(
    "Water level data is currently unavailable in the sample dataset."
)


# ==========================================
# DATASET INFORMATION
# ==========================================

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
    "Dataset parameters: Water pH, TDS and water temperature."
)


# ==========================================
# PLOTLY CHART THEME
# ==========================================

def apply_chart_theme(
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
                color=TEXT,
                size=18
            )
        ),

        paper_bgcolor=PAPER_BG,

        plot_bgcolor=PLOT_BG,

        font=dict(
            color=TEXT,
            family="Arial"
        ),

        xaxis=dict(
            title=x_title,
            color=MUTED,
            gridcolor=GRID,
            linecolor=BORDER,
            zerolinecolor=BORDER
        ),

        yaxis=dict(
            title=y_title,
            color=MUTED,
            gridcolor=GRID,
            linecolor=BORDER,
            zerolinecolor=BORDER
        ),

        legend=dict(
            font=dict(color=TEXT),
            bgcolor="rgba(0,0,0,0)"
        ),

        height=height,

        hovermode="x unified",

        hoverlabel=dict(
            bgcolor=CARD_SOLID,
            font_color=TEXT,
            bordercolor=PRIMARY
        ),

        margin=dict(
            l=30,
            r=30,
            t=65,
            b=40
        )

    )

    return fig


# ==========================================
# HISTORICAL TREND ANALYSIS
# ==========================================

st.markdown("---")

st.markdown(
    '<div class="section-title">'
    '📈 Historical Water Quality Trend Analysis'
    '</div>',
    unsafe_allow_html=True
)

history = df.tail(60).copy()


# ==========================================
# TREND ANALYSIS FUNCTION
# ==========================================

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
        "All three parameters show relatively stable trends "
        "within the selected observation period."
    )

else:

    st.info(
        f"{stable_count} out of 3 parameters show relatively "
        "stable trends within the selected observation period."
    )


# ==========================================
# HISTORICAL CHART FUNCTION
# ==========================================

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

    return apply_chart_theme(
        fig,
        title,
        "Time",
        unit
    )


# ==========================================
# TDS HISTORICAL CHART
# ==========================================

st.markdown("#### ⚡ TDS Trend")

fig_tds = create_history_chart(
    history,
    "TDS",
    "Historical TDS Trend",
    PRIMARY,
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


# ==========================================
# pH HISTORICAL CHART
# ==========================================

st.markdown("#### 🧪 pH Trend")

fig_ph = create_history_chart(
    history,
    "water_pH",
    "Historical pH Trend",
    "#8B5CF6" if THEME == "Light" else "#A78BFA",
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


# ==========================================
# TEMPERATURE HISTORICAL CHART
# ==========================================

st.markdown("#### 🌡️ Water Temperature Trend")

fig_temp = create_history_chart(
    history,
    "water_temp",
    "Historical Water Temperature Trend",
    "#D97706" if THEME == "Light" else "#FBBF24",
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


# ==========================================
# WATER QUALITY PREDICTION
# ==========================================

st.markdown("---")

st.markdown(
    '<div class="section-title">🔮 Water Quality Prediction</div>',
    unsafe_allow_html=True
)

st.write(
    "Linear Regression models estimate future water quality "
    "values based on the latest readings and previous five records."
)


# ==========================================
# MODEL FEATURES
# ==========================================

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


# ==========================================
# PREPARE INPUT DATA
# ==========================================

feature_values = [

    latest_ph,
    latest_tds,
    latest_temp

]


for lag in range(1, 6):

    feature_values.append(
        float(df.iloc[-(lag + 1)]["water_pH"])
    )


for lag in range(1, 6):

    feature_values.append(
        float(df.iloc[-(lag + 1)]["TDS"])
    )


for lag in range(1, 6):

    feature_values.append(
        float(df.iloc[-(lag + 1)]["water_temp"])
    )


X_latest = pd.DataFrame(
    [feature_values],
    columns=feature_names
)


# ==========================================
# MAKE PREDICTIONS
# ==========================================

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

except Exception as error:

    st.error(f"Prediction error: {error}")

    st.stop()


# ==========================================
# PREDICTION CARDS
# ==========================================

st.markdown("#### Predicted Values (5 Minutes Ahead)")

pred_col1, pred_col2, pred_col3 = st.columns(3)

with pred_col1:

    st.metric(
        "🧪 Predicted pH",
        f"{predicted_ph:.2f}",
        delta=f"{predicted_ph - latest_ph:+.2f}"
    )

with pred_col2:

    st.metric(
        "⚡ Predicted TDS",
        f"{predicted_tds:.2f} ppm",
        delta=f"{predicted_tds - latest_tds:+.2f} ppm"
    )

with pred_col3:

    st.metric(
        "🌡️ Predicted Temperature",
        f"{predicted_temp:.2f} °C",
        delta=f"{predicted_temp - latest_temp:+.2f} °C"
    )


# ==========================================
# PREDICTION INSIGHTS
# ==========================================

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

        message = f"{name} is predicted to remain relatively stable."

    elif difference > 0:

        message = f"{name} is predicted to increase."

    else:

        message = f"{name} is predicted to decrease."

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


# ==========================================
# FORECAST CHART FUNCTION
# ==========================================

def create_forecast_chart(
    data,
    column,
    title,
    color,
    predicted_value,
    unit
):

    fig = go.Figure()

    # Historical line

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
                color=ALERT,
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
                color=ALERT,
                size=12,
                symbol="diamond"
            ),

            text=[
                f"{predicted_value:.2f}{unit}"
            ],

            textposition="top center",

            textfont=dict(
                color=ALERT
            )

        )

    )

    return apply_chart_theme(
        fig,
        title,
        "Time",
        unit
    )


# ==========================================
# FORECAST VISUALIZATION
# ==========================================

st.markdown("---")

st.markdown("#### 📉 Forecast Visualization")


forecast_ph = create_forecast_chart(
    history,
    "water_pH",
    "pH Prediction Forecast",
    "#8B5CF6" if THEME == "Light" else "#A78BFA",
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
    PRIMARY,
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
    "#D97706" if THEME == "Light" else "#FBBF24",
    predicted_temp,
    " °C"
)

st.plotly_chart(
    forecast_temp,
    use_container_width=True
)


# ==========================================
# MACHINE LEARNING INFORMATION
# ==========================================

st.markdown("---")

st.markdown(
    '<div class="section-title">'
    '🤖 Machine Learning Information'
    '</div>',
    unsafe_allow_html=True
)

st.markdown("""
- **Algorithm:** Linear Regression
- **Prediction Parameters:** Water pH, TDS and water temperature
- **Prediction Horizon:** 5 minutes ahead
- **Input Features:** Current readings and previous five readings
- **Dataset:** Aquaponic water quality sample dataset
""")

st.warning(
    "These predictions are preliminary experimental estimates "
    "based on the sample dataset. The model does not automatically "
    "retrain when new sensor readings arrive. Prediction accuracy "
    "should be validated using actual hydroponic system data."
)


# ==========================================
# FOOTER
# ==========================================

st.markdown(
    f"""
    <div class="footer">
        <b>HYDRA | PhotoCycle Dashboard</b><br>
        Smart Hydroponic Water and Nutrient Monitoring System<br>
        Current Theme: {theme_name}
    </div>
    """,
    unsafe_allow_html=True
)
