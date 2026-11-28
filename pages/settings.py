"""
AQUAGUARD X - Platform Settings & Configuration Page
Hydraulic threshold calibrations, economic tariffs, user profiles, and database operations.
"""

import streamlit as st
import config
from backend.database import get_connection, log_audit, init_db

def render():
    st.markdown("""
    <div style="margin-bottom: 16px;">
        <h1 style="color: #00E5FF; font-size: 1.85rem; margin: 0;">Platform Settings & Calibrations</h1>
        <p style="color: #80DEEA; font-size: 0.9rem; margin: 0;">System Calibration Envelopes, Municipal Water Tariffs & Edge Parameters</p>
    </div>
    """, unsafe_allow_html=True)

    tab_thresh, tab_tariffs, tab_user, tab_db = st.tabs([
        "⚙️ AI & Sensor Thresholds",
        "💰 Economic Tariffs",
        "👤 User Profile & Access",
        "🗄️ Database Operations"
    ])

    with tab_thresh:
        st.markdown("##### AI Leakage Detection Parameters")
        st.caption("Adjust sensitivity of the hybrid Isolation Forest and hydraulic anomaly detectors.")

        p_drop_warn = st.slider(
            "Pressure Drop Warning Threshold (Bar)",
            0.3, 1.5, float(config.ANOMALY_CONFIG["pressure_drop_threshold_bar"]), 0.05,
            help="Pressure drop below nominal that triggers a Suspected Leakage warning."
        )
        p_drop_crit = st.slider(
            "Pressure Collapse Critical Threshold (Bar)",
            0.8, 2.5, float(config.ANOMALY_CONFIG["pressure_critical_drop_bar"]), 0.05,
            help="Pressure collapse that confirms a Severe Rupture."
        )
        flow_surge = st.slider(
            "Flow Surge Multiplier (%)",
            120, 250, int(config.ANOMALY_CONFIG["surge_ratio_threshold"] * 100), 5,
            help="Flow rate above expected diurnal baseline that flags abnormal demand."
        )
        night_flow = st.slider(
            "Minimum Night Flow (MNF) Tolerance (L/min)",
            5.0, 50.0, float(config.ANOMALY_CONFIG["night_flow_threshold_lpm"]), 1.0,
            help="Maximum acceptable baseline continuous draw between 01:00 - 05:00."
        )

        if st.button("💾 Save Threshold Parameters"):
            config.ANOMALY_CONFIG["pressure_drop_threshold_bar"] = p_drop_warn
            config.ANOMALY_CONFIG["pressure_critical_drop_bar"] = p_drop_crit
            config.ANOMALY_CONFIG["surge_ratio_threshold"] = flow_surge / 100.0
            config.ANOMALY_CONFIG["night_flow_threshold_lpm"] = night_flow
            st.success("Hydraulic threshold parameters updated.")

    with tab_tariffs:
        st.markdown("##### Municipal Water Economics")
        tariff = st.number_input(
            "Municipal Water Cost per 1,000 Liters (kL) in INR",
            value=float(config.WATER_COST_PER_KL),
            step=1.0
        )
        pump_energy = st.number_input(
            "Pumping Energy Consumption (kWh per kL)",
            value=float(config.PUMPING_ENERGY_PER_KL_KWH),
            step=0.05
        )
        co2_factor = st.number_input(
            "Carbon Emission Factor (kg CO2 per kWh)",
            value=float(config.CO2_PER_KWH_KG),
            step=0.02
        )

        if st.button("💾 Save Economic Models"):
            config.WATER_COST_PER_KL = tariff
            config.PUMPING_ENERGY_PER_KL_KWH = pump_energy
            config.CO2_PER_KWH_KG = co2_factor
            st.success("Economic tariff models updated.")

    with tab_user:
        user = st.session_state.get("user", {"username": "admin", "full_name": "System Administrator", "role": "admin"})
        st.markdown(f"""
        <div style="background: #0D1A38; border: 1px solid #162B55; border-radius: 8px; padding: 18px; margin-bottom: 16px;">
            <div style="font-size: 0.8rem; color: #80DEEA;">AUTHENTICATED OPERATOR</div>
            <div style="font-size: 1.3rem; font-weight: 700; color: #FFFFFF;">{user['full_name']}</div>
            <div style="font-size: 0.85rem; color: #00E5FF; margin-top: 4px;">Role: <b>{user['role'].upper()}</b> &bull; User: @{user['username']}</div>
        </div>
        """, unsafe_allow_html=True)

        if st.button("🚪 Sign Out of Platform"):
            st.session_state["authenticated"] = False
            st.session_state["user"] = None
            st.rerun()

    with tab_db:
        st.markdown("##### Platform Storage & System Maintenance")
        st.caption("Manage local SQLite persistence and sample baseline datasets.")

        st.markdown(f"**Database Path:** `{config.DB_PATH}`")
        st.markdown(f"**Sample Telemetry Path:** `{config.SAMPLE_DATA_PATH}`")

        col_d1, col_d2 = st.columns(2)
        with col_d1:
            if st.button("🧹 Clear All Incident History"):
                conn = get_connection()
                conn.execute("DELETE FROM incidents")
                conn.commit()
                conn.close()
                st.success("Incident logs cleared.")
        with col_d2:
            if st.button("🔄 Re-Seed Baseline Historical Telemetry"):
                init_db()
                st.success("Database baseline re-seeded successfully.")

