"""
AQUAGUARD X - Zone Management Page
Campus-wide zone breakdown: Block A, Block B, Block C, Library, Laboratories, Hostels, Canteen.
Displays water flow, pressure, valve status, and abnormal condition alerts.
"""

import streamlit as st
import config
from backend.analytics import get_zone_status_table
from backend.database import get_connection, log_audit
from sensors.mqtt_client import mqtt_gateway

def render():
    st.markdown("""
    <div style="margin-bottom: 16px;">
        <h1 style="color: #00E5FF; font-size: 1.85rem; margin: 0;">Campus Smart Zone Management</h1>
        <p style="color: #80DEEA; font-size: 0.9rem; margin: 0;">Comprehensive Hydraulic Monitoring across Academic, Research, Residential & Auxiliary Sectors</p>
    </div>
    """, unsafe_allow_html=True)

    zones = get_zone_status_table()

    # Filter by category
    categories = ["All Sectors", "Academic", "Residential", "High-Precision Research", "Study & Common", "Commercial Services"]
    selected_cat = st.radio("Filter Sectors:", categories, horizontal=True)

    filtered_zones = zones if selected_cat == "All Sectors" else [z for z in zones if z["category"] == selected_cat]

    for z in filtered_zones:
        zid = z["zone_id"]
        zcfg = config.ZONES.get(zid, {})
        status = z["status"]
        
        border_col = "#FF1744" if status == "CRITICAL" else ("#FFD600" if status == "WARNING" else "#1A2E66")
        badge_bg = "rgba(255, 23, 68, 0.2)" if status == "CRITICAL" else ("rgba(255, 214, 0, 0.2)" if status == "WARNING" else "rgba(0, 230, 118, 0.15)")
        badge_text = "#FF5252" if status == "CRITICAL" else ("#FFD600" if status == "WARNING" else "#00E676")

        with st.container():
            st.markdown(f"""
            <div style="background: #0D1B3E; border: 1px solid {border_col}; border-radius: 12px; padding: 18px 24px; margin-bottom: 16px; box-shadow: 0 4px 18px rgba(0,0,0,0.35);">
                <div style="display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #16284F; padding-bottom: 10px; margin-bottom: 12px;">
                    <div>
                        <span style="font-size: 1.25rem; font-weight: 700; color: #FFFFFF;">{z['name']}</span>
                        <span style="background: rgba(0, 229, 255, 0.1); color: #80DEEA; font-size: 0.78rem; padding: 3px 8px; border-radius: 4px; margin-left: 10px;">
                            {z['category']} &bull; {zcfg.get('floors', 3)} Floors
                        </span>
                    </div>
                    <div>
                        <span style="background: {badge_bg}; color: {badge_text}; font-weight: 700; font-size: 0.85rem; padding: 4px 12px; border-radius: 20px; border: 1px solid {badge_text};">
                            ● {status}
                        </span>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            col1, col2, col3, col4, col5 = st.columns([1.2, 1.2, 1.2, 1.2, 1.4])
            with col1:
                st.metric("Flow Rate", f"{z['current_flow_lpm']:.1f} L/m", f"Nom: {z['base_flow_lpm']} L/m")
            with col2:
                st.metric("Pressure", f"{z['current_pressure_bar']:.2f} Bar", f"Nom: {z['nominal_pressure_bar']} Bar")
            with col3:
                flow_load = (z['current_flow_lpm'] / z['base_flow_lpm']) * 100.0 if z['base_flow_lpm'] > 0 else 0
                st.metric("Hydraulic Load", f"{flow_load:.0f}%")
            with col4:
                st.metric("Valve Status", f"{z.get('valve_status', 'OPEN')} ({z.get('valve_position', 100)}%)")
            with col5:
                v_state = z.get('valve_status', 'OPEN')
                valve_id = zcfg.get('valve_id', f"VALVE-{zid}")
                
                if v_state == "OPEN":
                    if st.button(f"⛔ Cut Off {z['short_name']}", key=f"btn_close_{zid}", use_container_width=True):
                        _toggle_zone_valve(valve_id, "CLOSE", 0)
                        st.rerun()
                else:
                    if st.button(f"💧 Restore {z['short_name']}", key=f"btn_open_{zid}", use_container_width=True):
                        _toggle_zone_valve(valve_id, "OPEN", 100)
                        st.rerun()

            st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

def _toggle_zone_valve(valve_id: str, action: str, position_pct: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    UPDATE valves
    SET status = ?, position_pct = ?, last_operated = datetime('now'), operated_by = 'ZoneManager'
    WHERE valve_id = ?
    """, (action, position_pct, valve_id))
    conn.commit()
    conn.close()
    mqtt_gateway.publish_valve_command(valve_id, action, position_pct)
    log_audit("ZoneManager", "VALVE_TOGGLE", f"Valve {valve_id} actuated to {action} ({position_pct}%)")

