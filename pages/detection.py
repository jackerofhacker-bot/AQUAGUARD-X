"""
AQUAGUARD X - AI Leakage Detection Engine Page
Interactive Anomaly Detection Analyzer, Decision Boundary Visualization,
and Root-Cause Hydraulic Diagnostics.
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import numpy as np
import config
from ai.anomaly_model import anomaly_engine, HAS_SKLEARN
from backend.detection import get_all_incidents
from utils.ui_components import get_plotly_layout_defaults

def render():
    st.markdown("""
    <div style="margin-bottom: 16px;">
        <h1 style="color: #00E5FF; font-size: 1.85rem; margin: 0;">AI Anomaly & Leakage Detection Engine</h1>
        <p style="color: #80DEEA; font-size: 0.9rem; margin: 0;">Multi-Variate Isolation Forest + Hydraulic Pressure-Flow Differential Analysis</p>
    </div>
    """, unsafe_allow_html=True)

    # Engine Status Pill
    engine_name = "Scikit-Learn IsolationForest" if HAS_SKLEARN else "Built-in Isolation Forest (Liu et al. ICDM)"
    st.markdown(f"""
    <div style="background: rgba(0, 229, 255, 0.08); border: 1px solid #00E5FF; border-radius: 8px; padding: 10px 16px; margin-bottom: 20px; display: flex; justify-content: space-between; align-items: center;">
        <div>
            <span style="color: #80DEEA; font-size: 0.85rem;">ACTIVE INFERENCE ENGINE:</span>
            <span style="color: #FFFFFF; font-weight: 700; margin-left: 8px;">{engine_name}</span>
        </div>
        <div>
            <span style="color: #00FFC2; font-size: 0.82rem; font-weight: 600;">● PHYSICS-INFORMED HYDRAULIC VALIDATION ACTIVE</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    tab_eval, tab_boundary, tab_incidents = st.tabs([
        "🔬 Interactive AI Diagnostic Sandbox",
        "🗺️ Hydraulic Decision Boundary Map",
        "🚨 Logged Incident Root-Cause Analysis"
    ])

    layout_defaults = get_plotly_layout_defaults()

    with tab_eval:
        st.markdown("#### Test Any Sensor Combination in Real-Time")
        st.caption("Adjust flow rate and pressure to evaluate how the AI classifies normal state vs. suspected vs. confirmed leakage.")

        col_in1, col_in2, col_in3 = st.columns(3)
        with col_in1:
            sel_zone = st.selectbox(
                "Target Zone",
                options=list(config.ZONES.keys()),
                format_func=lambda x: config.ZONES[x]["name"],
                key="ai_eval_zone"
            )
        zconfig = config.ZONES[sel_zone]

        with col_in2:
            test_flow = st.slider(
                "Flow Rate (L/min)",
                min_value=0.0,
                max_value=float(zconfig["max_flow_lpm"] * 1.5),
                value=float(zconfig["base_flow_lpm"]),
                step=1.0,
                help=f"Nominal base is {zconfig['base_flow_lpm']} L/min"
            )

        with col_in3:
            test_pressure = st.slider(
                "Pipeline Pressure (Bar)",
                min_value=0.2,
                max_value=6.0,
                value=float(zconfig["nominal_pressure_bar"]),
                step=0.1,
                help=f"Nominal is {zconfig['nominal_pressure_bar']} Bar"
            )

        hour_sim = st.slider("Simulated Hour of Day (0-23)", 0, 23, 14, help="Tests Diurnal and Minimum Night Flow (MNF) patterns")

        # Run diagnosis
        res = anomaly_engine.evaluate_reading(sel_zone, test_flow, test_pressure, hour=hour_sim)

        st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)

        # Output Cards
        col_res1, col_res2 = st.columns([1, 2])
        with col_res1:
            score = res["anomaly_score"]
            sev = res["severity"]
            status_text = res["leak_status"]

            badge_color = "#FF1744" if sev == "CRITICAL" else ("#FFD600" if sev == "WARNING" else "#00E676")
            
            fig_gauge = go.Figure(go.Indicator(
                mode="gauge+number",
                value=score,
                number={"valueformat": ".2f", "font": {"color": "#FFFFFF", "size": 32}},
                title={"text": "<b>AI Anomaly Index</b>", "font": {"color": "#80DEEA", "size": 15}},
                gauge={
                    "axis": {"range": [0, 1.0], "tickcolor": "#80DEEA"},
                    "bar": {"color": badge_color},
                    "bgcolor": "#0D1B3E",
                    "steps": [
                        {"range": [0, 0.60], "color": "rgba(0, 230, 118, 0.2)"},
                        {"range": [0.60, 0.85], "color": "rgba(255, 214, 0, 0.25)"},
                        {"range": [0.85, 1.0], "color": "rgba(255, 23, 68, 0.35)"}
                    ],
                    "threshold": {"line": {"color": "#FF1744", "width": 3}, "thickness": 0.8, "value": 0.85}
                }
            ))
            fig_gauge.update_layout(**layout_defaults, height=220, margin=dict(l=20, r=20, t=30, b=20))
            st.plotly_chart(fig_gauge, use_container_width=True)

            st.markdown(f"""
            <div style="text-align: center; background: #0D1B3E; border: 1px solid {badge_color}; border-radius: 8px; padding: 10px; margin-top: -10px;">
                <div style="font-size: 0.75rem; color: #80DEEA;">CLASSIFICATION</div>
                <div style="font-size: 1.15rem; font-weight: 700; color: {badge_color};">{status_text}</div>
                <div style="font-size: 0.8rem; color: #B0BEC5;">Severity: <b>{sev}</b></div>
            </div>
            """, unsafe_allow_html=True)

        with col_res2:
            st.markdown(f"""
            <div style="background: #0D1B3E; border: 1px solid #1A2E66; border-radius: 12px; padding: 20px; height: 100%;">
                <div style="font-size: 0.8rem; color: #00E5FF; font-weight: 600; text-transform: uppercase;">
                    🔍 AI Inference & Root-Cause Explanation
                </div>
                <div style="font-size: 0.95rem; color: #FFFFFF; line-height: 1.5; margin: 12px 0 16px 0;">
                    {res['explanation']}
                </div>
                <div style="border-top: 1px solid #16284F; padding-top: 12px;">
                    <div style="font-size: 0.8rem; color: #00FFC2; font-weight: 600; text-transform: uppercase;">
                        🛠️ Recommended Corrective Action
                    </div>
                    <div style="font-size: 0.9rem; color: #E0F7FA; line-height: 1.4; margin-top: 6px;">
                        {res['recommendation']}
                    </div>
                </div>
                <div style="display: flex; gap: 20px; margin-top: 18px; font-size: 0.8rem; color: #80DEEA;">
                    <div>Pressure Drop: <b>{res['pressure_drop_bar']:.2f} Bar</b></div>
                    <div>Surge Ratio: <b>{res['flow_surge_pct']:+.0f}%</b></div>
                    <div>Target Valve: <b>{res['valve_id']}</b></div>
                </div>
            </div>
            """, unsafe_allow_html=True)

    with tab_boundary:
        st.markdown("#### Hydraulic Operational Space & Anomaly Envelope")
        st.caption("Visualization of Flow Rate (L/min) vs. Pipeline Pressure (Bar) showing the nominal operational envelope versus the rupture zone.")

        # Generate sample grid for visualization
        flow_vals = np.linspace(10, 220, 25)
        p_vals = np.linspace(0.8, 5.5, 25)
        grid_data = []

        for f in flow_vals:
            for p in p_vals:
                r = anomaly_engine.evaluate_reading(sel_zone, f, p, hour=12)
                grid_data.append({
                    "Flow": f,
                    "Pressure": p,
                    "AnomalyScore": r["anomaly_score"],
                    "Status": r["leak_status"]
                })

        fig_boundary = go.Figure()
        
        # Color map for scatter
        status_colors = {
            "NORMAL": "#00E676",
            "SUSPECTED LEAKAGE": "#FFD600",
            "CONFIRMED LEAKAGE": "#FF1744"
        }
        for st_name, col in status_colors.items():
            pts = [g for g in grid_data if g["Status"] == st_name]
            if pts:
                fig_boundary.add_trace(go.Scatter(
                    x=[p["Flow"] for p in pts],
                    y=[p["Pressure"] for p in pts],
                    mode="markers",
                    name=st_name,
                    marker=dict(size=7, color=col, opacity=0.7)
                ))

        # Add current test point
        fig_boundary.add_trace(go.Scatter(
            x=[test_flow],
            y=[test_pressure],
            mode="markers+text",
            name="Current Reading",
            marker=dict(size=16, color="#00E5FF", symbol="star", line=dict(color="#FFFFFF", width=2)),
            text=["Current Test Point"],
            textposition="top right"
        ))

        fig_boundary.update_layout(
            **layout_defaults,
            title=f"Isolation Boundary for {zconfig['short_name']} (Flow vs Pressure)",
            height=420,
            xaxis_title="Flow Rate (L/min)",
            yaxis_title="Pressure (Bar)"
        )
        st.plotly_chart(fig_boundary, use_container_width=True)

    with tab_incidents:
        st.markdown("#### Logged Historical Incidents & AI Explanations")
        incidents = get_all_incidents(limit=30)
        if incidents:
            for inc in incidents:
                sev = inc["severity"]
                b_color = "#FF1744" if sev == "CRITICAL" else ("#FFD600" if sev == "WARNING" else "#00E676")
                st.markdown(f"""
                <div style="background: #0D1A38; border-left: 4px solid {b_color}; border-radius: 6px; padding: 14px 18px; margin-bottom: 12px;">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <span style="font-weight: 700; color: #FFFFFF; font-size: 0.95rem;">
                            {inc['short_name']} &bull; {inc['incident_type']}
                        </span>
                        <span style="background: rgba(255,255,255,0.08); padding: 2px 8px; border-radius: 4px; font-size: 0.75rem; color: #80DEEA;">
                            {inc['timestamp']}
                        </span>
                    </div>
                    <div style="font-size: 0.88rem; color: #E0F7FA; margin: 8px 0;">
                        <b>Diagnosis:</b> {inc['explanation']}
                    </div>
                    <div style="font-size: 0.84rem; color: #00FFC2;">
                        <b>Action Taken / Recommended:</b> {inc['recommendation']}
                    </div>
                    <div style="font-size: 0.78rem; color: #90A4AE; margin-top: 6px;">
                        Anomaly Score: <b>{inc['anomaly_score']:.2f}</b> &nbsp;|&nbsp;
                        Loss Rate: <b>{inc['flow_loss_rate_lpm']} L/min</b> &nbsp;|&nbsp;
                        Estimated Water Lost: <b>{inc['total_water_lost_l']:.1f} Liters</b> &nbsp;|&nbsp;
                        Cost: <b>₹{inc['estimated_financial_loss']:.2f}</b>
                    </div>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("No recorded incidents found.")

