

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
MODEL_PATH = BASE_DIR / "hydra_linear_regression.pkl"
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
# STREAMLIT THEME COLORS
# ==========================================

THEME_BASE = st.get_option("theme.base") or "light"
