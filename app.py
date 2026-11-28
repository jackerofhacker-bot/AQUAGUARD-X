"""
================================================================================
AQUAGUARD X: AI-POWERED SMART WATER LEAKAGE DETECTION & MANAGEMENT SYSTEM
Commercial Industrial IoT Monitoring Platform for Universities, Smart Cities & Industries
================================================================================
"""

import streamlit as st
from datetime import datetime

# Streamlit Page Configuration - Must be the first Streamlit command
st.set_page_config(
    page_title="AQUAGUARD X | AI Water Leakage Intelligence",
    page_icon="💧",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Core imports
import config
from backend.database import init_db
from utils.ui_components import inject_theme
from sensors.simulator import simulator
from backend.analytics import get_kpi_summary

# Import page modules
from pages import (
    dashboard,
    monitoring,
    detection,
    digital_twin,
    zones,
    analytics,
    assistant,
    alerts,
    valves,
    sensors,
    reports,
    settings,
    login
)

# Initialize database on app startup
init_db()

# Apply futuristic dark theme CSS
inject_theme()

# Session State Initialization
if "authenticated" not in st.session_state:
    st.session_state["authenticated"] = True  # Ready for immediate hackathon evaluation
if "user" not in st.session_state:
    st.session_state["user"] = {
        "username": "admin",
        "full_name": "Chief Facility Engineer",
        "role": "admin"
    }
if "simulation_active" not in st.session_state:
    st.session_state["simulation_active"] = False
if "current_page" not in st.session_state:
    st.session_state["current_page"] = "Main Dashboard"
if "sim_scenario" not in st.session_state:
    st.session_state["sim_scenario"] = "LEAK_BURST_BLOCK_A"

# --- SIDEBAR NAVIGATION & SIMULATION CONTROLS ---
with st.sidebar:
    # Futuristic Industrial Brand Header
    st.markdown("""
    <div style="padding: 10px 0 16px 0; border-bottom: 1px solid #162B55; margin-bottom: 16px;">
        <div style="display: flex; align-items: center; gap: 10px;">
            <div style="font-size: 2rem;">💧</div>
            <div>
                <div style="font-size: 1.35rem; font-weight: 800; letter-spacing: 0.5px; color: #00E5FF; line-height: 1.1;">
                    AQUAGUARD X
                </div>
                <div style="font-size: 0.72rem; color: #80DEEA; font-weight: 600; letter-spacing: 1.2px;">
                    AI WATER INTELLIGENCE
                </div>
            </div>
        </div>
        <div style="display: flex; align-items: center; gap: 8px; margin-top: 10px;">
            <span style="display: inline-block; width: 8px; height: 8px; border-radius: 50%; background: #00E676; box-shadow: 0 0 8px #00E676;"></span>
            <span style="font-size: 0.72rem; color: #B0BEC5;">APEX SMART CAMPUS &bull; LIVE</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # =========================================================================
    # SECTION 13: LIVE SIMULATION MODE CONTROLS (CRUCIAL FOR HACKATHON DEMO)
    # =========================================================================
    st.markdown("""
    <div style="background: rgba(0, 229, 255, 0.05); border: 1px solid #1A3668; border-radius: 8px; padding: 12px; margin-bottom: 18px;">
        <div style="font-size: 0.75rem; color: #00E5FF; font-weight: 700; letter-spacing: 1px; margin-bottom: 8px;">
            ⚡ LIVE SIMULATION CONTROLS
        </div>
    """, unsafe_allow_html=True)

    sim_scenario_choice = st.selectbox(
        "Demonstration Scenario:",
        [
            "Critical Pipe Burst (Block A)",
            "Night Fixture Seepage (Hostels)",
            "Water Hammer Surge (Laboratories)",
            "Normal Steady Flow (All Zones)"
        ],
        index=0,
        label_visibility="collapsed"
    )

    scenario_map = {
        "Critical Pipe Burst (Block A)": "LEAK_BURST_BLOCK_A",
        "Night Fixture Seepage (Hostels)": "PRESSURE_DROP_HOSTEL",
        "Water Hammer Surge (Laboratories)": "LABS_WATER_HAMMER",
        "Normal Steady Flow (All Zones)": "NORMAL"
    }
    selected_scenario_code = scenario_map[sim_scenario_choice]

    col_sim1, col_sim2 = st.columns(2)
    with col_sim1:
        # REQUIRED BUTTON: "START LIVE SIMULATION"
        if st.button("🚀 START LIVE SIMULATION", use_container_width=True):
            st.session_state["simulation_active"] = True
            st.session_state["sim_scenario"] = selected_scenario_code
            # Step simulator
            res = simulator.step(selected_scenario_code)
            st.toast(f"Simulation Activated: {sim_scenario_choice}", icon="🚨" if "Burst" in sim_scenario_choice else "⚡")
            st.rerun()

    with col_sim2:
        # REQUIRED BUTTON: "RESET SIMULATION"
        if st.button("🔄 RESET SIMULATION", use_container_width=True):
            st.session_state["simulation_active"] = False
            simulator.reset()
            st.toast("Campus network reset to nominal baseline.", icon="✅")
            st.rerun()

    st.markdown("</div>", unsafe_allow_html=True)

    # 13 Application Pages Navigation
    st.markdown("<div style='font-size: 0.75rem; color: #80DEEA; font-weight: 700; letter-spacing: 1.2px; margin-bottom: 6px;'>NAVIGATION</div>", unsafe_allow_html=True)
    
    pages_list = [
        ("📊 Main Dashboard", "Main Dashboard"),
        ("🌊 Live Pipeline Monitoring", "Live Pipeline Monitoring"),
        ("🔬 AI Leakage Detection", "AI Leakage Detection"),
        ("🌐 Digital Twin Pipeline", "Digital Twin"),
        ("🏢 Smart Zone Detection", "Zone Management"),
        ("🧮 Water Loss Calculator", "Water Analytics"),
        ("💧 AQUA AI Assistant", "AQUA AI Assistant"),
        ("🔔 Smart Alert Center", "Notifications"),
        ("🎛️ Automatic Valve Controls", "Valve Management"),
        ("📡 Sensor Management", "Sensor Management"),
        ("📄 Report Generation", "Reports"),
        ("⚙️ Platform Settings", "Settings"),
        ("🔐 Operator Login", "Login and Registration")
    ]

    for label, page_key in pages_list:
        is_active = (st.session_state["current_page"] == page_key)
        btn_type = "primary" if is_active else "secondary"
        if st.button(label, key=f"nav_{page_key}", use_container_width=True):
            st.session_state["current_page"] = page_key
            st.rerun()

    # Footer User & System Health Pill
    st.markdown("<div style='height: 24px;'></div>", unsafe_allow_html=True)
    user_info = st.session_state.get("user", {})
    st.markdown(f"""
    <div style="border-top: 1px solid #162B55; padding-top: 14px; font-size: 0.75rem; color: #80DEEA;">
        <div>OPERATOR: <b style="color: #FFFFFF;">{user_info.get('full_name', 'System Admin')}</b></div>
        <div>ROLE: <span style="color: #00FFC2;">{user_info.get('role', 'admin').upper()}</span></div>
        <div style="margin-top: 6px; color: #546E7A;">AQUAGUARD X &bull; v{config.APP_VERSION}</div>
    </div>
    """, unsafe_allow_html=True)

# --- PAGE ROUTING CONTROLLER ---
page = st.session_state.get("current_page", "Main Dashboard")

try:
    if page == "Main Dashboard":
        dashboard.render()
    elif page == "Live Pipeline Monitoring":
        monitoring.render()
    elif page == "AI Leakage Detection":
        detection.render()
    elif page == "Digital Twin":
        digital_twin.render()
    elif page == "Zone Management":
        zones.render()
    elif page == "Water Analytics":
        analytics.render()
    elif page == "AQUA AI Assistant":
        assistant.render()
    elif page == "Notifications":
        alerts.render()
    elif page == "Valve Management":
        valves.render()
    elif page == "Sensor Management":
        sensors.render()
    elif page == "Reports":
        reports.render()
    elif page == "Settings":
        settings.render()
    elif page == "Login and Registration":
        login.render()
    else:
        dashboard.render()
except Exception as e:
    st.error(f"Application Runtime Notice: {e}")
    st.exception(e)

