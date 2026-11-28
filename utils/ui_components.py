"""
AQUAGUARD X - UI Component Library and Futuristic Industrial Styling
Provides custom CSS, glassmorphism cards, animated status indicators,
and custom Plotly industrial dark layout presets.
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import config

CUSTOM_CSS = """
<style>
/* Main Background and Industrial Theme */
[data-testid="stAppViewContainer"] {
    background: radial-gradient(circle at 15% 15%, #0B1938 0%, #070D1E 65%, #040711 100%) !important;
    color: #E0F7FA !important;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
}

[data-testid="stHeader"] {
    background: rgba(7, 13, 30, 0.85) !important;
    backdrop-filter: blur(8px);
}

[data-testid="stSidebar"] {
    background-color: #0A142D !important;
    border-right: 1px solid #162B55 !important;
}

/* Glassmorphism Metric Cards */
.aqua-card {
    background: linear-gradient(135deg, rgba(13, 27, 62, 0.85) 0%, rgba(10, 20, 48, 0.95) 100%);
    border: 1px solid #1A2E66;
    border-radius: 12px;
    padding: 18px 20px;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.45);
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    position: relative;
    overflow: hidden;
}

.aqua-card:hover {
    border-color: #00E5FF;
    box-shadow: 0 6px 28px rgba(0, 229, 255, 0.22);
    transform: translateY(-2px);
}

.aqua-card::before {
    content: "";
    position: absolute;
    top: 0;
    left: 0;
    width: 4px;
    height: 100%;
    background: linear-gradient(180deg, #00E5FF, #00FFC2);
}

.aqua-card-critical {
    border-color: #FF1744 !important;
    background: linear-gradient(135deg, rgba(45, 10, 20, 0.9) 0%, rgba(20, 5, 10, 0.95) 100%) !important;
    box-shadow: 0 4px 24px rgba(255, 23, 68, 0.3) !important;
}

.aqua-card-critical::before {
    background: linear-gradient(180deg, #FF1744, #FF5252) !important;
}

.aqua-card-warning {
    border-color: #FFD600 !important;
}

.aqua-card-warning::before {
    background: linear-gradient(180deg, #FFD600, #FFAB00) !important;
}

.card-title {
    font-size: 0.82rem;
    text-transform: uppercase;
    letter-spacing: 1.2px;
    color: #80DEEA;
    margin-bottom: 6px;
    font-weight: 600;
}

.card-value {
    font-size: 1.9rem;
    font-weight: 700;
    color: #FFFFFF;
    letter-spacing: -0.5px;
    line-height: 1.2;
}

.card-unit {
    font-size: 0.9rem;
    font-weight: 500;
    color: #00E5FF;
    margin-left: 4px;
}

.card-sub {
    font-size: 0.78rem;
    color: #90A4AE;
    margin-top: 6px;
}

/* Pulsing Status Badges */
.pulse-badge {
    display: inline-flex;
    align-items: center;
    padding: 3px 10px;
    border-radius: 20px;
    font-size: 0.75rem;
    font-weight: 600;
    letter-spacing: 0.6px;
}

.pulse-critical {
    background: rgba(255, 23, 68, 0.18);
    color: #FF5252;
    border: 1px solid #FF1744;
    animation: pulse-red 1.8s infinite;
}

.pulse-warning {
    background: rgba(255, 214, 0, 0.18);
    color: #FFD600;
    border: 1px solid #FFD600;
}

.pulse-normal {
    background: rgba(0, 230, 118, 0.15);
    color: #00E676;
    border: 1px solid #00E676;
}

@keyframes pulse-red {
    0% { box-shadow: 0 0 0 0 rgba(255, 23, 68, 0.7); }
    70% { box-shadow: 0 0 0 10px rgba(255, 23, 68, 0); }
    100% { box-shadow: 0 0 0 0 rgba(255, 23, 68, 0); }
}

/* Streamlit Button Styling */
div.stButton > button {
    background: linear-gradient(135deg, #0D2354 0%, #153273 100%);
    color: #E0F7FA;
    border: 1px solid #00E5FF;
    border-radius: 8px;
    font-weight: 600;
    transition: all 0.25s ease;
    box-shadow: 0 2px 10px rgba(0, 229, 255, 0.15);
}

div.stButton > button:hover {
    background: linear-gradient(135deg, #00E5FF 0%, #00B4D8 100%);
    color: #070D1E;
    border-color: #00FFC2;
    box-shadow: 0 4px 18px rgba(0, 229, 255, 0.4);
    transform: translateY(-1px);
}

/* Red button for Emergency Valve Cutoff / Stop */
.btn-emergency div.stButton > button {
    background: linear-gradient(135deg, #B71C1C 0%, #D32F2F 100%) !important;
    border-color: #FF1744 !important;
    color: #FFFFFF !important;
}

.btn-emergency div.stButton > button:hover {
    background: linear-gradient(135deg, #FF1744 0%, #FF5252 100%) !important;
    box-shadow: 0 4px 20px rgba(255, 23, 68, 0.5) !important;
}

/* Table styling */
div[data-testid="stTable"] {
    background-color: #0D1B3E;
    border-radius: 8px;
    overflow: hidden;
}

/* Form input styling */
.stTextInput > div > div > input, .stSelectbox > div > div > div {
    background-color: #0D1A38 !important;
    color: #FFFFFF !important;
    border: 1px solid #1E376E !important;
}
</style>
"""

def inject_theme():
    """Injects high-end futuristic styling into the Streamlit session."""
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

def render_metric_card(
    title: str,
    value: str,
    unit: str = "",
    subtext: str = "",
    status: str = "normal",
    icon: str = "💧"
):
    """Renders a responsive industrial IoT KPI card."""
    card_class = "aqua-card"
    if status == "critical":
        card_class += " aqua-card-critical"
    elif status == "warning":
        card_class += " aqua-card-warning"

    html = f"""
    <div class="{card_class}">
        <div style="display: flex; justify-content: space-between; align-items: center;">
            <div class="card-title">{title}</div>
            <div style="font-size: 1.2rem;">{icon}</div>
        </div>
        <div class="card-value">{value}<span class="card-unit">{unit}</span></div>
        <div class="card-sub">{subtext}</div>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)

def get_plotly_layout_defaults() -> dict:
    """Standard layout parameters for Plotly industrial charts."""
    return {
        "paper_bgcolor": "rgba(10, 20, 48, 0.6)",
        "plot_bgcolor": "rgba(7, 13, 30, 0.4)",
        "font": {"color": "#E0F7FA", "family": "Inter, sans-serif"},
        "margin": {"l": 30, "r": 20, "t": 40, "b": 30},
        "xaxis": {
            "gridcolor": "#16284F",
            "zerolinecolor": "#1E3A70",
            "showline": True,
            "linecolor": "#1E3A70"
        },
        "yaxis": {
            "gridcolor": "#16284F",
            "zerolinecolor": "#1E3A70",
            "showline": True,
            "linecolor": "#1E3A70"
        },
        "legend": {
            "bgcolor": "rgba(13, 27, 62, 0.7)",
            "bordercolor": "#1A2E66",
            "borderwidth": 1
        }
    }

