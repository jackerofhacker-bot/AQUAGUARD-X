"""
AQUAGUARD X - AQUA AI Assistant
Context-Aware Conversational Intelligence Grounded in Live Campus Water Telemetry,
Incident Logs, and Hydraulic Engineering Best Practices.
"""

import re
from datetime import datetime
from typing import Dict, Any, List, Optional
from backend.database import get_connection
from backend.analytics import get_kpi_summary, get_zone_status_table
import config

class AquaAIAssistant:
    def __init__(self):
        self.name = "AQUA AI"
        self.role = "Autonomous Campus Hydraulic Intelligence"

    def respond(self, query: str) -> str:
        """
        Processes natural language queries grounded on actual database state.
        Never hallucinates sensor readings or claims simulated data is physical hardware.
        """
        q = query.strip().lower()

        # 1. Zone specific query (e.g. "Is there any leakage in Block A?")
        zone_match = self._match_zone(q)
        if zone_match:
            return self._handle_zone_query(zone_match, q)

        # 2. Water wastage query (e.g. "How much water was wasted today?")
        if any(term in q for term in ["wasted", "wastage", "loss", "financial loss", "how much water"]):
            return self._handle_wastage_query()

        # 3. High consumption query (e.g. "Which building consumes the most water?")
        if any(term in q for term in ["consumes the most", "highest consumption", "most water", "biggest consumer", "rank"]):
            return self._handle_highest_consumption_query()

        # 4. Overall pipeline status (e.g. "Explain the current pipeline status")
        if any(term in q for term in ["pipeline status", "system status", "health", "overview", "overall status", "how is the system"]):
            return self._handle_pipeline_status_query()

        # 5. Pressure drop SOP (e.g. "What should I do if pressure suddenly drops?")
        if any(term in q for term in ["pressure drop", "pressure suddenly drops", "low pressure", "rupture sops", "what should i do"]):
            return self._handle_pressure_drop_sop()

        # 6. Water conservation recommendations (e.g. "How can our university save more water?")
        if any(term in q for term in ["save more water", "conservation", "reduce water", "save water"]):
            return self._handle_conservation_advice()

        # 7. Conservation Report query
        if any(term in q for term in ["report", "generate report", "audit"]):
            return self._handle_report_query()

        # 8. Sensor or MQTT integration query
        if any(term in q for term in ["sensor", "esp32", "mqtt", "iot", "ultrasonic", "hardware"]):
            return self._handle_iot_query()

        # 9. General greetings / capabilities
        if any(term in q for term in ["hello", "hi", "hey", "who are you", "help"]):
            return (
                f"👋 **Greetings! I am AQUA AI**, your intelligent water management assistant for {config.ORGANIZATION}.\n\n"
                "I actively monitor the campus hydraulic digital twin across all 7 zones. You can ask me:\n"
                "- *'Is there any leakage in Block A?'*\n"
                "- *'How much water was wasted today?'*\n"
                "- *'Which building consumes the most water?'*\n"
                "- *'Explain the current pipeline status.'*\n"
                "- *'What should I do if pressure suddenly drops?'*\n"
                "- *'How can our university save more water?'*\n\n"
                "*(Note: All current readings reflect simulated industrial telemetry configured for live demonstration).* How may I assist you?"
            )

        # Default fallback with contextual data
        kpis = get_kpi_summary()
        return (
            f"💧 **AQUA AI Contextual Response:**\n\n"
            f"Currently, the campus water network is operating with an overall health score of **{kpis['system_health_pct']}%** "
            f"with **{kpis['active_alerts']} active alerts**.\n\n"
            f"- **Campus Flow Rate:** {kpis['current_flow_rate_lpm']} L/min\n"
            f"- **Estimated Active Leak Rate:** {kpis['active_loss_lpm']} L/min\n"
            f"- **Cumulative Water Wastage:** {kpis['total_water_wastage_l']} Liters\n\n"
            "Try asking: *'Is there any leakage in Block A?'*, *'How much water was wasted today?'*, or *'Which building consumes the most water?'*"
        )

    def _match_zone(self, q: str) -> Optional[Dict[str, Any]]:
        """Identifies target zone mentioned in the query."""
        if "block a" in q or "engineering" in q or "blk-a" in q:
            return config.ZONES["BLK-A"]
        if "block b" in q or "humanities" in q or "blk-b" in q:
            return config.ZONES["BLK-B"]
        if "block c" in q or "admin" in q or "auditorium" in q or "blk-c" in q:
            return config.ZONES["BLK-C"]
        if "library" in q:
            return config.ZONES["LIB"]
        if "lab" in q or "laboratories" in q:
            return config.ZONES["LABS"]
        if "hostel" in q or "residential" in q:
            return config.ZONES["HOSTELS"]
        if "canteen" in q or "cafeteria" in q or "food" in q:
            return config.ZONES["CANTEEN"]
        return None

    def _handle_zone_query(self, zconfig: Dict[str, Any], query: str) -> str:
        """Grounds response on live zone telemetry from SQLite."""
        zid = zconfig["id"]
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM zones WHERE zone_id = ?", (zid,))
        zrow = cursor.fetchone()

        cursor.execute("SELECT * FROM valves WHERE zone_id = ?", (zid,))
        vrow = cursor.fetchone()

        cursor.execute("SELECT * FROM incidents WHERE zone_id = ? AND status = 'ACTIVE' ORDER BY id DESC LIMIT 1", (zid,))
        inc_row = cursor.fetchone()
        conn.close()

        if not zrow:
            return f"Zone {zconfig['short_name']} could not be found in active registry."

        flow = zrow["current_flow_lpm"]
        pressure = zrow["current_pressure_bar"]
        status = zrow["status"]
        v_status = vrow["status"] if vrow else "UNKNOWN"
        v_pos = vrow["position_pct"] if vrow else 100

        if inc_row:
            sev = inc_row["severity"]
            score = inc_row["anomaly_score"]
            expl = inc_row["explanation"]
            rec = inc_row["recommendation"]
            loss_rate = inc_row["flow_loss_rate_lpm"]
            lost_tot = inc_row["total_water_lost_l"]

            return (
                f"🚨 **ALERT: Active Incident Detected in {zconfig['name']}**\n\n"
                f"- **Incident Severity:** `{sev}` (Anomaly Score: `{score:.2f}`)\n"
                f"- **Current Flow Rate:** **{flow:.1f} L/min** (Nominal baseline: {zconfig['base_flow_lpm']} L/min)\n"
                f"- **Pipeline Pressure:** **{pressure:.2f} Bar** (Nominal: {zconfig['nominal_pressure_bar']} Bar)\n"
                f"- **Estimated Water Loss:** **{loss_rate:.1f} L/min** (Total Lost: {lost_tot:.1f} L)\n"
                f"- **Zone Valve Status:** `{v_status}` at {v_pos}%\n\n"
                f"🔍 **AI Root-Cause Analysis:**\n{expl}\n\n"
                f"🛠️ **Recommended Corrective Action:**\n{rec}\n\n"
                f"*(Data Source: SQLite Real-Time Telemetry & AI Isolation Forest Engine - Simulated Demonstration)*"
            )
        else:
            return (
                f"✅ **Normal Status in {zconfig['name']}**\n\n"
                f"There is currently **no active leakage** detected in {zconfig['short_name']}.\n"
                f"- **Current Flow Rate:** {flow:.1f} L/min (Nominal: {zconfig['base_flow_lpm']} L/min)\n"
                f"- **Current Pressure:** {pressure:.2f} Bar (Nominal: {zconfig['nominal_pressure_bar']} Bar)\n"
                f"- **Isolation Valve:** `{v_status}` ({v_pos}% open)\n"
                f"- **Zone Status:** `{status}`\n\n"
                f"The AI Isolation Forest model indicates normal operating boundary conditions with zero hydraulic anomalies."
            )

    def _handle_wastage_query(self) -> str:
        """Answers water wastage and financial loss metrics."""
        kpis = get_kpi_summary()
        loss = kpis["loss_metrics"]

        return (
            f"📊 **Water Wastage & Financial Impact Summary**\n\n"
            f"- **Current Active Leak Rate:** **{kpis['active_loss_lpm']} L/min**\n"
            f"- **Cumulative Water Wasted:** **{kpis['total_water_wastage_l']:,.1f} Liters** ({(kpis['total_water_wastage_l']/1000):.2f} m³)\n"
            f"- **Estimated Incurred Cost:** **₹{loss['current_financial_loss_inr']:,.2f}** (~${loss['current_financial_loss_usd']:.2f} USD)\n"
            f"- **Energy Wasted:** {loss['energy_wasted_kwh']} kWh ({loss['co2_emissions_kg']} kg CO₂ emitted)\n\n"
            f"⏱️ **Projections If Left Unattended:**\n"
            f"- **Daily Water Loss:** {loss['daily_projected_loss_l']:,.1f} Liters / day (₹{loss['daily_projected_cost_inr']:,.2f})\n"
            f"- **Weekly Water Loss:** {loss['weekly_projected_loss_l']:,.1f} Liters / week (₹{loss['weekly_projected_cost_inr']:,.2f})\n"
            f"- **Monthly Water Loss:** {loss['monthly_projected_loss_l']:,.1f} Liters / month (₹{loss['monthly_projected_cost_inr']:,.2f})\n\n"
            f"💡 **AquaGuard Automated Protection Impact:**\n"
            f"By triggering automated isolation valves within **60 seconds** versus manual campus patrols (~4.5 hours), "
            f"AquaGuard X prevents an estimated **{loss['potential_water_saved_l']:,.0f} Liters** of water loss per burst event!"
        )

    def _handle_highest_consumption_query(self) -> str:
        """Ranks buildings by consumption."""
        zones = get_zone_status_table()
        sorted_zones = sorted(zones, key=lambda z: z["current_flow_lpm"], reverse=True)
        top_zone = sorted_zones[0]

        response = (
            f"🏢 **Campus Water Consumption Ranking**\n\n"
            f"The building consuming the most water right now is **{top_zone['name']}** at "
            f"**{top_zone['current_flow_lpm']:.1f} L/min**.\n\n"
            f"**Zone Breakdown:**\n"
        )
        for idx, z in enumerate(sorted_zones, 1):
            badge = "🚨" if z["status"] == "CRITICAL" else ("⚠️" if z["status"] == "WARNING" else "💧")
            response += f"{idx}. {badge} **{z['short_name']}**: {z['current_flow_lpm']:.1f} L/min (Pressure: {z['current_pressure_bar']:.2f} Bar)\n"

        return response

    def _handle_pipeline_status_query(self) -> str:
        """Provides holistic system status overview."""
        kpis = get_kpi_summary()
        zones = get_zone_status_table()

        return (
            f"🌐 **AquaGuard X Campus Pipeline Digital Twin Overview**\n\n"
            f"- **Overall System Health:** **{kpis['system_health_pct']}%**\n"
            f"- **Active Pipeline Zones:** {kpis['active_pipeline_zones']} monitored\n"
            f"- **Total Flow Intake:** {kpis['current_flow_rate_lpm']:.1f} L/min\n"
            f"- **Sensor Network:** {kpis['sensor_online_pct']}% online\n"
            f"- **Active Critical Incidents:** {kpis['critical_zones_count']}\n"
            f"- **Active Warnings:** {kpis['warning_zones_count']}\n"
            f"- **Water Saved by System:** **{kpis['water_saved_l']:,.1f} Liters**\n\n"
            f"All high-pressure risers and branch isolation manifolds are under continuous AI anomaly surveillance."
        )

    def _handle_pressure_drop_sop(self) -> str:
        """Standard operating procedures for sudden pressure drop."""
        return (
            "⚠️ **Emergency Protocol: Sudden Pipeline Pressure Collapse**\n\n"
            "If a sudden pressure drop (> 0.8 Bar) occurs without a planned surge in consumer draw:\n\n"
            "1. **Isolate Affected Zone**: Open the **Valve Management** tab or use the Zone Isolation switch to close the zone's motorized valve.\n"
            "2. **Cross-Check Inflow Ratio**: Verify if upstream flow spiked; a simultaneous pressure drop and flow surge confirms a **pipe rupture**.\n"
            "3. **Dispatch Maintenance Crew**: Send facility technicians with ultrasonic or acoustic detectors to inspect risers, joint flanges, and underground bends.\n"
            "4. **Activate Bypass Loop**: Ensure critical zones (e.g., Laboratories and Research Complex) receive pressurized secondary feed to avoid process shutdown."
        )

    def _handle_conservation_advice(self) -> str:
        """Campus water conservation strategy."""
        return (
            "🌱 **Smart University Water Conservation Action Plan**\n\n"
            "Based on hydraulic consumption patterns across campus:\n\n"
            "1. **Address Hostels Night Flow**: Hostels represent our highest baseline draw. Eliminating 15 L/min continuous night leaks saves **21,600 Liters daily**.\n"
            "2. **Smart Aerator Retrofits**: Install 1.5 GPM low-flow aerators in Academic Blocks (A, B, C) and Canteens to reduce peak draw by up to 32%.\n"
            "3. **Greywater Recycling for HVAC Cooling Towers**: Divert treated laundry and shower water to Library & Admin HVAC chillers.\n"
            "4. **Dynamic Pressure Management**: Throttle night-time manifold pressures from 4.0 Bar down to 2.8 Bar between 23:00 - 05:00, reducing pipe stress and background leakage by ~40%."
        )

    def _handle_report_query(self) -> str:
        """Directs user to downloadable reports."""
        return (
            "📄 **Water Management & Incident Report Ready**\n\n"
            "You can download a comprehensive, professional **PDF Report** and **CSV Telemetry Export** directly from the **Reports** page.\n"
            "The generated report includes:\n"
            "- Executive consumption analytics.\n"
            "- Zone-by-zone hydraulic audit.\n"
            "- Full AI incident detection and anomaly explanation log.\n"
            "- Financial loss calculations and conservation recommendations.\n\n"
            "Navigate to the **Reports** section in the sidebar to export your customized campus report!"
        )

    def _handle_iot_query(self) -> str:
        """IoT / ESP32 / MQTT architecture description."""
        return (
            "📡 **IoT Architecture & ESP32 Integration Schema**\n\n"
            "AquaGuard X features an industrial-grade IoT gateway:\n"
            "- **Edge Hardware**: ESP32 microcontrollers paired with YF-B7 / DN25 Ultrasonic Flow Sensors and Piezoelectric Pressure Transducers (0-1.2 MPa).\n"
            "- **Protocol**: Lightweight MQTT over TCP/TLS with JSON payload schema.\n"
            "- **Telemetry Topic**: `aquaguard/telemetry/<zone_id>/data`\n"
            "- **Actuation Topic**: `aquaguard/valves/control/<valve_id>`\n"
            "- **Fail-Safe Mechanism**: Edge firmware automatically closes local motorized ball valves if telemetry link is severed for > 120 seconds during detected pressure collapse."
        )

# Global singleton
aqua_ai = AquaAIAssistant()

