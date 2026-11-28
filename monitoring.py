"""
AQUAGUARD X - Live Pipeline Monitoring Page
Real-time hydraulic telemetry gauges, high-frequency pressure tracking,
acoustic sensor feedback, and multi-zone comparative matrix.
"""

import streamlit as st
import plotly.graph_objects as go
from datetime import datetime
import config
from backend.analytics import get_zone_status_table, get_hourly_consumption_data
from utils.ui_components import get_plotly_layout_defaults

def render():
    st.markdown("""
    <div style="margin-bottom: 16px;">
        <h1 style="color: #00E5FF; font-size: 1.85rem; margin: 0;">Live Pipeline Telemetry & Gauges</h1>
        <p style="color: #80DEEA; font-size: 0.9rem; margin: 0;">Sub-second Ingestion from Ultrasonic Flow Meters & Piezoelectric Transducers</p>
    </div>
    """, unsafe_allow_html=True)

    zones = get_zone_status_table()
    zone_options = {z["zone_id"]: f"{z['short_name']} ({z['category']})" for z in zones}
    
    col_select, col_refresh = st.columns([3, 1])
    with col_select:
        selected_zone_id = st.selectbox(
            "Select Pipeline Zone for Detailed Diagnostic:",
            options=list(zone_options.keys()),
            format_func=lambda x: zone_options[x]
        )
    with col_refresh:
        st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
        if st.button("🔄 Poll Latest Telemetry", use_container_width=True):
            st.rerun()

    selected_zone = next((z for z in zones if z["zone_id"] == selected_zone_id), zones[0])
    zconfig = config.ZONES.get(selected_zone_id, config.ZONES["BLK-A"])
    layout_defaults = get_plotly_layout_defaults()

    # Gauges Row
    col_gauge1, col_gauge2, col_status = st.columns([1.5, 1.5, 1])

    with col_gauge1:
        # Flow Rate Gauge
        fig_flow = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=selected_zone["current_flow_lpm"],
            delta={"reference": zconfig["base_flow_lpm"], "valueformat": ".1f", "suffix": " L/m"},
            number={"suffix": " L/min", "font": {"color": "#FFFFFF", "size": 28}},
            title={"text": "<b>Current Flow Rate</b>", "font": {"color": "#80DEEA", "size": 16}},
            gauge={
                "axis": {"range": [0, zconfig["max_flow_lpm"] * 1.3], "tickcolor": "#80DEEA"},
                "bar": {"color": "#00E5FF"},
                "bgcolor": "#0D1B3E",
                "borderwidth": 1,
                "bordercolor": "#1A2E66",
                "steps": [
                    {"range": [0, zconfig["base_flow_lpm"] * 0.4], "color": "rgba(41, 121, 255, 0.2)"},
                    {"range": [zconfig["base_flow_lpm"] * 0.4, zconfig["max_flow_lpm"]], "color": "rgba(0, 230, 118, 0.15)"},
                    {"range": [zconfig["max_flow_lpm"], zconfig["max_flow_lpm"] * 1.3], "color": "rgba(255, 23, 68, 0.3)"}
                ],
                "threshold": {
                    "line": {"color": "#FF1744", "width": 4},
                    "thickness": 0.8,
                    "value": zconfig["max_flow_lpm"]
                }
            }
        ))
        fig_flow.update_layout(**layout_defaults, height=260, margin=dict(l=20, r=20, t=30, b=20))
        st.plotly_chart(fig_flow, use_container_width=True)

    with col_gauge2:
        # Pressure Gauge
        fig_pressure = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=selected_zone["current_pressure_bar"],
            delta={"reference": zconfig["nominal_pressure_bar"], "valueformat": ".2f", "suffix": " Bar"},
            number={"suffix": " Bar", "font": {"color": "#FFFFFF", "size": 28}},
            title={"text": "<b>Pipeline Pressure</b>", "font": {"color": "#80DEEA", "size": 16}},
            gauge={
                "axis": {"range": [0, 6.0], "tickcolor": "#80DEEA"},
                "bar": {"color": "#00FFC2" if selected_zone["current_pressure_bar"] >= 2.5 else "#FF1744"},
                "bgcolor": "#0D1B3E",
                "borderwidth": 1,
                "bordercolor": "#1A2E66",
                "steps": [
                    {"range": [0, 2.0], "color": "rgba(255, 23, 68, 0.35)"},      # Danger low
                    {"range": [2.0, 2.5], "color": "rgba(255, 214, 0, 0.25)"},   # Warning low
                    {"range": [2.5, 4.5], "color": "rgba(0, 230, 118, 0.15)"},   # Optimal
                    {"range": [4.5, 6.0], "color": "rgba(255, 23, 68, 0.35)"}    # Danger high (hammer)
                ],
                "threshold": {
                    "line": {"color": "#FFD600", "width": 3},
                    "thickness": 0.8,
                    "value": zconfig["nominal_pressure_bar"]
                }
            }
        ))
        fig_pressure.update_layout(**layout_defaults, height=260, margin=dict(l=20, r=20, t=30, b=20))
        st.plotly_chart(fig_pressure, use_container_width=True)

    with col_status:
        # Diagnostic sidebar card
        z_status = selected_zone["status"]
        status_color = "#FF1744" if z_status == "CRITICAL" else ("#FFD600" if z_status == "WARNING" else "#00E676")
        st.markdown(f"""
        <div style="background: #0D1B3E; border: 1px solid {status_color}; border-radius: 12px; padding: 18px; height: 260px; display: flex; flex-direction: column; justify-content: space-between;">
            <div>
                <div style="font-size: 0.75rem; color: #80DEEA; text-transform: uppercase;">Zone Diagnostic</div>
                <div style="font-size: 1.25rem; font-weight: 700; color: #FFFFFF; margin-top: 2px;">{selected_zone['short_name']}</div>
                <div style="color: {status_color}; font-weight: 700; font-size: 1.05rem; margin-top: 8px;">
                    ● {z_status}
                </div>
            </div>
            <div style="font-size: 0.82rem; color: #B0BEC5;">
                <div><b>Nominal Flow:</b> {zconfig['base_flow_lpm']} L/min</div>
                <div><b>Nominal Pressure:</b> {zconfig['nominal_pressure_bar']} Bar</div>
                <div><b>Floors Served:</b> {zconfig['floors']}</div>
                <div><b>Valve:</b> {selected_zone.get('valve_status', 'OPEN')} ({selected_zone.get('valve_position', 100)}%)</div>
            </div>
            <div style="font-size: 0.72rem; color: #78909C;">
                Updated: {selected_zone.get('last_updated', 'Active')[:19]}
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)

    # Zone Historical Telemetry Trend
    st.markdown(f"### 📈 24-Hour Telemetry Trajectory: {selected_zone['short_name']}")
    hourly = get_hourly_consumption_data(limit_hours=24)
    zone_hourly = [h for h in hourly if h["zone_id"] == selected_zone_id]

    if zone_hourly:
        times = [h["timestamp"] for h in zone_hourly]
        flows = [h["flow_rate_lpm"] for h in zone_hourly]

        fig_trend = go.Figure()
        fig_trend.add_trace(go.Scatter(
            x=times,
            y=flows,
            mode="lines+markers",
            name="Flow Rate (L/min)",
            line=dict(color="#00E5FF", width=2.5),
            marker=dict(size=5, color="#00FFC2")
        ))
        fig_trend.add_hline(
            y=zconfig["base_flow_lpm"],
            line_dash="dot",
            line_color="#00E676",
            annotation_text=f"Base Nominal ({zconfig['base_flow_lpm']} L/min)"
        )
        fig_trend.add_hline(
            y=zconfig["max_flow_lpm"],
            line_dash="dash",
            line_color="#FF1744",
            annotation_text=f"Critical Threshold ({zconfig['max_flow_lpm']} L/min)"
        )

        fig_trend.update_layout(
            **layout_defaults,
            height=320,
            xaxis_title="Time",
            yaxis_title="Flow (L/min)",
            hovermode="x"
        )
        st.plotly_chart(fig_trend, use_container_width=True)
    else:
        st.info("Awaiting live stream buffers...")

    # Multi-Zone Telemetry Comparison Table
    st.markdown("### 📋 Full Campus Hydraulic Matrix")
    matrix_data = []
    for z in zones:
        flow_pct = (z["current_flow_lpm"] / z["base_flow_lpm"]) * 100.0 if z["base_flow_lpm"] > 0 else 0
        p_delta = z["current_pressure_bar"] - z["nominal_pressure_bar"]
        matrix_data.append({
            "Zone": z["short_name"],
            "Category": z["category"],
            "Current Flow (L/min)": f"{z['current_flow_lpm']:.1f}",
            "Nominal Flow": f"{z['base_flow_lpm']:.1f}",
            "Flow Capacity (%)": f"{flow_pct:.0f}%",
            "Pressure (Bar)": f"{z['current_pressure_bar']:.2f}",
            "Nominal Pressure": f"{z['nominal_pressure_bar']:.2f}",
            "Pressure Δ": f"{p_delta:+.2f} Bar",
            "Valve Status": f"{z.get('valve_status', 'OPEN')} ({z.get('valve_position', 100)}%)",
            "Condition": z["status"]
        })
    st.dataframe(matrix_data, use_container_width=True, hide_index=True)

