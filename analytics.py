"""
AQUAGUARD X - Water Loss Calculator & Economic Analytics Page
High-precision volumetric calculations, multi-horizon financial loss projections,
carbon emissions quantification, and automated valve savings ROI analysis.
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import config
from backend.analytics import get_kpi_summary, get_zone_status_table
from utils.calculations import calculate_water_wastage_metrics
from utils.ui_components import render_metric_card, get_plotly_layout_defaults

def render():
    st.markdown("""
    <div style="margin-bottom: 16px;">
        <h1 style="color: #00E5FF; font-size: 1.85rem; margin: 0;">Water Loss Calculator & Economic Analytics</h1>
        <p style="color: #80DEEA; font-size: 0.9rem; margin: 0;">Quantifying Physical Wastage, Municipal Financial Losses & Carbon Footprint</p>
    </div>
    """, unsafe_allow_html=True)

    kpis = get_kpi_summary()
    loss = kpis["loss_metrics"]

    # Notification note on data sourcing
    st.markdown("""
    <div style="background: rgba(41, 121, 255, 0.1); border: 1px solid #2979FF; border-radius: 8px; padding: 10px 16px; margin-bottom: 20px;">
        <span style="color: #80DEEA; font-size: 0.85rem;">DATA DISCLOSURE:</span>
        <span style="color: #FFFFFF; font-size: 0.85rem; margin-left: 6px;">
            Cumulative totals are aggregated from live SQLite telemetry. Projections represent calibrated mathematical estimates based on current orifice flow differential.
        </span>
    </div>
    """, unsafe_allow_html=True)

    # 4 Loss Metric Cards
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_metric_card(
            title="Active Leak Rate",
            value=f"{loss['active_loss_lpm']:.1f}",
            unit="L/min",
            subtext="Current instantaneous loss rate",
            status="critical" if loss['active_loss_lpm'] > 0 else "normal",
            icon="⏱️"
        )
    with c2:
        render_metric_card(
            title="Projected Daily Loss",
            value=f"{loss['daily_projected_loss_l']:,.0f}",
            unit="L/day",
            subtext=f"~{(loss['daily_projected_loss_l']/1000):.1f} m³ per 24 hours",
            status="critical" if loss['daily_projected_loss_l'] > 0 else "normal",
            icon="📅"
        )
    with c3:
        render_metric_card(
            title="Daily Financial Loss",
            value=f"₹{loss['daily_projected_cost_inr']:,.2f}",
            unit="INR",
            subtext=f"~${(loss['daily_projected_cost_inr']/84):.2f} USD / day",
            status="critical" if loss['daily_projected_cost_inr'] > 0 else "normal",
            icon="💸"
        )
    with c4:
        render_metric_card(
            title="Carbon Footprint Wasted",
            value=f"{loss['co2_emissions_kg']:.2f}",
            unit="kg CO₂",
            subtext=f"{loss['energy_wasted_kwh']:.2f} kWh pumping energy",
            icon="🌱"
        )

    st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

    tab_projections, tab_simulator, tab_zones = st.tabs([
        "📊 Multi-Horizon Loss Projections",
        "🧮 Interactive ROI & Savings Calculator",
        "🏢 Zone Consumption Breakdown"
    ])

    layout_defaults = get_plotly_layout_defaults()

    with tab_projections:
        st.markdown("#### Extended Water & Capital Wastage Horizon")
        st.caption("Estimated losses if current anomalies remain unaddressed without automated isolation.")

        col_proj_left, col_proj_right = st.columns([1.2, 1])
        with col_proj_left:
            horizons = ["1 Hour", "24 Hours (Daily)", "7 Days (Weekly)", "30 Days (Monthly)"]
            volumes = [
                loss["active_loss_lpm"] * 60.0,
                loss["daily_projected_loss_l"],
                loss["weekly_projected_loss_l"],
                loss["monthly_projected_loss_l"]
            ]
            costs = [
                (v / 1000.0) * config.WATER_COST_PER_KL for v in volumes
            ]

            fig_proj = go.Figure()
            fig_proj.add_trace(go.Bar(
                x=horizons,
                y=[v / 1000.0 for v in volumes],
                name="Volume Lost (m³)",
                marker_color="#00E5FF",
                text=[f"{(v/1000):.1f} m³" for v in volumes],
                textposition="auto"
            ))

            fig_proj.update_layout(
                **layout_defaults,
                height=340,
                title="Projected Cumulative Water Loss (m³)",
                xaxis_title="Time Window",
                yaxis_title="Volume Lost (m³)"
            )
            st.plotly_chart(fig_proj, use_container_width=True)

        with col_proj_right:
            st.markdown(f"""
            <div style="background: #0D1B3E; border: 1px solid #1A2E66; border-radius: 12px; padding: 20px; height: 340px; display: flex; flex-direction: column; justify-content: space-around;">
                <div style="font-size: 0.85rem; color: #80DEEA; text-transform: uppercase; font-weight: 600;">
                    Financial Impact Model
                </div>
                <div>
                    <div style="font-size: 0.82rem; color: #B0BEC5;">Estimated Daily Cost:</div>
                    <div style="font-size: 1.6rem; font-weight: 700; color: #FF5252;">₹{loss['daily_projected_cost_inr']:,.2f}</div>
                </div>
                <div>
                    <div style="font-size: 0.82rem; color: #B0BEC5;">Estimated Weekly Cost:</div>
                    <div style="font-size: 1.4rem; font-weight: 700; color: #FFD600;">₹{loss['weekly_projected_cost_inr']:,.2f}</div>
                </div>
                <div>
                    <div style="font-size: 0.82rem; color: #B0BEC5;">Estimated Monthly Cost:</div>
                    <div style="font-size: 1.4rem; font-weight: 700; color: #FFFFFF;">₹{loss['monthly_projected_cost_inr']:,.2f}</div>
                </div>
                <div style="font-size: 0.75rem; color: #78909C; border-top: 1px solid #16284F; padding-top: 8px;">
                    Tariff Basis: ₹{config.WATER_COST_PER_KL:.2f}/kL municipal commercial bulk rate.
                </div>
            </div>
            """, unsafe_allow_html=True)

    with tab_simulator:
        st.markdown("#### What-If Water Conservation ROI Calculator")
        st.caption("Compare conventional manual response latency against AquaGuard X automated valve shut-off.")

        c_sim1, c_sim2 = st.columns(2)
        with c_sim1:
            sim_leak_rate = st.slider("Simulated Pipe Leak Rate (L/min)", 10.0, 300.0, 75.0, 5.0)
            manual_latency_hr = st.slider("Conventional Manual Detection Time (Hours)", 1.0, 12.0, 4.5, 0.5)
            auto_latency_min = st.slider("AquaGuard X Automated Valve Isolation Time (Minutes)", 0.5, 5.0, 1.0, 0.5)

        manual_loss_liters = sim_leak_rate * (manual_latency_hr * 60)
        auto_loss_liters = sim_leak_rate * auto_latency_min
        saved_liters = manual_loss_liters - auto_loss_liters
        saved_cost = (saved_liters / 1000.0) * config.WATER_COST_PER_KL

        with c_sim2:
            st.markdown(f"""
            <div style="background: #0D1B3E; border: 1px solid #00FFC2; border-radius: 12px; padding: 22px; height: 100%;">
                <div style="font-size: 0.85rem; color: #00FFC2; text-transform: uppercase; font-weight: 700;">
                    Conservation Savings per Incident
                </div>
                <div style="margin: 14px 0;">
                    <div style="font-size: 0.85rem; color: #B0BEC5;">Water Conserved:</div>
                    <div style="font-size: 2.2rem; font-weight: 800; color: #00E5FF;">
                        {saved_liters:,.0f} <span style="font-size: 1.1rem; color: #80DEEA;">Liters</span>
                    </div>
                </div>
                <div style="margin: 14px 0;">
                    <div style="font-size: 0.85rem; color: #B0BEC5;">Financial Savings:</div>
                    <div style="font-size: 2.0rem; font-weight: 800; color: #00FFC2;">
                        ₹{saved_cost:,.2f} <span style="font-size: 1.0rem; color: #80DEEA;">INR</span>
                    </div>
                </div>
                <div style="font-size: 0.8rem; color: #B0BEC5; border-top: 1px solid #16284F; padding-top: 10px;">
                    <b>Efficiency Gain:</b> <b>{(saved_liters / manual_loss_liters * 100.0):.1f}% reduction</b> in wastage volume via autonomous IoT edge closure.
                </div>
            </div>
            """, unsafe_allow_html=True)

    with tab_zones:
        st.markdown("#### Current Campus Water Distribution Breakdown")
        zones = get_zone_status_table()

        z_names = [z["short_name"] for z in zones]
        z_flows = [z["current_flow_lpm"] for z in zones]

        fig_pie = go.Figure(data=[
            go.Pie(
                labels=z_names,
                values=z_flows,
                hole=0.45,
                marker=dict(colors=["#00E5FF", "#00FFC2", "#2979FF", "#FFD600", "#FF1744", "#E040FB", "#00E676"])
            )
        ])
        fig_pie.update_layout(
            **layout_defaults,
            height=360,
            title="Real-Time Flow Share by University Building"
        )
        st.plotly_chart(fig_pie, use_container_width=True)

