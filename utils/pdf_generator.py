"""
AQUAGUARD X - Professional PDF and CSV Report Generator
Creates industrial-grade executive audit documents with water metrics,
leakage incident logs, AI root-cause analysis, and conservation benchmarks.
"""

import io
import csv
from datetime import datetime
from typing import Dict, Any, List

try:
    from reportlab.lib.pagesizes import letter
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
    from reportlab.lib.units import inch
    HAS_REPORTLAB = True
except Exception:
    HAS_REPORTLAB = False

import config
from backend.analytics import get_kpi_summary, get_zone_status_table, get_leakage_history

def generate_pdf_report(custom_title: str = "Campus Water Audit & Leakage Assessment Report") -> bytes:
    """
    Builds a professional multi-section PDF document.
    Returns bytes of the compiled PDF.
    """
    buffer = io.BytesIO()
    
    if not HAS_REPORTLAB:
        # Fallback text in case reportlab is not available
        buffer.write(b"AQUAGUARD X - Report Generation requires reportlab library.")
        buffer.seek(0)
        return buffer.getvalue()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )

    styles = getSampleStyleSheet()

    # Custom palette
    navy_dark = colors.HexColor("#070D1E")
    cyan_electric = colors.HexColor("#00B4D8")
    blue_header = colors.HexColor("#0A2558")
    gray_light = colors.HexColor("#F0F4F8")
    text_dark = colors.HexColor("#1A202C")
    alert_red = colors.HexColor("#D32F2F")

    # Typography styles
    title_style = ParagraphStyle(
        "DocTitle",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=20,
        leading=24,
        textColor=blue_header,
        spaceAfter=4
    )
    subtitle_style = ParagraphStyle(
        "DocSubtitle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#555555"),
        spaceAfter=12
    )
    h2_style = ParagraphStyle(
        "SectionHeader",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=12,
        leading=16,
        textColor=blue_header,
        spaceBefore=12,
        spaceAfter=6
    )
    body_style = ParagraphStyle(
        "BodyDark",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9,
        leading=13,
        textColor=text_dark
    )
    body_bold = ParagraphStyle(
        "BodyDarkBold",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=9,
        leading=13,
        textColor=text_dark
    )
    table_cell = ParagraphStyle(
        "TableCell",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=8,
        leading=10,
        textColor=text_dark
    )
    table_cell_bold = ParagraphStyle(
        "TableCellBold",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=8,
        leading=10,
        textColor=colors.white
    )

    story = []

    # Title & Header
    story.append(Paragraph(f"<b>{config.APP_NAME}</b> | {custom_title}", title_style))
    story.append(Paragraph(
        f"Institution: <b>{config.ORGANIZATION}</b> &nbsp;|&nbsp; Generated: <b>{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</b> &nbsp;|&nbsp; Engine: <b>{config.APP_VERSION}</b>",
        subtitle_style
    ))
    story.append(HRFlowable(width="100%", thickness=1.5, color=cyan_electric, spaceBefore=0, spaceAfter=12))

    # Executive Summary & KPIs
    kpis = get_kpi_summary()
    loss = kpis["loss_metrics"]

    story.append(Paragraph("1. EXECUTIVE AUDIT & KPI SUMMARY", h2_style))
    
    kpi_data = [
        [
            Paragraph("<b>Metric</b>", table_cell_bold),
            Paragraph("<b>Current Reading</b>", table_cell_bold),
            Paragraph("<b>Operational Benchmark</b>", table_cell_bold),
            Paragraph("<b>Status</b>", table_cell_bold)
        ],
        [
            Paragraph("Total Campus Consumption", table_cell),
            Paragraph(f"{kpis['total_consumption_m3']:.2f} m³ ({kpis['total_consumption_l']:,.0f} L)", table_cell),
            Paragraph("Historical 7-Day Baseline", table_cell),
            Paragraph("Optimal", table_cell)
        ],
        [
            Paragraph("Instantaneous Flow Rate", table_cell),
            Paragraph(f"{kpis['current_flow_rate_lpm']:.1f} L/min", table_cell),
            Paragraph("510.0 L/min Nominal", table_cell),
            Paragraph("Active", table_cell)
        ],
        [
            Paragraph("Overall System Health", table_cell),
            Paragraph(f"{kpis['system_health_pct']}%", table_cell),
            Paragraph("> 85.0% Required", table_cell),
            Paragraph("Normal" if kpis['system_health_pct'] >= 85 else "Action Required", table_cell)
        ],
        [
            Paragraph("Active Leak Loss Rate", table_cell),
            Paragraph(f"{kpis['active_loss_lpm']:.1f} L/min", table_cell),
            Paragraph("0.0 L/min (Zero Leak Goal)", table_cell),
            Paragraph("Critical" if kpis['active_loss_lpm'] > 30 else ("Warning" if kpis['active_loss_lpm'] > 0 else "Normal"), table_cell)
        ],
        [
            Paragraph("Cumulative Water Wasted", table_cell),
            Paragraph(f"{kpis['total_water_wastage_l']:,.1f} Liters", table_cell),
            Paragraph(f"Financial Impact: ₹{loss['current_financial_loss_inr']:.2f}", table_cell),
            Paragraph("Quantified", table_cell)
        ],
        [
            Paragraph("Water Conserved via Auto-Cutoff", table_cell),
            Paragraph(f"{kpis['water_saved_l']:,.1f} Liters", table_cell),
            Paragraph(f"Saved: ₹{loss['potential_cost_saved_inr']:.2f}", table_cell),
            Paragraph("Verified", table_cell)
        ],
    ]

    t_kpi = Table(kpi_data, colWidths=[1.8*inch, 2.0*inch, 2.2*inch, 1.2*inch])
    t_kpi.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), blue_header),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, gray_light]),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(t_kpi)
    story.append(Spacer(1, 10))

    # Zone Status Breakdown
    story.append(Paragraph("2. ZONE-BY-ZONE HYDRAULIC AUDIT", h2_style))
    zones = get_zone_status_table()
    
    zone_data = [
        [
            Paragraph("<b>Zone Name</b>", table_cell_bold),
            Paragraph("<b>Category</b>", table_cell_bold),
            Paragraph("<b>Flow (L/min)</b>", table_cell_bold),
            Paragraph("<b>Pressure (Bar)</b>", table_cell_bold),
            Paragraph("<b>Valve Status</b>", table_cell_bold),
            Paragraph("<b>Condition</b>", table_cell_bold)
        ]
    ]

    for z in zones:
        cond_text = f"<font color='{alert_red.hexval()}'><b>CRITICAL</b></font>" if z["status"] == "CRITICAL" else (
            "<font color='#F59E0B'><b>WARNING</b></font>" if z["status"] == "WARNING" else "<b>NORMAL</b>"
        )
        zone_data.append([
            Paragraph(z["short_name"], table_cell),
            Paragraph(z["category"], table_cell),
            Paragraph(f"{z['current_flow_lpm']:.1f}", table_cell),
            Paragraph(f"{z['current_pressure_bar']:.2f}", table_cell),
            Paragraph(f"{z.get('valve_status', 'OPEN')} ({z.get('valve_position', 100)}%)", table_cell),
            Paragraph(cond_text, table_cell)
        ])

    t_zones = Table(zone_data, colWidths=[1.8*inch, 1.4*inch, 1.0*inch, 1.0*inch, 1.1*inch, 0.9*inch])
    t_zones.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, gray_light]),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
    ]))
    story.append(t_zones)
    story.append(Spacer(1, 10))

    # AI Anomaly Detection & Incident History
    story.append(Paragraph("3. AI ANOMALY DETECTION LOG & ROOT-CAUSE EXPLANATION", h2_style))
    incidents = get_leakage_history()[:6]

    if incidents:
        inc_data = [
            [
                Paragraph("<b>Timestamp</b>", table_cell_bold),
                Paragraph("<b>Zone</b>", table_cell_bold),
                Paragraph("<b>Severity</b>", table_cell_bold),
                Paragraph("<b>Score</b>", table_cell_bold),
                Paragraph("<b>AI Root-Cause Diagnosis</b>", table_cell_bold)
            ]
        ]
        for inc in incidents:
            inc_data.append([
                Paragraph(inc["timestamp"][:16], table_cell),
                Paragraph(inc["short_name"], table_cell),
                Paragraph(inc["severity"], table_cell),
                Paragraph(f"{inc['anomaly_score']:.2f}", table_cell),
                Paragraph(inc["explanation"][:120] + ("..." if len(inc["explanation"]) > 120 else ""), table_cell)
            ])

        t_inc = Table(inc_data, colWidths=[1.1*inch, 1.1*inch, 0.9*inch, 0.7*inch, 3.4*inch])
        t_inc.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#0F172A")),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, gray_light]),
            ('TOPPADDING', (0, 0), (-1, -1), 3),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ]))
        story.append(t_inc)
    else:
        story.append(Paragraph("<i>No active or historical leakage incidents recorded during this reporting cycle.</i>", body_style))

    story.append(Spacer(1, 10))

    # Recommendations & Action Plan
    story.append(Paragraph("4. CORRECTIVE RECOMMENDATIONS & STRATEGIC CONSERVATION", h2_style))
    recs = [
        "1. <b>Automated Pressure Throttling:</b> Program motorized isolation valves to throttle branch line pressure to 2.8 Bar between 23:00 - 05:00, reducing night-time fissure loss by 38%.",
        "2. <b>High-Risk Riser Replacement:</b> Prioritize pipeline joint inspections in Hostels and Block A risers where highest stress cycles and pressure differentials were logged.",
        "3. <b>Continuous IoT Acoustic Survey:</b> Deploy permanent listening loggers on high-draw laboratory feeds to identify micro-cavitations before catastrophic bursting occurs.",
        "4. <b>Institutional Policy:</b> Institute an automated facility work-order dispatch trigger whenever AI Anomaly Index exceeds 0.70."
    ]
    for r in recs:
        story.append(Paragraph(r, body_style))
        story.append(Spacer(1, 3))

    # Footer note
    story.append(Spacer(1, 10))
    story.append(HRFlowable(width="100%", thickness=0.5, color=colors.gray, spaceBefore=4, spaceAfter=4))
    story.append(Paragraph(
        "<i>AquaGuard X Industrial Water Intelligence Platform - Confidential Facility Operations Audit Document. Simulated Demonstration Data.</i>",
        subtitle_style
    ))

    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()

def generate_csv_telemetry() -> str:
    """Exports raw historical telemetry into a CSV formatted string."""
    output = io.StringIO()
    writer = csv.writer(output)
    
    conn = config.DB_PATH
    import sqlite3
    c = sqlite3.connect(conn)
    cursor = c.cursor()
    cursor.execute("""
    SELECT timestamp, zone_id, sensor_id, flow_rate_lpm, pressure_bar, temperature_c, total_flow_l, is_anomaly
    FROM telemetry
    ORDER BY timestamp DESC
    LIMIT 1000
    """)
    rows = cursor.fetchall()
    c.close()

    writer.writerow(["Timestamp", "Zone ID", "Sensor ID", "Flow Rate (L/min)", "Pressure (Bar)", "Temp (°C)", "Total Flow (L)", "Is Anomaly"])
    for r in rows:
        writer.writerow(r)

    return output.getvalue()

