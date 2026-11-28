"""
AQUAGUARD X - Automatic Valve Management Page
Motorized actuator telemetry, safety authorization checks, emergency master shutdown,
and operational audit logging.
"""

import streamlit as st
from datetime import datetime
import config
from backend.database import get_connection, log_audit
from sensors.mqtt_client import mqtt_gateway

def render():
    st.markdown("""
    <div style="margin-bottom: 16px;">
        <h1 style="color: #00E5FF; font-size: 1.85rem; margin: 0;">Motorized Valve & Actuator Management</h1>
        <p style="color: #80DEEA; font-size: 0.9rem; margin: 0;">Edge Actuation Controls, Safety Authorization Envelopes & Rapid Zone Isolation</p>
    </div>
    """, unsafe_allow_html=True)

    # Master Emergency Campus Shutdown Card
    st.markdown("""
    <div style="background: rgba(183, 28, 28, 0.25); border: 2px solid #FF1744; border-radius: 12px; padding: 18px 22px; margin-bottom: 24px;">
        <div style="display: flex; justify-content: space-between; align-items: center;">
            <div>
                <div style="color: #FF5252; font-weight: 800; font-size: 1.15rem; letter-spacing: 0.5px;">
                    🚨 EMERGENCY CAMPUS MASTER ISOLATION
                </div>
                <div style="color: #FFCDD2; font-size: 0.85rem; margin-top: 4px;">
                    Overrides all 7 zone lines and closes primary manifold VALVE-MASTER immediately in case of severe campus-wide rupture.
                </div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    col_em1, col_em2 = st.columns([1, 1])
    with col_em1:
        auth_master = st.checkbox("Confirm Authorization: Emergency Campus Master Cutoff", key="auth_master")
    with col_em2:
        if st.button("⛔ ACTUATE EMERGENCY MASTER SHUT-OFF", disabled=not auth_master, use_container_width=True):
            _emergency_master_shutoff()
            st.error("EMERGENCY SHUT-OFF EXECUTED. All valves isolated.")
            st.rerun()

    st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

    # Fetch All Valves from Database
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM valves ORDER BY valve_id ASC")
    valves = [dict(r) for r in cursor.fetchall()]
    conn.close()

    st.markdown("### 🎛️ Motorized Isolation Valve Grid")

    for v in valves:
        vid = v["valve_id"]
        zid = v["zone_id"]
        v_status = v["status"]
        v_pos = v["position_pct"]
        v_mode = v["mode"]

        status_col = "#00E676" if v_status == "OPEN" else ("#FF1744" if v_status == "CLOSED" else "#FFD600")

        with st.container():
            st.markdown(f"""
            <div style="background: #0D1B3E; border: 1px solid #1A2E66; border-radius: 10px; padding: 16px 20px; margin-bottom: 14px;">
                <div style="display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #16284F; padding-bottom: 8px; margin-bottom: 10px;">
                    <div>
                        <span style="font-weight: 700; color: #FFFFFF; font-size: 1.05rem;">{v['name']}</span>
                        <span style="background: rgba(0, 229, 255, 0.1); color: #00E5FF; font-size: 0.75rem; padding: 2px 8px; border-radius: 4px; margin-left: 10px;">
                            ID: {vid} &bull; Zone: {zid}
                        </span>
                    </div>
                    <div>
                        <span style="color: {status_col}; font-weight: 700; font-size: 0.95rem;">
                            ● {v_status} ({v_pos}%)
                        </span>
                        <span style="background: #162B55; color: #80DEEA; font-size: 0.75rem; padding: 2px 6px; border-radius: 4px; margin-left: 8px;">
                            Mode: {v_mode}
                        </span>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            c_ctrl1, c_ctrl2, c_ctrl3, c_ctrl4 = st.columns([2, 1, 1, 1])
            with c_ctrl1:
                new_pos = st.slider(f"Position % for {vid}", 0, 100, int(v_pos), step=5, key=f"sld_{vid}")
            with c_ctrl2:
                if st.button(f"💧 Full Open (100%)", key=f"op_{vid}", use_container_width=True):
                    _set_valve_state(vid, "OPEN", 100)
                    st.rerun()
            with c_ctrl3:
                if st.button(f"⛔ Full Close (0%)", key=f"cl_{vid}", use_container_width=True):
                    _set_valve_state(vid, "CLOSED", 0)
                    st.rerun()
            with c_ctrl4:
                if st.button(f"⚙️ Apply {new_pos}%", key=f"th_{vid}", use_container_width=True):
                    action = "CLOSED" if new_pos == 0 else ("OPEN" if new_pos == 100 else "THROTTLED")
                    _set_valve_state(vid, action, new_pos)
                    st.rerun()

            st.caption(f"Last operated: {v.get('last_operated', 'System Init')} by {v.get('operated_by', 'Operator')}")
            st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)

    # Valve Audit Log
    st.markdown("### 📜 Operation Audit Log")
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM audit_logs WHERE action IN ('VALVE_CONTROL', 'VALVE_TOGGLE', 'EMERGENCY_SHUTOFF') ORDER BY id DESC LIMIT 15")
    logs = [dict(r) for r in cursor.fetchall()]
    conn.close()

    if logs:
        st.dataframe(logs, use_container_width=True, hide_index=True)
    else:
        st.info("No valve control operations logged in this session.")

def _set_valve_state(valve_id: str, action: str, position_pct: int):
    user = st.session_state.get("user", {}).get("username", "Operator")
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    UPDATE valves
    SET status = ?, position_pct = ?, last_operated = ?, operated_by = ?
    WHERE valve_id = ?
    """, (action, position_pct, now_str, user, valve_id))
    conn.commit()
    conn.close()
    mqtt_gateway.publish_valve_command(valve_id, action, position_pct)
    log_audit(user, "VALVE_CONTROL", f"Actuated {valve_id} to {action} ({position_pct}%)")

def _emergency_master_shutoff():
    user = st.session_state.get("user", {}).get("username", "Admin")
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    UPDATE valves
    SET status = 'CLOSED', position_pct = 0, last_operated = ?, operated_by = ?
    """, (now_str, f"EMERGENCY_{user}"))
    conn.commit()
    conn.close()
    for v_id in ["VALVE-MASTER"] + [z["valve_id"] for z in config.ZONES.values()]:
        mqtt_gateway.publish_valve_command(v_id, "CLOSE", 0)
    log_audit(user, "EMERGENCY_SHUTOFF", "Initiated complete campus emergency master shutdown.")

