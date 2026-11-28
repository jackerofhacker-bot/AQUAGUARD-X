"""
AQUAGUARD X - Report Generation Page
Generates downloadable executive PDF audits with water metrics, AI root-cause analysis,
and CSV exports of raw sensor feeds and incident logs.
"""

import streamlit as st
from datetime import datetime
import config
from utils.pdf_generator import generate_pdf_report, generate_csv_telemetry
from backend.analytics import get_kpi_summary, get_leakage_history
import csv
import io

def render():
    st.markdown("""
    <div style="margin-bottom: 16px;">
        <h1 style="color: #00E5FF; font-size: 1.85rem; margin: 0;">Executive Water Reports & Data Export</h1>
        <p style="color: #80DEEA; font-size: 0.9rem; margin: 0;">Automated PDF Compliance Audits, Anomaly Logs & High-Frequency CSV Streams</p>
    </div>
    """, unsafe_allow_html=True)

    kpis = get_kpi_summary()
    loss = kpis["loss_metrics"]

    tab_pdf, tab_csv = st.tabs(["📄 Generate Official PDF Audit", "📊 Export Raw Datasets (CSV)"])

    with tab_pdf:
        st.markdown("##### Campus Water Audit PDF Generator")
        st.caption("Generates a publication-grade PDF containing executive KPIs, zone audits, AI anomaly explanations, and conservation plans.")

        c_rep1, c_rep2 = st.columns([2, 1])
        with c_rep1:
            report_title = st.text_input("Report Title", value="University Campus Water Audit & Leakage Assessment")
            author_name = st.text_input("Lead Author / Facility Officer", value="Chief Water & Facilities Engineer")
        with c_rep2:
            st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
            include_ai = st.checkbox("Include AI Anomaly Diagnostic Log", value=True)
            include_recs = st.checkbox("Include Conservation Action Plan", value=True)

        st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

        # Generate PDF Bytes
        pdf_bytes = generate_pdf_report(custom_title=report_title)

        st.download_button(
            label="📥 Download Official Executive PDF Report",
            data=pdf_bytes,
            file_name=f"AquaGuard_X_Audit_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
            mime="application/pdf",
            use_container_width=True
        )

        st.markdown("""
        <div style="background: #0D1A38; border: 1px solid #162B55; border-radius: 8px; padding: 14px 18px; margin-top: 14px;">
            <div style="font-size: 0.82rem; color: #80DEEA; font-weight: 600;">INCLUDED IN THIS REPORT:</div>
            <ul style="font-size: 0.85rem; color: #E0F7FA; margin: 6px 0 0 16px; padding: 0;">
                <li>Executive KPI Scorecard & Water Balance</li>
                <li>Zone-by-Zone Hydraulic Audit (Flow, Pressure, Valve Settings)</li>
                <li>AI Anomaly Engine Diagnostic Log with Root-Cause Breakdown</li>
                <li>Conservation Strategy & Automated Valve ROI Quantification</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

    with tab_csv:
        st.markdown("##### Raw Telemetry & Incident Exports")
        st.caption("Direct CSV exports suitable for external ERP, GIS mapping, or SCADA integration.")

        c_csv1, c_csv2 = st.columns(2)
        with c_csv1:
            st.markdown("###### 1. High-Frequency Telemetry Dataset")
            telemetry_csv = generate_csv_telemetry()
            st.download_button(
                label="📥 Export Telemetry History (CSV)",
                data=telemetry_csv,
                file_name=f"aquaguard_telemetry_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv",
                use_container_width=True
            )
            st.caption(f"Includes up to 1,000 historical intervals across all 7 zones.")

        with c_csv2:
            st.markdown("###### 2. Incident & Anomaly History")
            # Build incident CSV
            inc_buffer = io.StringIO()
            inc_writer = csv.writer(inc_buffer)
            incidents = get_leakage_history()
            inc_writer.writerow(["ID", "Timestamp", "Zone", "Incident Type", "Severity", "Flow Loss (L/min)", "Total Lost (L)", "Cost (INR)", "Anomaly Score", "Status", "Diagnosis"])
            for i in incidents:
                inc_writer.writerow([
                    i["id"], i["timestamp"], i["short_name"], i["incident_type"], i["severity"],
                    i["flow_loss_rate_lpm"], i["total_water_lost_l"], i["estimated_financial_loss"],
                    i["anomaly_score"], i["status"], i["explanation"]
                ])
            inc_csv = inc_buffer.getvalue()

            st.download_button(
                label="📥 Export Incident Log (CSV)",
                data=inc_csv,
                file_name=f"aquaguard_incidents_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv",
                use_container_width=True
            )
            st.caption(f"Includes all logged anomaly and burst records with AI explanations.")

