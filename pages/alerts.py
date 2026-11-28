"""
AQUAGUARD X - Smart Alert & Notification Centre Page
Color-coded industrial alert management (Green/Yellow/Red/Grey), incident resolution,
and operational work-order triggers.
"""

import streamlit as st
import config
from backend.detection import get_all_incidents, resolve_incident
from utils.notifications import SEVERITY_COLORS, get_recent_alerts
from backend.database import get_connection

def render():
    st.markdown("""
    <div style="margin-bottom: 16px;">
        <h1 style="color: #00E5FF; font-size: 1.85rem; margin: 0;">Smart Alert & Incident Centre</h1>
        <p style="color: #80DEEA; font-size: 0.9rem; margin: 0;">Color-Coded Priority Notifications & Automated Work-Order Generation</p>
    </div>
    """, unsafe_allow_html=True)

    all_alerts = get_recent_alerts(limit=50)

    # Calculate Counts
    critical_count = sum(1 for a in all_alerts if a["severity"] == "CRITICAL" and a["status"] == "ACTIVE")
    warning_count = sum(1 for a in all_alerts if a["severity"] == "WARNING" and a["status"] == "ACTIVE")
    resolved_count = sum(1 for a in all_alerts if a["status"] == "RESOLVED")

    # Severity Banner Cards
    b1, b2, b3, b4 = st.columns(4)
    with b1:
        st.markdown(f"""
        <div style="background: rgba(255, 23, 68, 0.15); border: 1px solid #FF1744; border-radius: 8px; padding: 12px; text-align: center;">
            <div style="font-size: 0.75rem; color: #FF8A80; font-weight: 600;">CRITICAL (RED)</div>
            <div style="font-size: 1.8rem; font-weight: 700; color: #FF1744;">{critical_count}</div>
            <div style="font-size: 0.72rem; color: #B0BEC5;">Active Rupture Alerts</div>
        </div>
        """, unsafe_allow_html=True)
    with b2:
        st.markdown(f"""
        <div style="background: rgba(255, 214, 0, 0.15); border: 1px solid #FFD600; border-radius: 8px; padding: 12px; text-align: center;">
            <div style="font-size: 0.75rem; color: #FFE57F; font-weight: 600;">WARNING (YELLOW)</div>
            <div style="font-size: 1.8rem; font-weight: 700; color: #FFD600;">{warning_count}</div>
            <div style="font-size: 0.72rem; color: #B0BEC5;">Suspected Pressure Anomalies</div>
        </div>
        """, unsafe_allow_html=True)
    with b3:
        st.markdown(f"""
        <div style="background: rgba(0, 230, 118, 0.15); border: 1px solid #00E676; border-radius: 8px; padding: 12px; text-align: center;">
            <div style="font-size: 0.75rem; color: #B9F6CA; font-weight: 600;">RESOLVED (GREEN)</div>
            <div style="font-size: 1.8rem; font-weight: 700; color: #00E676;">{resolved_count}</div>
            <div style="font-size: 0.72rem; color: #B0BEC5;">Stabilized / Neutralized</div>
        </div>
        """, unsafe_allow_html=True)
    with b4:
        st.markdown("""
        <div style="background: rgba(120, 144, 156, 0.15); border: 1px solid #78909C; border-radius: 8px; padding: 12px; text-align: center;">
            <div style="font-size: 0.75rem; color: #ECEFF1; font-weight: 600;">OFFLINE (GREY)</div>
            <div style="font-size: 1.8rem; font-weight: 700; color: #B0BEC5;">0</div>
            <div style="font-size: 0.72rem; color: #B0BEC5;">Sensor Disconnections</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

    # Filter Controls
    col_f1, col_f2 = st.columns([1, 1])
    with col_f1:
        filter_sev = st.selectbox("Filter by Severity:", ["ALL", "CRITICAL", "WARNING", "NORMAL"])
    with col_f2:
        filter_st = st.selectbox("Filter by Status:", ["ACTIVE", "ALL", "RESOLVED"])

    filtered = all_alerts
    if filter_sev != "ALL":
        filtered = [a for a in filtered if a["severity"] == filter_sev]
    if filter_st != "ALL":
        filtered = [a for a in filtered if a["status"] == filter_st]

    st.markdown(f"##### Showing {len(filtered)} Incident Records:")

    if not filtered:
        st.info("No alert notifications match the selected criteria.")
        return

    for inc in filtered:
        sev = inc["severity"]
        status = inc["status"]
        cfg_col = SEVERITY_COLORS.get(sev, SEVERITY_COLORS["NORMAL"])

        with st.container():
            st.markdown(f"""
            <div style="background: #0D1A38; border: 1px solid {cfg_col['border']}; border-radius: 10px; padding: 16px 20px; margin-bottom: 12px;">
                <div style="display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #16284F; padding-bottom: 8px; margin-bottom: 10px;">
                    <div>
                        <span style="font-size: 1.1rem; font-weight: 700; color: #FFFFFF;">
                            Incident #{inc['id']} &bull; {inc['short_name']}
                        </span>
                        <span style="background: {cfg_col['bg']}; color: {cfg_col['text']}; border: 1px solid {cfg_col['border']}; font-size: 0.75rem; font-weight: 700; padding: 2px 8px; border-radius: 4px; margin-left: 10px;">
                            {cfg_col['badge']}
                        </span>
                    </div>
                    <div>
                        <span style="color: #80DEEA; font-size: 0.8rem;">{inc['timestamp']}</span>
                        <span style="background: {'#1B5E20' if status=='RESOLVED' else '#B71C1C'}; color: #FFFFFF; font-size: 0.72rem; padding: 2px 6px; border-radius: 4px; margin-left: 6px;">
                            {status}
                        </span>
                    </div>
                </div>
                <div style="font-size: 0.9rem; color: #FFFFFF; margin-bottom: 8px;">
                    <b>AI Explanation:</b> {inc['explanation']}
                </div>
                <div style="font-size: 0.85rem; color: #00FFC2; margin-bottom: 8px;">
                    <b>Recommended Action:</b> {inc['recommendation']}
                </div>
                <div style="display: flex; gap: 20px; font-size: 0.8rem; color: #90A4AE;">
                    <div>Anomaly Score: <b>{inc['anomaly_score']:.2f}</b></div>
                    <div>Water Loss Rate: <b>{inc['flow_loss_rate_lpm']} L/min</b></div>
                    <div>Water Wasted: <b>{inc['total_water_lost_l']:.1f} L</b></div>
                    <div>Cost: <b>₹{inc['estimated_financial_loss']:.2f}</b></div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            if status == "ACTIVE":
                col_btn1, col_btn2 = st.columns([1, 4])
                with col_btn1:
                    if st.button(f"Resolve #{inc['id']}", key=f"res_{inc['id']}", use_container_width=True):
                        resolve_incident(inc["id"], resolved_by=st.session_state.get("user", {}).get("username", "Operator"))
                        st.success(f"Incident #{inc['id']} marked as resolved.")
                        st.rerun()

