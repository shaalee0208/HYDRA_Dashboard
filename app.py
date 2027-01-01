
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import joblib
import requests

from pathlib import Path
from PIL import Image


# ==========================================
# FILE PATHS
# ==========================================
BASE_DIR = Path(__file__).parent

DATA_PATH = BASE_DIR / "hydra_period71.csv"
HYDRA_ARTIFACT_PATH = BASE_DIR / "HYDRA_ML_Models.pkl"
LOGO_PATH = BASE_DIR / "Group_Logo_A.png"


# ==========================================
# PAGE CONFIGURATION
# ==========================================
st.set_page_config(
    page_title="HYDRA | Smart Hydroponic Dashboard",
    page_icon=str(LOGO_PATH) if LOGO_PATH.exists() else "💧",
    layout="wide"
)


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
    CHART_TITLE_COLOR = "#5EEAD4"
    LEGEND_TEXT_COLOR = "#ECFDF5"
    LEGEND_BACKGROUND = "rgba(15,32,28,0.90)"
else:
    PLOT_TEXT = "#0F2922"
    PLOT_MUTED = "#64776F"
    PLOT_BG = "rgba(0,0,0,0)"
    PLOT_GRID = "rgba(100,119,111,0.18)"
    PLOT_CARD = "#FFFFFF"
    CHART_TITLE_COLOR = "#047857"
    LEGEND_TEXT_COLOR = "#0F2922"
    LEGEND_BACKGROUND = "rgba(255,255,255,0.90)"

PRIMARY = st.get_option("theme.primaryColor") or "#059669"


# ==========================================
# CHART THEME
# ==========================================
def apply_chart_theme(fig, title, x_title, y_title, height=350):

    fig.update_layout(
        title=dict(
            text=title,
            font=dict(
                color=CHART_TITLE_COLOR,
                size=18,
                family="Arial"
            ),
            x=0.02,
            xanchor="left"
        ),
        paper_bgcolor=PLOT_BG,
        plot_bgcolor=PLOT_BG,
        font=dict(color=PLOT_TEXT, family="Arial"),
        xaxis=dict(
            title=x_title,
            color=PLOT_MUTED,
            gridcolor=PLOT_GRID,
            linecolor=PLOT_GRID
        ),
        yaxis=dict(
            title=y_title,
            color=PLOT_MUTED,
            gridcolor=PLOT_GRID,
            linecolor=PLOT_GRID
        ),
        legend=dict(
            font=dict(
                color=LEGEND_TEXT_COLOR,
                size=12
            ),
            bgcolor=LEGEND_BACKGROUND,
            bordercolor=PLOT_GRID,
            borderwidth=1,
            orientation="v",
            yanchor="middle",
            y=0.5,
            xanchor="left",
            x=1.02
        ),
        height=height,
        hovermode="x unified",
        hoverlabel=dict(
            bgcolor=PLOT_CARD,
            font_color=PLOT_TEXT,
            bordercolor=PRIMARY
        ),
        margin=dict(l=30, r=150, t=65, b=40)
    )

    return fig


# ==========================================
# LOAD PROJECT FILES
# ==========================================
@st.cache_data
def load_logo():

    logo = Image.open(LOGO_PATH).convert("RGBA")

    bbox = logo.getchannel("A").getbbox()

    if bbox:
        logo = logo.crop(bbox)

    return logo


@st.cache_data
def load_data():

    data = pd.read_csv(DATA_PATH)

    data["created_date"] = pd.to_datetime(
        data["created_date"],
        errors="coerce"
    )

    data = data.dropna(subset=["created_date"])

    data = data.sort_values(
        "created_date"
    ).reset_index(drop=True)

    return data


@st.cache_resource
def load_hydra_artifacts():

    return joblib.load(HYDRA_ARTIFACT_PATH)


# ==========================================
# THINGSPEAK CREDENTIALS
# ==========================================
def get_thingspeak_credentials():

    try:

        config = st.secrets["thingspeak"]

        channel_id = str(
            config["channel_id"]
        ).strip()

        read_api_key = str(
            config["read_api_key"]
        ).strip()

        return channel_id, read_api_key

    except Exception:

        return "", ""


# ==========================================
# THINGSPEAK LIVE DATA
# ==========================================
@st.cache_data(ttl=30, show_spinner=False)
def load_thingspeak_data(
    channel_id,
    read_api_key,
    results=100
):

    url = (
        f"https://api.thingspeak.com/channels/"
        f"{channel_id}/feeds.json"
    )

    params = {"results": results}

    if read_api_key:
        params["api_key"] = read_api_key

    response = requests.get(
        url,
        params=params,
        timeout=15
    )

    response.raise_for_status()

    payload = response.json()

    feeds = payload.get("feeds", [])

    if not feeds:
        return pd.DataFrame()

    live = pd.DataFrame(feeds)

    field_mapping = {
        "created_at": "Timestamp",
        "field1": "Water pH",
        "field2": "TDS (ppm)",
        "field3": "Water Temperature (°C)",
        "field4": "Water Level (cm)",
        "field5": "Pump Status",
        "field6": "LED Status",
        "field7": "RSSI (dBm)"
    }

    live = live.rename(
        columns=field_mapping
    )

    expected_columns = list(
        field_mapping.values()
    )

    for column in expected_columns:

        if column not in live.columns:
            live[column] = pd.NA

    live = live[expected_columns].copy()

    live["Timestamp"] = pd.to_datetime(
        live["Timestamp"],
        errors="coerce",
        utc=True
    )

    live = live.dropna(
        subset=["Timestamp"]
    )

    live["Timestamp"] = live[
        "Timestamp"
    ].dt.tz_convert("Asia/Kuala_Lumpur")

    for column in expected_columns[1:]:

        live[column] = pd.to_numeric(
            live[column],
            errors="coerce"
        )

    return live.sort_values(
        "Timestamp"
    ).reset_index(drop=True)


# ==========================================
# HYDRODRIFT BACKGROUND / CUSTOM CSS
# ==========================================
st.markdown("""
<style>

.stApp {
    background-color: var(--background-color);
    background-image:
        radial-gradient(circle at 15% 20%,
        rgba(52,211,153,0.13), transparent 35%),
        radial-gradient(circle at 85% 75%,
        rgba(8,145,178,0.12), transparent 38%),
        linear-gradient(135deg,
        var(--background-color),
        var(--secondary-background-color),
        var(--background-color));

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
        radial-gradient(circle at 20% 80%,
        rgba(52,211,153,0.13), transparent 25%),
        radial-gradient(circle at 80% 20%,
        rgba(8,145,178,0.12), transparent 28%);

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
        radial-gradient(circle,
        rgba(52,211,153,0.25) 2px, transparent 3px),
        radial-gradient(circle,
        rgba(8,145,178,0.20) 2px, transparent 3px),
        radial-gradient(circle,
        rgba(52,211,153,0.18) 3px, transparent 4px);

    background-size: 120px 180px, 190px 240px, 250px 300px;
    background-position: 20px 100%, 80px 150%, 130px 120%;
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
        background-position: 20px 100%, 80px 150%, 130px 120%;
    }
    to {
        background-position: 20px -200%, 80px -150%, 130px -180%;
    }
}

.main .block-container {
    position: relative;
    z-index: 1;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

h1, h2, h3, h4, h5 {
    color: var(--text-color) !important;
}

p, label {
    color: var(--text-color);
}

.hydra-title {
    color: var(--primary-color);
    font-size: 42px;
    font-weight: 800;
    letter-spacing: 1.5px;
    margin-bottom: 0;
    text-shadow: 0 0 18px rgba(52,211,153,0.20);
}

.hydra-subtitle {
    color: var(--text-color);
    opacity: 0.70;
    font-size: 16px;
    margin-top: 5px;
    margin-bottom: 20px;
}

.section-title {
    color: var(--primary-color);
    font-size: 23px;
    font-weight: 750;
    margin-top: 20px;
    margin-bottom: 15px;
}

[data-testid="stMetric"] {
    background: var(--secondary-background-color);
    border: 1px solid color-mix(
        in srgb, var(--primary-color) 25%, transparent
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

[data-testid="stDataFrame"],
[data-testid="stTable"] {
    background: var(--secondary-background-color);
    border: 1px solid color-mix(
        in srgb, var(--primary-color) 25%, transparent
    );
    border-radius: 14px;
    overflow: hidden;
}

[data-testid="stAlert"] {
    border-radius: 12px;
}

.status-card, .alert-card {
    background: var(--secondary-background-color);
    border: 1px solid color-mix(
        in srgb, var(--primary-color) 25%, transparent
    );
    border-radius: 14px;
    padding: 17px;
}

.status-card {
    min-height: 105px;
}

.status-label, .alert-description {
    font-size: 13px;
    opacity: 0.70;
    margin-bottom: 8px;
}

.status-value {
    font-size: 19px;
    font-weight: 750;
    color: var(--primary-color);
}

.alert-card {
    padding: 14px 16px;
    margin-bottom: 10px;
}

.alert-title {
    font-weight: 700;
    font-size: 15px;
}

.footer {
    text-align: center;
    color: var(--text-color);
    opacity: 0.70;
    font-size: 13px;
    padding-top: 30px;
}

@media (prefers-reduced-motion: reduce) {
    .stApp, .stApp::before, .stApp::after {
        animation: none !important;
    }
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# CHECK FILES AND LOAD DATA
# ==========================================
required_files = [
    (DATA_PATH, "Dataset file hydra_period71.csv not found."),
    (HYDRA_ARTIFACT_PATH, "HYDRA_ML_Models.pkl not found."),
    (LOGO_PATH, "Logo file Group_Logo_A.png not found.")
]

for path, message in required_files:

    if not path.exists():
        st.error(message)
        st.stop()


try:

    df = load_data()

    hydra_artifacts = load_hydra_artifacts()

    logo_image = load_logo()

except Exception as error:

    st.error(
        f"Unable to load project files: {error}"
    )

    st.stop()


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

    st.error(
        f"Missing columns in sample dataset: {missing_columns}"
    )

    st.stop()


if len(df) < 6:

    st.error(
        "At least 6 records are required for historical analysis."
    )

    st.stop()


# ==========================================
# CHECK ML ARTIFACTS
# ==========================================
required_artifacts = [
    "model_A",
    "model_B",
    "scaler_A",
    "scaler_B",
    "features_A",
    "features_B",
    "sensor_cols",
    "target_cols",
    "prediction_strategy"
]

missing_artifacts = [
    key for key in required_artifacts
    if key not in hydra_artifacts
]

if missing_artifacts:

    st.error(
        f"Missing ML artifacts: {missing_artifacts}"
    )

    st.stop()


prediction_strategy = hydra_artifacts[
    "prediction_strategy"
]


# ==========================================
# HEADER
# ==========================================
header_col1, header_col2 = st.columns(
    [0.16, 0.84],
    vertical_alignment="center"
)

with header_col1:

    st.image(
        logo_image,
        width=110
    )

with header_col2:

    st.markdown(
        '<div class="hydra-title">HYDRA</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="hydra-subtitle">'
        'Smart Hydroponic Water and Nutrient Monitoring System'
        '</div>',
        unsafe_allow_html=True
    )


# ==========================================
# THINGSPEAK LIVE CONNECTION
# ==========================================
channel_id, read_api_key = get_thingspeak_credentials()

st.markdown("#### ☁️ ThingSpeak Live Connection")

refresh_col, connection_col = st.columns(
    [0.22, 0.78]
)

with refresh_col:

    if st.button(
        "🔄 Refresh Live Data",
        width="stretch"
    ):

        load_thingspeak_data.clear()


try:

    if channel_id:

        live_df = load_thingspeak_data(
            channel_id,
            read_api_key,
            results=100
        )

        live_error = None

    else:

        live_df = pd.DataFrame()
        live_error = None

except Exception as error:

    live_df = pd.DataFrame()
    live_error = str(error)


live_available = not live_df.empty

latest_live = (
    live_df.iloc[-1]
    if live_available
    else None
)


with connection_col:

    if live_available:

        st.success(
            f"Connected to ThingSpeak | "
            f"{len(live_df)} records retrieved | "
            f"Latest update: "
            f"{latest_live['Timestamp'].strftime('%d %b %Y, %H:%M:%S')}"
        )

    elif not channel_id:

        st.warning(
            "ThingSpeak credentials are not configured. "
            "Add channel_id and read_api_key under Streamlit Secrets."
        )

    elif live_error:

        st.warning(
            f"Unable to retrieve ThingSpeak data: {live_error}"
        )

    else:

        st.warning(
            "ThingSpeak is configured, but no live feed records are available yet."
        )


# ==========================================
# SYSTEM OVERVIEW
# ==========================================
st.markdown("---")

st.markdown(
    '<div class="section-title">⚙️ System Overview</div>',
    unsafe_allow_html=True
)

system_cols = st.columns(4)


if live_available:

    pump_value = latest_live["Pump Status"]

    pump_text = (
        "ON" if int(pump_value) == 1 else "OFF"
    ) if pd.notna(pump_value) else "No Data"

    system_status = [
        ("☁️ Cloud Connection", "Connected"),
        ("📡 Sensor Connection", "Data Received"),
        ("🚰 Pump Status", pump_text),
        ("📊 Data Source", "ThingSpeak Live")
    ]

else:

    system_status = [
        ("☁️ Cloud Connection", "Not Connected"),
        ("📡 Sensor Connection", "Awaiting Data"),
        ("🚰 Pump Status", "Awaiting Data"),
        ("📊 Data Source", "Sample Dataset")
    ]


for column, (label, value) in zip(
    system_cols,
    system_status
):

    with column:

        st.markdown(
            f'<div class="status-card">'
            f'<div class="status-label">{label}</div>'
            f'<div class="status-value">{value}</div>'
            f'</div>',
            unsafe_allow_html=True
        )


st.caption(
    "Connection status is based on whether ThingSpeak live feed records can be retrieved."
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
    ("🧪", "pH Level",
     "Operating thresholds have not been confirmed.",
     "Awaiting Configuration"),

    ("⚡", "TDS Level",
     "Nutrient concentration thresholds have not been confirmed.",
     "Awaiting Configuration"),

    ("🌡️", "Water Temperature",
     "Temperature thresholds have not been confirmed.",
     "Awaiting Configuration"),

    ("💧", "Water Level",
     "Tank dimensions and water-level limits are not available yet.",
     "Awaiting Configuration"),

    ("🚰", "Pump Status",
     "Pump status data has not been connected.",
     "Awaiting Data"),

    ("📡", "Sensor Connection",
     "Live sensor communication has not been fully configured.",
     "Awaiting Integration")
]


alert_col1, alert_col2 = st.columns(2)

for index, (icon, name, description, status) in enumerate(
    alert_parameters
):

    target = (
        alert_col1
        if index % 2 == 0
        else alert_col2
    )

    with target:

        st.markdown(
            f'<div class="alert-card">'
            f'<div class="alert-title">{icon} {name}</div>'
            f'<div class="alert-description">{description}</div>'
            f'<div class="alert-description">'
            f'<b>Status:</b> {status}'
            f'</div></div>',
            unsafe_allow_html=True
        )


st.info(
    "Alert thresholds are pending confirmation from the hydroponic system design. "
    "No normal, warning or critical classification is being applied yet."
)


with st.expander(
    "📋 Alert History",
    expanded=False
):

    st.caption(
        "Alert history will appear here after alert rules are configured."
    )

    st.dataframe(
        pd.DataFrame(
            columns=[
                "Timestamp",
                "Parameter",
                "Reading",
                "Severity",
                "Status"
            ]
        ),
        width="stretch",
        hide_index=True
    )


# ==========================================
# WATER QUALITY MONITORING
# ==========================================
latest_data = df.iloc[-1]

latest_time = latest_data["created_date"]

latest_ph = float(latest_data["water_pH"])
latest_tds = float(latest_data["TDS"])
latest_temp = float(latest_data["water_temp"])


st.markdown("---")

st.markdown(
    '<div class="section-title">'
    '🌱 Water Quality Monitoring'
    '</div>',
    unsafe_allow_html=True
)


col1, col2, col3, col4 = st.columns(4)


if live_available:

    live_values = [
        latest_live["Water Level (cm)"],
        latest_live["TDS (ppm)"],
        latest_live["Water pH"],
        latest_live["Water Temperature (°C)"]
    ]

    labels = [
        "💧 Water Level",
        "⚡ TDS",
        "🧪 pH Level",
        "🌡️ Water Temperature"
    ]

    units = [
        " cm",
        " ppm",
        "",
        " °C"
    ]

    for col, label, value, unit in zip(
        [col1, col2, col3, col4],
        labels,
        live_values,
        units
    ):

        with col:

            display = (
                f"{value:.2f}{unit}"
                if pd.notna(value)
                else "No Data"
            )

            st.metric(label, display)


    st.caption(
        f"Live ThingSpeak reading: "
        f"{latest_live['Timestamp'].strftime('%d %b %Y, %H:%M:%S')} "
        "(Malaysia Time)"
    )


else:

    with col1:
        st.metric("💧 Water Level", "-- cm")

    with col2:
        st.metric("⚡ TDS", f"{latest_tds:.2f} ppm")

    with col3:
        st.metric("🧪 pH Level", f"{latest_ph:.2f}")

    with col4:
        st.metric("🌡️ Water Temperature", f"{latest_temp:.2f} °C")

    st.caption(
        f"Sample dataset reading: {latest_time}"
    )

    st.caption(
        "Live sensor values are unavailable. "
        "Values shown come from the historical sample dataset."
    )


if live_available:

    extra_col1, extra_col2, extra_col3 = st.columns(3)

    pump_value = latest_live["Pump Status"]
    led_value = latest_live["LED Status"]
    rssi_value = latest_live["RSSI (dBm)"]

    with extra_col1:

        pump_display = (
            "ON" if int(pump_value) == 1 else "OFF"
        ) if pd.notna(pump_value) else "No Data"

        st.metric(
            "🚰 Pump Status",
            pump_display
        )

    with extra_col2:

        led_display = (
            "ON" if int(led_value) == 1 else "OFF"
        ) if pd.notna(led_value) else "No Data"

        st.metric(
            "💡 LED Status",
            led_display
        )

    with extra_col3:

        st.metric(
            "📶 Wi-Fi Signal (RSSI)",
            f"{rssi_value:.0f} dBm"
            if pd.notna(rssi_value)
            else "No Data"
        )


# ==========================================
# LIVE SENSOR HISTORY
# ==========================================
if live_available:

    st.markdown("---")

    st.markdown(
        '<div class="section-title">'
        '📡 Live Sensor History (ThingSpeak)'
        '</div>',
        unsafe_allow_html=True
    )

    live_parameter = st.selectbox(
        "Select parameter to view",
        [
            "Water pH",
            "TDS (ppm)",
            "Water Temperature (°C)",
            "Water Level (cm)"
        ],
        key="live_parameter_selector"
    )

    live_chart_data = live_df.dropna(
        subset=[live_parameter]
    ).tail(100)


    if not live_chart_data.empty:

        live_fig = go.Figure()

        live_fig.add_trace(
            go.Scatter(
                x=live_chart_data["Timestamp"],
                y=live_chart_data[live_parameter],
                mode="lines+markers",
                name=live_parameter,
                line=dict(
                    color=PRIMARY,
                    width=2.5
                ),
                marker=dict(size=5)
            )
        )

        live_fig = apply_chart_theme(
            live_fig,
            f"Live {live_parameter} Trend",
            "Time",
            live_parameter
        )

        st.plotly_chart(
            live_fig,
            width="stretch"
        )

    else:

        st.info(
            f"No valid readings available for {live_parameter}."
        )


    st.markdown("#### Latest ThingSpeak Records")

    st.dataframe(
        live_df.tail(10).sort_values(
            "Timestamp",
            ascending=False
        ).reset_index(drop=True),
        width="stretch",
        hide_index=True
    )

    st.caption(
        "Live history contains the latest records retrieved from ThingSpeak. "
        "The feed refreshes when the page reruns or Refresh Live Data is selected."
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
    st.metric(
        "Total Records",
        f"{len(df):,}"
    )

with data_col2:
    st.metric(
        "Historical Parameters",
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
    width="stretch",
    hide_index=True
)

st.caption(
    "This historical sample dataset is used for trend analysis. "
    "The ThingSpeak dataset used for the new ML experiments is stored separately."
)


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
        "minimum": float(values.min()),
        "maximum": float(values.max()),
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


trend_results = {
    column: analyse_trend(
        history,
        column,
        settings["tolerance"]
    )
    for column, settings in trend_settings.items()
}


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
        f"{stable_count} out of 3 parameters show relatively stable trends "
        "within the selected observation period."
    )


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


def show_trend_details(result, unit):

    if result:

        st.write(
            f"**Trend:** {result['direction']}"
        )

        st.caption(
            f"Starting: {result['starting']:.2f}{unit} | "
            f"Latest: {result['latest']:.2f}{unit} | "
            f"Minimum: {result['minimum']:.2f}{unit} | "
            f"Maximum: {result['maximum']:.2f}{unit}"
        )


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
    width="stretch"
)

show_trend_details(
    trend_results["TDS"],
    " ppm"
)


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
    width="stretch"
)

show_trend_details(
    trend_results["water_pH"],
    ""
)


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
    width="stretch"
)

show_trend_details(
    trend_results["water_temp"],
    " °C"
)


st.caption(
    "Trend descriptions are based on the latest 60 records. "
    "They describe changes over time and do not determine water safety."
)


# ==========================================
# HYDRA ML PREDICTION
# ==========================================
st.markdown("---")

st.markdown(
    '<div class="section-title">'
    '🔮 AI-Based Water Quality Prediction'
    '</div>',
    unsafe_allow_html=True
)

st.write(
    "The system provides a five-minute-ahead forecast for "
    "water pH, TDS, water temperature and water level "
    "using the selected prediction strategy evaluated "
    "during the HYDRA ML experiments."
)


# ==========================================
# PREDICTION AVAILABILITY
# ==========================================
prediction_columns = [
    "Water pH",
    "TDS (ppm)",
    "Water Temperature (°C)",
    "Water Level (cm)"
]


if not live_available:

    st.warning(
        "Live ThingSpeak data is unavailable. "
        "The prediction module requires live sensor readings "
        "and will not use the historical sample dataset as ML input."
    )

elif latest_live[prediction_columns].isna().any():

    st.warning(
        "Some live sensor readings are missing. "
        "A complete set of four sensor readings is required "
        "to generate the four-parameter forecast."
    )

else:

    # Current live sensor values
    current_values = {
        "Water_pH": float(latest_live["Water pH"]),
        "TDS_ppm": float(latest_live["TDS (ppm)"]),
        "Water_Temperature_C": float(
            latest_live["Water Temperature (°C)"]
        ),
        "Water_Level_cm": float(
            latest_live["Water Level (cm)"]
        )
    }


    # ==========================================
    # PERSISTENCE FORECAST
    # ==========================================
    # Persistence uses the latest measured value
    # as the estimated value five minutes ahead.

    predicted_values = {}

    for parameter, current_value in current_values.items():

        predicted_values[parameter] = current_value


    prediction_time = (
        latest_live["Timestamp"]
        + pd.Timedelta(minutes=5)
    )


    # ==========================================
    # PREDICTION DISPLAY
    # ==========================================
    st.markdown(
        "#### Predicted Values (5 Minutes Ahead)"
    )

    pred_col1, pred_col2, pred_col3, pred_col4 = st.columns(4)


    prediction_display = [
        (
            pred_col1,
            "🧪 Predicted pH",
            "Water_pH",
            ""
        ),

        (
            pred_col2,
            "⚡ Predicted TDS",
            "TDS_ppm",
            " ppm"
        ),

        (
            pred_col3,
            "🌡️ Predicted Temperature",
            "Water_Temperature_C",
            " °C"
        ),

        (
            pred_col4,
            "💧 Predicted Water Level",
            "Water_Level_cm",
            " cm"
        )
    ]


    for column, label, key, unit in prediction_display:

        with column:

            predicted = predicted_values[key]

            current = current_values[key]

            st.metric(
                label,
                f"{predicted:.2f}{unit}",
                delta=f"{predicted - current:+.2f}{unit}"
            )


    st.caption(
        f"Forecast timestamp: "
        f"{prediction_time.strftime('%d %b %Y, %H:%M:%S')} "
        "(Malaysia Time)"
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
            current_values["Water_pH"],
            predicted_values["Water_pH"],
            0.02,
            ""
        )
    )

    st.info(
        prediction_insight(
            "TDS",
            current_values["TDS_ppm"],
            predicted_values["TDS_ppm"],
            1.0,
            " ppm"
        )
    )

    st.info(
        prediction_insight(
            "Water Temperature",
            current_values["Water_Temperature_C"],
            predicted_values["Water_Temperature_C"],
            0.05,
            " °C"
        )
    )

    st.info(
        prediction_insight(
            "Water Level",
            current_values["Water_Level_cm"],
            predicted_values["Water_Level_cm"],
            0.1,
            " cm"
        )
    )


    # ==========================================
    # FORECAST VISUALIZATION
    # ==========================================
    st.markdown("---")

    st.markdown(
        "#### 📉 Forecast Visualization"
    )


    def create_live_forecast_chart(
        data,
        column,
        title,
        color,
        predicted_value,
        unit
    ):

        chart_data = data.dropna(
            subset=[column]
        ).tail(100)

        fig = go.Figure()

        fig.add_trace(
            go.Scatter(
                x=chart_data["Timestamp"],
                y=chart_data[column],
                mode="lines+markers",
                name="Live Sensor Data",
                line=dict(
                    color=color,
                    width=2.5
                ),
                marker=dict(size=5)
            )
        )


        last_time = chart_data["Timestamp"].iloc[-1]

        forecast_time = (
            last_time + pd.Timedelta(minutes=5)
        )


        fig.add_trace(
            go.Scatter(
                x=[last_time, forecast_time],
                y=[
                    chart_data[column].iloc[-1],
                    predicted_value
                ],
                mode="lines",
                name="Five-Minute Forecast",
                line=dict(
                    color="#F59E0B",
                    width=2.5,
                    dash="dash"
                )
            )
        )


        fig.add_trace(
            go.Scatter(
                x=[forecast_time],
                y=[predicted_value],
                mode="markers+text",
                name="Forecast Value",
                marker=dict(
                    color="#F59E0B",
                    size=12,
                    symbol="diamond"
                ),
                text=[
                    f"{predicted_value:.2f}{unit}"
                ],
                textposition="top center",
                textfont=dict(
                    color="#F59E0B"
                )
            )
        )


        return apply_chart_theme(
            fig,
            title,
            "Time",
            unit
        )


    forecast_parameters = [
        (
            "Water pH",
            "Water pH",
            "Water_pH",
            "#A78BFA",
            ""
        ),

        (
            "TDS (ppm)",
            "TDS Forecast",
            "TDS_ppm",
            PRIMARY,
            " ppm"
        ),

        (
            "Water Temperature (°C)",
            "Temperature Forecast",
            "Water_Temperature_C",
            "#22D3EE",
            " °C"
        ),

        (
            "Water Level (cm)",
            "Water Level Forecast",
            "Water_Level_cm",
            "#FBBF24",
            " cm"
        )
    ]


    for column, title, key, color, unit in forecast_parameters:

        forecast_fig = create_live_forecast_chart(
            live_df,
            column,
            title,
            color,
            predicted_values[key],
            unit
        )

        st.plotly_chart(
            forecast_fig,
            width="stretch"
        )


    # ==========================================
    # PREDICTION METHOD INFORMATION
    # ==========================================
    st.markdown("#### Prediction Method")

    st.write(
        "**Selected Strategy:** Persistence Baseline"
    )

    st.write(
        "**Prediction Horizon:** 5 minutes ahead"
    )

    st.write(
        "**Input Source:** ThingSpeak live sensor readings"
    )

    st.write(
        "**Prediction Parameters:** Water pH, TDS, "
        "Water Temperature and Water Level"
    )

    st.caption(
        "The Persistence Baseline uses the latest measured value "
        "as the forecast for the next five minutes. "
        "This strategy achieved the lowest test MAE among the "
        "evaluated methods in the current experiment."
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
- **Experiment Algorithms:** Linear Regression (Model A and Model B)
- **Selected Forecast Strategy:** Persistence Baseline
- **Prediction Parameters:** Water pH, TDS, Water Temperature and Water Level
- **Prediction Horizon:** 5 minutes ahead
- **Training Dataset:** HYDRA ThingSpeak prepared dataset
- **Evaluation Metrics:** MAE, RMSE and R²
- **Model Storage:** HYDRA_ML_Models.pkl
- **Live Data Source:** ThingSpeak
""")


with st.expander(
    "View Model Experiment Information",
    expanded=False
):

    st.write(
        "**Model A:** 24 input features, including all four sensor parameters."
    )

    st.write(
        "**Model B:** 18 input features, excluding water-level features."
    )

    st.write(
        "**Validation and Test:** Chronological data splitting."
    )

    st.write(
        "**Selected Strategy:** Persistence achieved the lowest test MAE "
        "for all four prediction targets in the current experiment."
    )

    st.caption(
        "The trained Linear Regression models are retained in the "
        "artifact file for experimental comparison. They are not "
        "used as the primary forecast strategy."
    )


st.warning(
    "The selected Persistence Baseline is a short-term reference forecast, "
    "not an independently learned AI prediction. Its performance is based "
    "on the current experimental test dataset and should be validated "
    "continuously using additional real hydroponic sensor data."
)


# ==========================================
# FOOTER
# ==========================================
st.markdown("""
<div class="footer">

    <b>HYDRA | Smart Hydroponic Dashboard</b><br>

    Smart Hydroponic Water and Nutrient Monitoring System

</div>
""", unsafe_allow_html=True)
