"""
AQUAGUARD X - Main Industrial IoT Dashboard
Displays core operational KPIs, multi-horizon consumption analytics,
incident history, and live zone status overviews.
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
from backend.analytics import (
    get_kpi_summary,
    get_hourly_consumption_data,
    get_daily_consumption_data,
    get_weekly_consumption_data,
    get_monthly_consumption_data,
    get_zone_status_table,
    get_leakage_history
)
from utils.ui_components import render_metric_card, get_plotly_layout_defaults
import config

def render():
    kpis = get_kpi_summary()
    loss = kpis["loss_metrics"]

    # Header with live timestamp and emergency badge if critical
    col_head_left, col_head_right = st.columns([3, 1])
    with col_head_left:
        st.markdown(f"""
        <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 8px;">
            <h1 style="color: #00E5FF; font-size: 1.85rem; margin: 0;">Central Campus Water Operations</h1>
            <span class="pulse-badge {'pulse-critical' if kpis['critical_zones_count'] > 0 else ('pulse-warning' if kpis['warning_zones_count'] > 0 else 'pulse-normal')}">
                {'🔴 CRITICAL LEAK ACTIVE' if kpis['critical_zones_count'] > 0 else ('🟡 HYDRAULIC WARNING' if kpis['warning_zones_count'] > 0 else '🟢 ALL SYSTEMS OPTIMAL')}
            </span>
        </div>
        <p style="color: #80DEEA; font-size: 0.9rem; margin: 0;">Facility: {config.ORGANIZATION} &bull; Real-Time IoT Ingestion Gateway</p>
        """, unsafe_allow_html=True)
    with col_head_right:
        st.markdown(f"""
        <div style="text-align: right; background: #0D1A38; border: 1px solid #162B55; border-radius: 8px; padding: 6px 12px;">
            <div style="font-size: 0.72rem; color: #80DEEA;">LAST REFRESH</div>
            <div style="font-size: 0.95rem; font-weight: 700; color: #00FFC2;">{datetime.now().strftime('%H:%M:%S')}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)

    # 8 Main KPI Cards (Rows of 4)
    r1_c1, r1_c2, r1_c3, r1_c4 = st.columns(4)
    with r1_c1:
        render_metric_card(
            title="Total Water Consumption",
            value=f"{kpis['total_consumption_m3']:.1f}",
            unit="m³",
            subtext=f"{kpis['total_consumption_l']:,.0f} Liters cumulative",
            icon="💧"
        )
    with r1_c2:
        render_metric_card(
            title="Current Water Flow Rate",
            value=f"{kpis['current_flow_rate_lpm']:.1f}",
            unit="L/min",
            subtext="Nominal baseline ~510 L/min",
            status="critical" if kpis['current_flow_rate_lpm'] > 600 else "normal",
            icon="🌊"
        )
    with r1_c3:
        render_metric_card(
            title="Total Leakage Incidents",
            value=f"{kpis['total_leakage_incidents']}",
            unit="events",
            subtext=f"{kpis['active_alerts']} currently unresolved",
            status="critical" if kpis['active_alerts'] > 0 else "normal",
            icon="⚠️"
        )
    with r1_c4:
        render_metric_card(
            title="Estimated Water Wastage",
            value=f"{kpis['total_water_wastage_l']:,.0f}",
            unit="L",
            subtext=f"Active Loss: {kpis['active_loss_lpm']} L/min (₹{loss['current_financial_loss_inr']:.1f})",
            status="critical" if kpis['active_loss_lpm'] > 0 else "normal",
            icon="🚨"
        )

    st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)

    r2_c1, r2_c2, r2_c3, r2_c4 = st.columns(4)
    with r2_c1:
        render_metric_card(
            title="Active Pipeline Zones",
            value=f"{kpis['active_pipeline_zones']}",
            unit="zones",
            subtext="100% telemetry coverage",
            icon="🏢"
        )
    with r2_c2:
        render_metric_card(
            title="System Health Index",
            value=f"{kpis['system_health_pct']:.1f}",
            unit="%",
            subtext=f"{kpis['sensor_online_pct']}% sensors reporting",
            status="critical" if kpis['system_health_pct'] < 70 else ("warning" if kpis['system_health_pct'] < 88 else "normal"),
            icon="🛡️"
        )
    with r2_c3:
        render_metric_card(
            title="Water Saved by AI Cutoff",
            value=f"{kpis['water_saved_l']:,.0f}",
            unit="L",
            subtext=f"Conserved ₹{loss['potential_cost_saved_inr']:,.0f} in supply costs",
            icon="🌱"
        )
    with r2_c4:
        render_metric_card(
            title="Active Platform Alerts",
            value=f"{kpis['active_alerts']}",
            unit="alerts",
            subtext=f"{kpis['critical_zones_count']} Critical &bull; {kpis['warning_zones_count']} Warning",
            status="critical" if kpis['critical_zones_count'] > 0 else ("warning" if kpis['warning_zones_count'] > 0 else "normal"),
            icon="🔔"
        )

    st.markdown("<div style='height: 18px;'></div>", unsafe_allow_html=True)

    # Interactive Charts Tabs
    st.markdown("### 📈 Consumption & Leakage History Analytics")
    tab_hourly, tab_daily, tab_weekly, tab_monthly, tab_timeline = st.tabs([
        "⏱️ Hourly Consumption",
        "📅 Daily Consumption",
        "📊 Weekly Usage",
        "📆 Monthly Trends",
        "🚨 Leakage History Timeline"
    ])

    layout_defaults = get_plotly_layout_defaults()

    with tab_hourly:
        hourly_data = get_hourly_consumption_data(limit_hours=24)
        if hourly_data:
            # Group by zone for multi-line chart
            zone_time_series = {}
            for item in hourly_data:
                zid = item["zone_id"]
                if zid not in zone_time_series:
                    zone_time_series[zid] = {"times": [], "flows": []}
                zone_time_series[zid]["times"].append(item["timestamp"])
                zone_time_series[zid]["flows"].append(item["flow_rate_lpm"])

            fig_hourly = go.Figure()
            colors_palette = ["#00E5FF", "#00FFC2", "#2979FF", "#FFD600", "#FF1744", "#E040FB", "#76FF03"]
            for idx, (zid, tdata) in enumerate(zone_time_series.items()):
                zname = config.ZONES.get(zid, {}).get("short_name", zid)
                fig_hourly.add_trace(go.Scatter(
                    x=tdata["times"],
                    y=tdata["flows"],
                    name=zname,
                    mode="lines+markers",
                    line=dict(color=colors_palette[idx % len(colors_palette)], width=2.2),
                    marker=dict(size=4)
                ))

            fig_hourly.update_layout(
                **layout_defaults,
                title="Hourly Water Flow Rates Across Campus Zones (L/min)",
                height=380,
                xaxis_title="Timestamp",
                yaxis_title="Flow Rate (L/min)",
                hovermode="x unified"
            )
            st.plotly_chart(fig_hourly, use_container_width=True)
        else:
            st.info("No hourly telemetry points available.")

    with tab_daily:
        daily_data = get_daily_consumption_data()
        if daily_data:
            days = sorted(list(set(d["day"] for d in daily_data)))
            day_totals = {}
            for d in daily_data:
                day = d["day"]
                day_totals[day] = day_totals.get(day, 0.0) + (d["day_total_l"] / 1000.0)

            fig_daily = go.Figure(data=[
                go.Bar(
                    x=list(day_totals.keys()),
                    y=list(day_totals.values()),
                    marker=dict(
                        color=list(day_totals.values()),
                        colorscale=[[0, "#0052D4"], [0.5, "#4364F7"], [1, "#00E5FF"]],
                        line=dict(color="#00E5FF", width=1.5)
                    ),
                    text=[f"{v:.1f} m³" for v in day_totals.values()],
                    textposition="auto"
                )
            ])
            fig_daily.update_layout(
                **layout_defaults,
                title="Daily Total Water Consumption (m³)",
                height=380,
                xaxis_title="Date",
                yaxis_title="Consumption (m³)"
            )
            st.plotly_chart(fig_daily, use_container_width=True)
        else:
            st.info("No daily aggregates recorded yet.")

    with tab_weekly:
        weekly_data = get_weekly_consumption_data()
        if weekly_data:
            weeks = sorted(list(set(w["week"] for w in weekly_data)))
            fig_weekly = go.Figure()
            
            # Distinct zone bars
            zone_names = sorted(list(set(w["zone_name"] for w in weekly_data)))
            colors_list = ["#00E5FF", "#00FFC2", "#2979FF", "#FFD600", "#FF5252", "#E040FB", "#00E676"]
            
            for idx, zname in enumerate(zone_names):
                z_vals = [next((item["consumption_m3"] for item in weekly_data if item["week"] == wk and item["zone_name"] == zname), 0) for wk in weeks]
                fig_weekly.add_trace(go.Bar(
                    x=weeks,
                    y=z_vals,
                    name=zname,
                    marker_color=colors_list[idx % len(colors_list)]
                ))

            fig_weekly.update_layout(
                **layout_defaults,
                barmode="stack",
                title="Weekly Campus Water Usage Breakdown by Building (m³)",
                height=380,
                xaxis_title="Time Horizon",
                yaxis_title="Volume Consumed (m³)"
            )
            st.plotly_chart(fig_weekly, use_container_width=True)

    with tab_monthly:
        monthly_data = get_monthly_consumption_data()
        if monthly_data:
            months = [m["month"] for m in monthly_data]
            vols = [m["consumption_m3"] for m in monthly_data]
            costs = [m["cost_inr"] for m in monthly_data]

            fig_monthly = go.Figure()
            fig_monthly.add_trace(go.Scatter(
                x=months,
                y=vols,
                mode="lines+markers",
                name="Volume (m³)",
                line=dict(color="#00E5FF", width=3),
                fill="tozeroy",
                fillcolor="rgba(0, 229, 255, 0.12)"
            ))

            fig_monthly.update_layout(
                **layout_defaults,
                title="Monthly Campus Consumption Trend (m³)",
                height=380,
                xaxis_title="Month",
                yaxis_title="Water Usage (m³)"
            )
            st.plotly_chart(fig_monthly, use_container_width=True)

    with tab_timeline:
        history = get_leakage_history()
        if history:
            times = [h["timestamp"] for h in history]
            scores = [h["anomaly_score"] for h in history]
            zones = [h["short_name"] for h in history]
            severities = [h["severity"] for h in history]
            color_map = {"CRITICAL": "#FF1744", "WARNING": "#FFD600", "NORMAL": "#00E676"}
            colors = [color_map.get(s, "#00E5FF") for s in severities]

            fig_timeline = go.Figure(data=[
                go.Scatter(
                    x=times,
                    y=scores,
                    mode="markers+text",
                    marker=dict(
                        size=[max(12, s * 24) for s in scores],
                        color=colors,
                        showscale=False,
                        line=dict(width=1.5, color="#FFFFFF")
                    ),
                    text=zones,
                    textposition="top center",
                    hovertext=[f"{z} - {s} (Score: {sc:.2f})<br>{h.get('incident_type','')}" for z, s, sc, h in zip(zones, severities, scores, history)]
                )
            ])
            fig_timeline.add_hline(y=0.85, line_dash="dash", line_color="#FF1744", annotation_text="Critical Rupture Threshold (0.85)")
            fig_timeline.add_hline(y=0.65, line_dash="dash", line_color="#FFD600", annotation_text="Warning Anomaly Threshold (0.65)")

            fig_timeline.update_layout(
                **layout_defaults,
                title="AI Leakage Incident Timeline & Severity Distribution",
                height=380,
                xaxis_title="Incident Detection Time",
                yaxis_title="AI Anomaly Index (0.0 to 1.0)",
                yaxis=dict(range=[0.0, 1.05])
            )
            st.plotly_chart(fig_timeline, use_container_width=True)
        else:
            st.info("No recorded leakage incidents.")

    st.markdown("<div style='height: 18px;'></div>", unsafe_allow_html=True)

    # Live Zone Overview Grid
    st.markdown("### 🏢 University Zone Hydraulic Status Overview")
    zones = get_zone_status_table()
    
    zone_cols = st.columns(4)
    for idx, z in enumerate(zones):
        with zone_cols[idx % 4]:
            z_status = z["status"]
            badge_class = "pulse-critical" if z_status == "CRITICAL" else ("pulse-warning" if z_status == "WARNING" else "pulse-normal")
            border_color = "#FF1744" if z_status == "CRITICAL" else ("#FFD600" if z_status == "WARNING" else "#1A2E66")
            
            st.markdown(f"""
            <div style="background: #0D1A38; border: 1px solid {border_color}; border-radius: 10px; padding: 14px; margin-bottom: 12px; box-shadow: 0 4px 15px rgba(0,0,0,0.3);">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
                    <div style="font-weight: 700; color: #FFFFFF; font-size: 0.95rem;">{z['short_name']}</div>
                    <span class="pulse-badge {badge_class}">{z_status}</span>
                </div>
                <div style="display: flex; justify-content: space-between; margin-bottom: 4px;">
                    <span style="color: #80DEEA; font-size: 0.8rem;">Flow:</span>
                    <span style="color: #00E5FF; font-weight: 600; font-size: 0.88rem;">{z['current_flow_lpm']:.1f} L/min</span>
                </div>
                <div style="display: flex; justify-content: space-between; margin-bottom: 4px;">
                    <span style="color: #80DEEA; font-size: 0.8rem;">Pressure:</span>
                    <span style="color: #00FFC2; font-weight: 600; font-size: 0.88rem;">{z['current_pressure_bar']:.2f} Bar</span>
                </div>
                <div style="display: flex; justify-content: space-between;">
                    <span style="color: #80DEEA; font-size: 0.8rem;">Valve:</span>
                    <span style="color: {'#FF5252' if z.get('valve_status')=='CLOSED' else '#00E676'}; font-weight: 600; font-size: 0.85rem;">
                        {z.get('valve_status', 'OPEN')} ({z.get('valve_position', 100)}%)
                    </span>
                </div>
            </div>
            """, unsafe_allow_html=True)

