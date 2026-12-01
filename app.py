
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import joblib
import base64

from pathlib import Path


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="HYDRA | Smart Hydroponic Dashboard",
    page_icon="💧",
    layout="wide"
)


# ==========================================
# FILE PATHS
# ==========================================

BASE_DIR = Path(__file__).parent

DATA_PATH = BASE_DIR / "hydra_period71.csv"
MODEL_PATH = BASE_DIR / "hydra_linear_regression.pkl"
LOGO_PATH = BASE_DIR / "Gemini_Generated_Image_xk1t2zxk1t2zxk1.jpg"


# ==========================================
# THEME COLORS
# ==========================================

THEME_BASE = st.get_option("theme.base") or "light"

if THEME_BASE == "dark":
    PLOT_TEXT = "#ECFDF5"
    PLOT_MUTED = "#A7BDB5"
    PLOT_BG = "rgba(0,0,0,0)"
    PLOT_GRID = "rgba(167,189,181,0.18)"
    PLOT_CARD = "#0F201C"
else:
    PLOT_TEXT = "#0F2922"
    PLOT_MUTED = "#64776F"
    PLOT_BG = "rgba(0,0,0,0)"
    PLOT_GRID = "rgba(100,119,111,0.18)"
    PLOT_CARD = "#FFFFFF"

PRIMARY = st.get_option("theme.primaryColor") or "#059669"
ALERT = "#F59E0B"


# ==========================================
# LOAD LOGO
# ==========================================

def get_logo_base64():

    if not LOGO_PATH.exists():
        return None

    with open(LOGO_PATH, "rb") as image_file:
        return base64.b64encode(
            image_file.read()
        ).decode()


logo_base64 = get_logo_base64()


# ==========================================
# CUSTOM CSS
# ==========================================

st.markdown("""
<style>

/* =====================================
   HYDRODRIFT BACKGROUND
===================================== */

.stApp {
    background-color: var(--background-color);

    background-image:
        radial-gradient(
            circle at 15% 20%,
            rgba(52,211,153,0.13),
            transparent 35%
        ),
        radial-gradient(
            circle at 85% 75%,
            rgba(8,145,178,0.12),
            transparent 38%
        ),
        linear-gradient(
            135deg,
            var(--background-color),
            var(--secondary-background-color),
            var(--background-color)
        );

    background-size: 200% 200%;
    animation: hydroDrift 22s ease-in-out infinite;

    color: var(--text-color);
}

.stApp::before {
    content: "";
    position: fixed;
    inset: 0;
    pointer-events: none;
    z-index: 0;

    background:
        radial-gradient(
            circle at 20% 80%,
            rgba(52,211,153,0.13),
            transparent 25%
        ),
        radial-gradient(
            circle at 80% 20%,
            rgba(8,145,178,0.12),
            transparent 28%
        );

    filter: blur(35px);
    animation: liquidFloat 25s ease-in-out infinite alternate;
}

.stApp::after {
    content: "";
    position: fixed;
    inset: 0;
    pointer-events: none;
    z-index: 0;

    background-image:
        radial-gradient(circle, rgba(52,211,153,0.25) 2px, transparent 3px),
        radial-gradient(circle, rgba(8,145,178,0.20) 2px, transparent 3px),
        radial-gradient(circle, rgba(52,211,153,0.18) 3px, transparent 4px);

    background-size:
        120px 180px,
        190px 240px,
        250px 300px;

    background-position:
        20px 100%,
        80px 150%,
        130px 120%;

    animation: bubbleRise 18s linear infinite;
    opacity: 0.55;
}

@keyframes hydroDrift {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}

@keyframes liquidFloat {
    0% { transform: translate(-2%, 2%) scale(1); }
    50% { transform: translate(3%, -3%) scale(1.08); }
    100% { transform: translate(-3%, 1%) scale(1.03); }
}

@keyframes bubbleRise {
    from {
        background-position:
            20px 100%,
            80px 150%,
            130px 120%;
    }

    to {
        background-position:
            20px -200%,
            80px -150%,
            130px -180%;
    }
}


/* =====================================
   MAIN CONTENT
===================================== */

.main .block-container {
    position: relative;
    z-index: 1;

    padding-top: 1rem;
    padding-bottom: 3rem;
    max-width: 1500px;
}

h1, h2, h3, h4, h5 {
    color: var(--text-color) !important;
}

p, label {
    color: var(--text-color);
}


/* =====================================
   STICKY HEADER
===================================== */

.hydra-header {
    position: sticky;
    top: 0;
    z-index: 9999;

    display: flex;
    align-items: center;
    gap: 18px;

    padding: 12px 22px;
    margin-bottom: 22px;

    background: var(--secondary-background-color);

    background: color-mix(
        in srgb,
        var(--secondary-background-color) 88%,
        transparent
    );

    backdrop-filter: blur(18px);
    -webkit-backdrop-filter: blur(18px);

    border: 1px solid
        color-mix(
            in srgb,
            var(--primary-color) 25%,
            transparent
        );

    border-radius: 16px;

    box-shadow: 0 5px 20px rgba(0,0,0,0.10);
}

.hydra-logo {
    width: 76px;
    height: 76px;

    object-fit: contain;
    border-radius: 50%;

    flex-shrink: 0;
}

.hydra-header-title {
    color: var(--primary-color);

    font-size: 32px;
    font-weight: 850;
    letter-spacing: 1.5px;

    line-height: 1.1;
}

.hydra-header-subtitle {
    color: var(--text-color);
    opacity: 0.75;

    font-size: 13px;
    margin-top: 5px;
}

.hydra-header-fallback {
    width: 76px;
    height: 76px;

    border-radius: 50%;

    display: flex;
    align-items: center;
    justify-content: center;

    background: rgba(52,211,153,0.15);

    font-size: 35px;
    flex-shrink: 0;
}


/* =====================================
   SECTION TITLES
===================================== */

.section-title {
    color: var(--primary-color);

    font-size: 23px;
    font-weight: 750;

    margin-top: 20px;
    margin-bottom: 15px;
}


/* =====================================
   METRIC CARDS
===================================== */

[data-testid="stMetric"] {
    background: var(--secondary-background-color);

    border: 1px solid
        color-mix(
            in srgb,
            var(--primary-color) 25%,
            transparent
        );

    border-radius: 16px;
    padding: 18px;

    box-shadow: 0 5px 18px rgba(0,0,0,0.08);

    backdrop-filter: blur(12px);
    transition: transform 0.3s ease;
}

[data-testid="stMetric"]:hover {
    transform: translateY(-3px);
}

[data-testid="stMetricLabel"] {
    color: var(--text-color) !important;
    opacity: 0.75;
    font-weight: 600;
}

[data-testid="stMetricValue"] {
    color: var(--primary-color) !important;
    font-weight: 800;
}


/* =====================================
   STATUS CARDS
===================================== */

.status-card {
    background: var(--secondary-background-color);

    border: 1px solid
        color-mix(
            in srgb,
            var(--primary-color) 25%,
            transparent
        );

    border-radius: 14px;
    padding: 17px;
    min-height: 105px;
}

.status-label {
    font-size: 13px;
    opacity: 0.70;
    margin-bottom: 8px;
}

.status-value {
    font-size: 19px;
    font-weight: 750;
    color: var(--primary-color);
}


/* =====================================
   ALERT CARDS
===================================== */

.alert-card {
    background: var(--secondary-background-color);

    border: 1px solid
        color-mix(
            in srgb,
            var(--primary-color) 25%,
            transparent
        );

    border-radius: 12px;

    padding: 14px 16px;
    margin-bottom: 10px;
}

.alert-title {
    font-weight: 700;
    font-size: 15px;
}

.alert-description {
    font-size: 13px;
    opacity: 0.72;
    margin-top: 5px;
}


/* =====================================
   DATAFRAME AND EXPANDER
===================================== */

[data-testid="stDataFrame"],
[data-testid="stTable"] {
    background: var(--secondary-background-color);
    border-radius: 14px;
    overflow: hidden;
}

[data-testid="stExpander"] {
    background: var(--secondary-background-color);

    border: 1px solid
        color-mix(
            in srgb,
            var(--primary-color) 25%,
            transparent
        );

    border-radius: 12px;
}


/* =====================================
   OTHER ELEMENTS
===================================== */

hr {
    border-color:
        color-mix(
            in srgb,
            var(--primary-color) 25%,
            transparent
        );
}

[data-testid="stCaptionContainer"] {
    color: var(--text-color) !important;
    opacity: 0.70;
}

.footer {
    text-align: center;

    color: var(--text-color);
    opacity: 0.70;

    font-size: 13px;
    padding-top: 30px;
}


/* =====================================
   RESPONSIVE HEADER
===================================== */

@media (max-width: 600px) {

    .hydra-header {
        gap: 12px;
        padding: 10px 12px;
    }

    .hydra-logo,
    .hydra-header-fallback {
        width: 58px;
        height: 58px;
    }

    .hydra-header-title {
        font-size: 25px;
    }

    .hydra-header-subtitle {
        font-size: 11px;
    }
}


/* =====================================
   REDUCED MOTION
===================================== */

@media (prefers-reduced-motion: reduce) {
    .stApp,
    .stApp::before,
    .stApp::after {
        animation: none !important;
    }
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# STICKY HEADER DISPLAY
# ==========================================

if logo_base64:

    header_logo = f"""
        <img
            class="hydra-logo"
            src="data:image/jpeg;base64,{logo_base64}"
        >
    """

else:

    header_logo = """
        <div class="hydra-header-fallback">💧</div>
    """

    st.warning(
        "HYDRA logo file not found. "
        "Please upload the logo into the repository."
    )


st.markdown(
    f"""
    <div class="hydra-header">

        {header_logo}

        <div>
            <div class="hydra-header-title">
                HYDRA
            </div>

            <div class="hydra-header-subtitle">
                Smart Hydroponic Water and Nutrient Monitoring System
            </div>
        </div>

    </div>
    """,
    unsafe_allow_html=True
)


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
    column for column in required_columns
    if column not in df.columns
]

if missing_columns:
    st.error(f"Missing columns: {missing_columns}")
    st.stop()

if len(df) < 6:
    st.error("At least 6 records are required.")
    st.stop()


# ==========================================
# DATA SOURCE NOTICE
# ==========================================

st.info(
    "DEVELOPMENT MODE | Dashboard currently uses sample dataset. "
    "Live sensor and cloud integration are not connected yet."
)


# ==========================================
# SYSTEM OVERVIEW
# ==========================================

st.markdown(
    '<div class="section-title">⚙️ System Overview</div>',
    unsafe_allow_html=True
)

system_status = [
    ("☁️ Cloud Connection", "Not Connected"),
    ("📡 Sensor Connection", "Awaiting Data"),
    ("🚰 Pump Status", "Awaiting Data"),
    ("📊 Data Source", "Sample Dataset")
]

system_columns = st.columns(4)

for column, (label, value) in zip(
    system_columns,
    system_status
):

    with column:

        st.markdown(
            f"""
            <div class="status-card">
                <div class="status-label">{label}</div>
                <div class="status-value">{value}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

st.caption(
    "System connection statuses will be updated after IoT "
    "and cloud integration."
)


# ==========================================
# ALERT CENTRE
# ==========================================

st.markdown("---")

st.markdown(
    '<div class="section-title">'
    '🔔 Alert & Notification Centre'
    '</div>',
    unsafe_allow_html=True
)

st.write(
    "Monitor important water quality conditions and system alerts."
)


alert_parameters = [

    {
        "name": "pH Level",
        "description": "Operating thresholds have not been confirmed.",
        "status": "Awaiting Configuration",
        "icon": "🧪"
    },

    {
        "name": "TDS Level",
        "description": "Nutrient concentration thresholds have not been confirmed.",
        "status": "Awaiting Configuration",
        "icon": "⚡"
    },

    {
        "name": "Water Temperature",
        "description": "Temperature thresholds have not been confirmed.",
        "status": "Awaiting Configuration",
        "icon": "🌡️"
    },

    {
        "name": "Water Level",
        "description": "Tank dimensions and water-level limits are not available yet.",
        "status": "Awaiting Configuration",
        "icon": "💧"
    },

    {
        "name": "Pump Status",
        "description": "Pump status data has not been connected.",
        "status": "Awaiting Data",
        "icon": "🚰"
    },

    {
        "name": "Sensor Connection",
        "description": "Live sensor communication has not been connected.",
        "status": "Awaiting Integration",
        "icon": "📡"
    }

]


alert_col1, alert_col2 = st.columns(2)

for index, alert in enumerate(alert_parameters):

    target_column = (
        alert_col1 if index % 2 == 0 else alert_col2
    )

    with target_column:

        st.markdown(
            f"""
            <div class="alert-card">
                <div class="alert-title">
                    {alert['icon']} {alert['name']}
                </div>

                <div class="alert-description">
                    {alert['description']}
                </div>

                <div class="alert-description">
                    <b>Status:</b> {alert['status']}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )


st.info(
    "Alert thresholds are pending confirmation from the "
    "hydroponic system design. No normal, warning or critical "
    "classification is being applied yet."
)


# ==========================================
# ALERT HISTORY
# ==========================================

with st.expander("📋 Alert History", expanded=False):

    st.caption(
        "Alert history will appear here after live sensor "
        "monitoring is implemented."
    )

    empty_alert_history = pd.DataFrame(
        columns=[
            "Timestamp",
            "Parameter",
            "Reading",
            "Severity",
            "Status"
        ]
    )

    st.dataframe(
        empty_alert_history,
        use_container_width=True,
        hide_index=True
    )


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

st.markdown("---")

st.markdown(
    '<div class="section-title">'
    '🌱 Water Quality Monitoring'
    '</div>',
    unsafe_allow_html=True
)

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("💧 Water Level", "-- cm")

with col2:
    st.metric("⚡ TDS", f"{latest_tds:.2f} ppm")

with col3:
    st.metric("🧪 pH Level", f"{latest_ph:.2f}")

with col4:
    st.metric("🌡️ Water Temperature", f"{latest_temp:.2f} °C")

st.caption(f"Latest sample reading: {latest_time}")

st.caption(
    "Water level data is currently unavailable in the sample dataset."
)


# ==========================================
# DATASET INFORMATION
# ==========================================

st.markdown("---")

st.markdown(
    '<div class="section-title">'
    '📊 Dataset Information'
    '</div>',
    unsafe_allow_html=True
)

data_col1, data_col2, data_col3 = st.columns(3)

with data_col1:
    st.metric("Total Records", f"{len(df):,}")

with data_col2:
    st.metric("Parameters", "3")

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
                color=PLOT_TEXT,
                size=18
            )
        ),

        paper_bgcolor=PLOT_BG,
        plot_bgcolor=PLOT_BG,

        font=dict(
            color=PLOT_TEXT,
            family="Arial"
        ),

        xaxis=dict(
            title=x_title,
            color=PLOT_MUTED,
            gridcolor=PLOT_GRID,
            linecolor=PLOT_GRID,
            zerolinecolor=PLOT_GRID
        ),

        yaxis=dict(
            title=y_title,
            color=PLOT_MUTED,
            gridcolor=PLOT_GRID,
            linecolor=PLOT_GRID,
            zerolinecolor=PLOT_GRID
        ),

        legend=dict(
            font=dict(color=PLOT_TEXT),
            bgcolor="rgba(0,0,0,0)"
        ),

        height=height,
        hovermode="x unified",

        hoverlabel=dict(
            bgcolor=PLOT_CARD,
            font_color=PLOT_TEXT,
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

    st.write(f"**Trend:** {tds_trend['direction']}")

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
    "#A78BFA",
    "pH Level"
)

st.plotly_chart(
    fig_ph,
    use_container_width=True
)

ph_trend = trend_results["water_pH"]

if ph_trend:

    st.write(f"**Trend:** {ph_trend['direction']}")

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
    "#FBBF24",
    "Temperature (°C)"
)

st.plotly_chart(
    fig_temp,
    use_container_width=True
)

temp_trend = trend_results["water_temp"]

if temp_trend:

    st.write(f"**Trend:** {temp_trend['direction']}")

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
    '<div class="section-title">'
    '🔮 Water Quality Prediction'
    '</div>',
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

    prediction_time = (
        data["created_date"].iloc[-1]
        + pd.Timedelta(minutes=5)
    )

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
    "#FBBF24",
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
    """
    <div class="footer">
        <b>HYDRA | Smart Hydroponic Dashboard</b><br>
        Smart Hydroponic Water and Nutrient Monitoring System
    </div>
    """,
    unsafe_allow_html=True
)
