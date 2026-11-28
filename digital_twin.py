"""
AQUAGUARD X - Digital Twin Pipeline Visualisation Page
Interactive 2D topological network model representing the campus hydraulic distribution network,
connected pipeline branches, sensor nodes, and real-time leakage highlighting.
"""

import streamlit as st
import plotly.graph_objects as go
from datetime import datetime
import config
from backend.analytics import get_zone_status_table
from backend.detection import get_active_incidents
from utils.ui_components import get_plotly_layout_defaults

def render():
    st.markdown("""
    <div style="margin-bottom: 16px;">
        <h1 style="color: #00E5FF; font-size: 1.85rem; margin: 0;">Campus Hydraulic Digital Twin</h1>
        <p style="color: #80DEEA; font-size: 0.9rem; margin: 0;">Topological Pipeline Network, Real-Time Pressure Gradients & Active Rupture Highlights</p>
    </div>
    """, unsafe_allow_html=True)

    zones = get_zone_status_table()
    active_incidents = get_active_incidents()
    active_leak_zones = {inc["zone_id"]: inc for inc in active_incidents}

    # Alert banner if active leak detected
    if active_leak_zones:
        leak_names = [config.ZONES.get(zid, {}).get("short_name", zid) for zid in active_leak_zones.keys()]
        st.markdown(f"""
        <div style="background: rgba(255, 23, 68, 0.15); border: 1px solid #FF1744; border-radius: 8px; padding: 12px 18px; margin-bottom: 16px; display: flex; align-items: center; justify-content: space-between;">
            <div style="display: flex; align-items: center; gap: 12px;">
                <span style="font-size: 1.4rem;">🚨</span>
                <div>
                    <span style="color: #FF5252; font-weight: 700; font-size: 1.05rem;">HYDRAULIC ANOMALY IN PROGRESS:</span>
                    <span style="color: #FFFFFF; font-weight: 600; margin-left: 6px;">{', '.join(leak_names)}</span>
                </div>
            </div>
            <div style="color: #FFD600; font-size: 0.85rem; font-weight: 600;">Affected branch highlighted in RED</div>
        </div>
        """, unsafe_allow_html=True)

    # Build Network Graph
    fig = go.Figure()

    # Master node coordinates
    master = config.MASTER_NODE
    mx, my = master["grid_x"], master["grid_y"]

    # Pipeline Edges (Connecting Master to Zones and inter-block loops)
    # Primary distribution trunks from master pump
    primary_connections = ["BLK-A", "BLK-B", "BLK-C"]
    secondary_connections = [
        ("BLK-A", "LIB"),
        ("BLK-B", "LABS"),
        ("LIB", "HOSTELS"),
        ("LABS", "CANTEEN"),
        ("CANTEEN", "HOSTELS") # Inter-campus loop
    ]

    # Draw Primary Trunks
    for zid in primary_connections:
        z = config.ZONES[zid]
        zx, zy = z["coordinates"]["grid_x"], z["coordinates"]["grid_y"]
        is_leak = zid in active_leak_zones
        line_color = "#FF1744" if is_leak else "#00E5FF"
        line_width = 5 if is_leak else 3
        
        fig.add_trace(go.Scatter(
            x=[mx, zx],
            y=[my, zy],
            mode="lines",
            line=dict(color=line_color, width=line_width),
            hoverinfo="none",
            showlegend=False
        ))

    # Draw Secondary Branches
    for src_id, dst_id in secondary_connections:
        src = config.ZONES[src_id]
        dst = config.ZONES[dst_id]
        sx, sy = src["coordinates"]["grid_x"], src["coordinates"]["grid_y"]
        dx, dy = dst["coordinates"]["grid_x"], dst["coordinates"]["grid_y"]
        
        is_leak = (src_id in active_leak_zones) or (dst_id in active_leak_zones)
        line_color = "#FF1744" if is_leak else "#1E40AF"
        line_width = 4 if is_leak else 2
        line_dash = "solid" if not is_leak else "dot"

        fig.add_trace(go.Scatter(
            x=[sx, dx],
            y=[sy, dy],
            mode="lines",
            line=dict(color=line_color, width=line_width, dash=line_dash),
            hoverinfo="none",
            showlegend=False
        ))

    # Add Pipeline Flow Direction Particles / Markers
    # Add mid-point directional markers
    for zid in config.ZONES.keys():
        z = config.ZONES[zid]
        zx, zy = z["coordinates"]["grid_x"], z["coordinates"]["grid_y"]
        is_leak = zid in active_leak_zones
        
        # Add pulsing halo if leaking
        if is_leak:
            fig.add_trace(go.Scatter(
                x=[zx],
                y=[zy],
                mode="markers",
                marker=dict(size=48, color="rgba(255, 23, 68, 0.35)", symbol="circle"),
                hoverinfo="none",
                showlegend=False
            ))

    # Add Zone Nodes
    node_x = []
    node_y = []
    node_text = []
    node_colors = []
    node_sizes = []
    node_hover = []

    # Master node
    node_x.append(mx)
    node_y.append(my)
    node_text.append("CENTRAL RESERVOIR")
    node_colors.append("#2979FF")
    node_sizes.append(28)
    node_hover.append(
        f"<b>{master['name']}</b><br>Intake Pressure: {master['nominal_pressure_bar']} Bar<br>Total Intake: {master['total_inlet_flow_lpm']} L/min"
    )

    # Campus Zone Nodes
    for z_row in zones:
        zid = z_row["zone_id"]
        zcfg = config.ZONES.get(zid, {})
        coords = zcfg.get("coordinates", {"grid_x": 0, "grid_y": 0})
        
        node_x.append(coords["grid_x"])
        node_y.append(coords["grid_y"])
        node_text.append(z_row["short_name"])
        
        status = z_row["status"]
        if status == "CRITICAL":
            col = "#FF1744"
            sz = 26
        elif status == "WARNING":
            col = "#FFD600"
            sz = 22
        else:
            col = "#00E676"
            sz = 20
        node_colors.append(col)
        node_sizes.append(sz)

        hover_info = (
            f"<b>{z_row['name']}</b> ({z_row['category']})<br>"
            f"● Status: <b>{status}</b><br>"
            f"● Current Flow: <b>{z_row['current_flow_lpm']:.1f} L/min</b> (Base: {z_row['base_flow_lpm']} L/min)<br>"
            f"● Pressure: <b>{z_row['current_pressure_bar']:.2f} Bar</b> (Nominal: {z_row['nominal_pressure_bar']} Bar)<br>"
            f"● Isolation Valve: {z_row.get('valve_status', 'OPEN')} ({z_row.get('valve_position', 100)}%)"
        )
        if zid in active_leak_zones:
            inc = active_leak_zones[zid]
            hover_info += f"<br><span style='color:red;'>⚠️ LEAK LOSS: {inc['flow_loss_rate_lpm']} L/min</span>"

        node_hover.append(hover_info)

    fig.add_trace(go.Scatter(
        x=node_x,
        y=node_y,
        mode="markers+text",
        marker=dict(
            size=node_sizes,
            color=node_colors,
            line=dict(width=2, color="#FFFFFF")
        ),
        text=node_text,
        textposition="bottom center",
        textfont=dict(color="#E0F7FA", size=11, family="Inter, sans-serif"),
        hoverinfo="text",
        hovertext=node_hover,
        name="Pipeline Nodes"
    ))

    layout = get_plotly_layout_defaults()
    fig.update_layout(
        **layout,
        height=540,
        title="Campus Pipeline Topology & Real-Time Flow Dynamics (Click node to inspect)",
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[60, 580]),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[500, -20], autorange="reversed"),
        margin=dict(l=10, r=10, t=40, b=10)
    )

    st.plotly_chart(fig, use_container_width=True)

    # Detailed Zone Inspector Section
    st.markdown("### 🔍 Zone Inspection & Localized Controls")
    sel_zone_id = st.selectbox(
        "Inspect Details for Pipeline Zone:",
        options=list(config.ZONES.keys()),
        format_func=lambda x: f"{config.ZONES[x]['name']} - [{config.ZONES[x]['category']}]"
    )

    z_info = next((z for z in zones if z["zone_id"] == sel_zone_id), zones[0])
    z_cfg = config.ZONES[sel_zone_id]

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("Zone Status", z_info["status"])
    with c2:
        st.metric("Flow Rate", f"{z_info['current_flow_lpm']:.1f} L/min", f"{z_info['current_flow_lpm'] - z_cfg['base_flow_lpm']:+.1f}")
    with c3:
        st.metric("Pressure", f"{z_info['current_pressure_bar']:.2f} Bar", f"{z_info['current_pressure_bar'] - z_cfg['nominal_pressure_bar']:+.2f}")
    with c4:
        st.metric("Isolation Valve", f"{z_info.get('valve_status', 'OPEN')} ({z_info.get('valve_position', 100)}%)")

    st.markdown(f"""
    <div style="background: #0D1A38; border: 1px solid #162B55; border-radius: 8px; padding: 12px 16px; margin-top: 10px;">
        <span style="color: #80DEEA; font-size: 0.82rem;">CONNECTED SENSOR HARDWARE:</span>
        <span style="color: #FFFFFF; font-weight: 600; margin-left: 8px;">{', '.join(z_cfg['sensors'])}</span>
        &nbsp;&bull;&nbsp;
        <span style="color: #80DEEA; font-size: 0.82rem;">SERVICED FLOORS:</span>
        <span style="color: #00FFC2; font-weight: 600; margin-left: 8px;">{z_cfg['floors']} Levels</span>
        &nbsp;&bull;&nbsp;
        <span style="color: #80DEEA; font-size: 0.82rem;">MOTORIZED ACTUATOR:</span>
        <span style="color: #00E5FF; font-weight: 600; margin-left: 8px;">{z_cfg['valve_id']}</span>
    </div>
    """, unsafe_allow_html=True)

