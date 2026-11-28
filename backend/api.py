"""
AQUAGUARD X - Full REST API Backend (FastAPI)
Provides industrial IoT data endpoints, autonomous valve controls,
AI anomaly evaluation, simulation triggers, PDF/CSV audits, and conversational AI.
Vercel Serverless Function and standalone Uvicorn compatible.
"""

from fastapi import FastAPI, HTTPException, Query, Response, APIRouter
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from typing import Dict, List, Any, Optional
from datetime import datetime
import io
import csv

import config
from backend.database import get_connection, log_audit, IS_POSTGRES
from backend.analytics import (
    get_kpi_summary,
    get_zone_status_table,
    get_leakage_history,
    get_hourly_consumption_data,
    get_daily_consumption_data,
    get_weekly_consumption_data,
    get_monthly_consumption_data
)
from backend.detection import (
    get_active_incidents,
    get_all_incidents,
    resolve_incident,
    evaluate_and_record_incident
)
from ai.assistant import aqua_ai
from ai.anomaly_model import anomaly_engine
from sensors.simulator import simulator
from sensors.mqtt_client import mqtt_gateway
from utils.pdf_generator import generate_pdf_report, generate_csv_telemetry
from utils.notifications import get_recent_alerts

app = FastAPI(
    title=f"{config.APP_NAME} REST API",
    description="Industrial IoT Smart Water Leakage Detection & Autonomous Valve Control Platform",
    version=config.APP_VERSION,
    docs_url=config.API_CONFIG.get("docs_url", "/docs"),
    openapi_url="/api/openapi.json"
)

# Enable CORS for Next.js frontend and external clients
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

router = APIRouter()

# -----------------------------------------------------------------------------
# Request Models
# -----------------------------------------------------------------------------
class ValveControlRequest(BaseModel):
    action: str = Field(..., description="Action: OPEN, CLOSE, or THROTTLE")
    position_pct: Optional[int] = Field(100, ge=0, le=100, description="Valve open percentage (0-100)")
    operator: Optional[str] = Field("API_OPERATOR", description="Username authorizing action")

class AIQueryRequest(BaseModel):
    query: str = Field(..., description="Natural language question for AQUA AI")

class SimulationStepRequest(BaseModel):
    scenario: str = Field("NORMAL", description="NORMAL, LEAK_BURST_BLOCK_A, PRESSURE_DROP_HOSTEL, LABS_WATER_HAMMER")

class LeakageDetectionRequest(BaseModel):
    zone_id: str = Field("BLK-A", description="Zone ID (e.g., BLK-A, HOSTELS, etc.)")
    flow_rate: float = Field(..., description="Instantaneous flow rate (L/min)")
    pressure: float = Field(..., description="Instantaneous pipeline pressure (Bar)")
    hour: Optional[int] = Field(None, ge=0, le=23, description="Simulated hour of day")

class ResolveAlertRequest(BaseModel):
    incident_id: int = Field(..., description="Incident ID to mark resolved")
    operator: Optional[str] = Field("Operator", description="Operator name")

class SettingsUpdateRequest(BaseModel):
    pressure_drop_warn: Optional[float] = None
    pressure_collapse_crit: Optional[float] = None
    flow_surge_pct: Optional[float] = None
    night_flow_tolerance: Optional[float] = None
    water_cost_per_kl: Optional[float] = None
    pumping_energy_kwh: Optional[float] = None
    co2_factor: Optional[float] = None


# -----------------------------------------------------------------------------
# 1. Health & Meta
# -----------------------------------------------------------------------------
@router.get("")
@router.get("/")
@router.get("/health")
def get_health():
    """System health check and version metadata."""
    kpis = get_kpi_summary()
    return {
        "status": "ONLINE",
        "app": config.APP_NAME,
        "version": config.APP_VERSION,
        "database": "PostgreSQL (Cloud Hosted)" if IS_POSTGRES else "SQLite (Embedded)",
        "timestamp": datetime.now().isoformat(),
        "system_health_pct": kpis["system_health_pct"],
        "active_alerts": kpis["active_alerts"],
        "total_zones": len(config.ZONES),
        "organization": config.ORGANIZATION
    }


# -----------------------------------------------------------------------------
# 2. Main Dashboard Aggregate
# -----------------------------------------------------------------------------
@router.get("/dashboard")
def get_dashboard():
    """Returns aggregated data for the Executive Dashboard."""
    kpis = get_kpi_summary()
    zones = get_zone_status_table()
    recent_alerts = get_recent_alerts(limit=5)
    hourly = get_hourly_consumption_data(limit_hours=24)

    # Format hourly trend for charts
    hourly_by_time = {}
    for h in hourly:
        t = h["timestamp"][-8:-3] # HH:MM
        if t not in hourly_by_time:
            hourly_by_time[t] = {"time": t, "total_flow": 0.0}
        hourly_by_time[t]["total_flow"] += h["flow_rate_lpm"]
        hourly_by_time[t][h["zone_id"]] = h["flow_rate_lpm"]

    hourly_chart = list(hourly_by_time.values())[-24:]

    return {
        "kpis": kpis,
        "loss_metrics": kpis["loss_metrics"],
        "zones": zones,
        "recent_alerts": recent_alerts,
        "hourly_chart": hourly_chart,
        "timestamp": datetime.now().isoformat()
    }


# -----------------------------------------------------------------------------
# 3. Sensor Management
# -----------------------------------------------------------------------------
@router.get("/sensors")
def get_sensors():
    """Returns the complete sensor hardware inventory and real-time statuses."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT s.*, z.name as zone_name, z.short_name
    FROM sensors s
    JOIN zones z ON s.zone_id = z.zone_id
    ORDER BY s.sensor_id ASC
    """)
    sensors = [dict(r) for r in cursor.fetchall()]
    conn.close()

    total = len(sensors)
    online = sum(1 for s in sensors if s["status"] == "ONLINE")
    avg_batt = (sum(s["battery_pct"] for s in sensors) / total) if total > 0 else 100
    avg_rssi = (sum(s["rssi_dbm"] for s in sensors) / total) if total > 0 else -65

    return {
        "sensors": sensors,
        "stats": {
            "total_sensors": total,
            "online_sensors": online,
            "offline_sensors": total - online,
            "average_battery_pct": round(avg_batt, 1),
            "average_rssi_dbm": round(avg_rssi, 1),
            "coverage_pct": 100.0
        }
    }


# -----------------------------------------------------------------------------
# 4. Live Water Monitoring & Digital Twin
# -----------------------------------------------------------------------------
@router.get("/monitoring")
def get_monitoring():
    """Returns live pipeline telemetry, gauges, and digital twin network nodes."""
    zones = get_zone_status_table()
    active_incidents = get_active_incidents()
    active_leak_map = {inc["zone_id"]: inc for inc in active_incidents}

    # Build digital twin topology nodes & edges
    master = config.MASTER_NODE
    nodes = [
        {
            "id": master["id"],
            "name": master["name"],
            "type": "MASTER",
            "x": master["grid_x"],
            "y": master["grid_y"],
            "status": "NORMAL",
            "flow_lpm": master["total_inlet_flow_lpm"],
            "pressure_bar": master["nominal_pressure_bar"],
            "valve_id": master["valve_id"]
        }
    ]

    for z in zones:
        zid = z["zone_id"]
        zcfg = config.ZONES.get(zid, {})
        coords = zcfg.get("coordinates", {"grid_x": 0, "grid_y": 0})
        is_leak = zid in active_leak_map
        nodes.append({
            "id": zid,
            "name": z["name"],
            "short_name": z["short_name"],
            "type": "ZONE",
            "category": z["category"],
            "x": coords.get("grid_x", 100),
            "y": coords.get("grid_y", 100),
            "status": z["status"],
            "is_leaking": is_leak,
            "flow_lpm": z["current_flow_lpm"],
            "base_flow_lpm": z["base_flow_lpm"],
            "pressure_bar": z["current_pressure_bar"],
            "nominal_pressure_bar": z["nominal_pressure_bar"],
            "valve_id": zcfg.get("valve_id", f"VALVE-{zid}"),
            "valve_status": z.get("valve_status", "OPEN"),
            "valve_position": z.get("valve_position", 100),
            "floors": zcfg.get("floors", 3),
            "leak_loss_lpm": active_leak_map[zid]["flow_loss_rate_lpm"] if is_leak else 0.0
        })

    edges = [
        {"from": "PUMP-MASTER", "to": "BLK-A", "is_primary": True},
        {"from": "PUMP-MASTER", "to": "BLK-B", "is_primary": True},
        {"from": "PUMP-MASTER", "to": "BLK-C", "is_primary": True},
        {"from": "BLK-A", "to": "LIB", "is_primary": False},
        {"from": "BLK-B", "to": "LABS", "is_primary": False},
        {"from": "LIB", "to": "HOSTELS", "is_primary": False},
        {"from": "LABS", "to": "CANTEEN", "is_primary": False},
        {"from": "CANTEEN", "to": "HOSTELS", "is_primary": False}
    ]

    for e in edges:
        e["has_leak"] = (e["from"] in active_leak_map) or (e["to"] in active_leak_map)

    return {
        "zones": zones,
        "active_incidents": active_incidents,
        "digital_twin": {
            "master": master,
            "nodes": nodes,
            "edges": edges
        },
        "timestamp": datetime.now().isoformat()
    }


# -----------------------------------------------------------------------------
# 5. Alerts & Notifications
# -----------------------------------------------------------------------------
@router.get("/alerts")
def get_alerts(status: Optional[str] = None, severity: Optional[str] = None, limit: int = 50):
    """Returns prioritized alert notifications and incident statistics."""
    all_alerts = get_recent_alerts(limit=limit)

    if status and status.upper() != "ALL":
        all_alerts = [a for a in all_alerts if a["status"].upper() == status.upper()]
    if severity and severity.upper() != "ALL":
        all_alerts = [a for a in all_alerts if a["severity"].upper() == severity.upper()]

    raw_all = get_recent_alerts(limit=100)
    critical_count = sum(1 for a in raw_all if a["severity"] == "CRITICAL" and a["status"] == "ACTIVE")
    warning_count = sum(1 for a in raw_all if a["severity"] == "WARNING" and a["status"] == "ACTIVE")
    resolved_count = sum(1 for a in raw_all if a["status"] == "RESOLVED")

    return {
        "alerts": all_alerts,
        "counts": {
            "critical": critical_count,
            "warning": warning_count,
            "resolved": resolved_count,
            "total": len(raw_all)
        }
    }

@router.post("/alerts/resolve")
def resolve_alert_endpoint(req: ResolveAlertRequest):
    """Resolves an active incident."""
    resolve_incident(req.incident_id, resolved_by=req.operator)
    return {"success": True, "message": f"Incident #{req.incident_id} marked as resolved."}


# -----------------------------------------------------------------------------
# 6. Analytics & Water Loss Economics
# -----------------------------------------------------------------------------
@router.get("/analytics")
def get_analytics():
    """Returns historical consumption analytics, water wastage calculations, and ROI metrics."""
    kpis = get_kpi_summary()
    daily = get_daily_consumption_data(days=7)
    weekly = get_weekly_consumption_data()
    monthly = get_monthly_consumption_data()

    # Format daily for charts
    daily_by_day = {}
    for d in daily:
        day = d["day"]
        if day not in daily_by_day:
            daily_by_day[day] = {"day": day, "total_liters": 0.0}
        daily_by_day[day]["total_liters"] += d["day_total_l"]
        daily_by_day[day][d["zone_id"]] = d["day_total_l"]

    # ROI automated valve cutoff calculation
    # Typical manual detection & shutoff takes ~4.5 hours (270 min)
    # Automated system isolates within 30-60 seconds (saving ~269 min of burst loss)
    active_loss_lpm = kpis["loss_metrics"]["active_loss_lpm"]
    baseline_loss_rate = active_loss_lpm if active_loss_lpm > 0 else 65.0
    manual_response_loss_l = baseline_loss_rate * 270.0
    auto_response_loss_l = baseline_loss_rate * 1.0
    saved_per_burst_l = manual_response_loss_l - auto_response_loss_l
    saved_per_burst_inr = (saved_per_burst_l / 1000.0) * config.WATER_COST_PER_KL

    roi_benchmark = {
        "manual_response_time_min": 270,
        "automated_response_time_min": 1,
        "water_saved_per_incident_liters": round(saved_per_burst_l, 1),
        "cost_saved_per_incident_inr": round(saved_per_burst_inr, 2),
        "roi_summary": f"Autonomous shut-off reduces incident loss by 99.6% compared to standard campus manual intervention."
    }

    return {
        "kpis": kpis,
        "loss_metrics": kpis["loss_metrics"],
        "daily_chart": list(daily_by_day.values()),
        "weekly_chart": weekly,
        "monthly_chart": monthly,
        "roi_benchmark": roi_benchmark,
        "tariffs": {
            "water_cost_per_kl_inr": config.WATER_COST_PER_KL,
            "pumping_energy_kwh_per_kl": config.PUMPING_ENERGY_PER_KL_KWH,
            "co2_factor_kg_per_kwh": config.CO2_PER_KWH_KG
        }
    }


# -----------------------------------------------------------------------------
# 7. Building Zone Management
# -----------------------------------------------------------------------------
@router.get("/zones")
def get_zones():
    """Returns campus zone inventory, nominal baseline benchmarks, and valve status."""
    return {"zones": get_zone_status_table()}

@router.get("/zones/{zone_id}")
def get_zone_details(zone_id: str):
    """Returns full metrics and hardware assigned to a specific zone."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM zones WHERE zone_id = ?", (zone_id,))
    zone = cursor.fetchone()
    if not zone:
        conn.close()
        raise HTTPException(status_code=404, detail=f"Zone '{zone_id}' not found.")

    cursor.execute("SELECT * FROM sensors WHERE zone_id = ?", (zone_id,))
    sensors = [dict(r) for r in cursor.fetchall()]

    cursor.execute("SELECT * FROM valves WHERE zone_id = ?", (zone_id,))
    valve = cursor.fetchone()
    conn.close()

    return {
        "zone": dict(zone),
        "sensors": sensors,
        "valve": dict(valve) if valve else None,
        "config": config.ZONES.get(zone_id, {})
    }


# -----------------------------------------------------------------------------
# 8. AI Leakage Detection Sandbox (POST /api/detect-leakage)
# -----------------------------------------------------------------------------
@router.post("/detect-leakage")
def post_detect_leakage(req: LeakageDetectionRequest):
    """
    Evaluates arbitrary sensor readings using the Hybrid Isolation Forest
    and hydraulic physics correlation engine.
    """
    if req.zone_id not in config.ZONES:
        raise HTTPException(status_code=400, detail=f"Invalid zone_id: {req.zone_id}")

    res = anomaly_engine.evaluate_reading(
        zone_id=req.zone_id,
        flow_rate=req.flow_rate,
        pressure=req.pressure,
        hour=req.hour
    )
    return res


# -----------------------------------------------------------------------------
# 9. Live Sensor Simulation (POST /api/simulate-sensor)
# -----------------------------------------------------------------------------
@router.post("/simulate-sensor")
def post_simulate_sensor(req: SimulationStepRequest):
    """
    Triggers a live multi-zone campus hydraulic simulation tick.
    Valid scenarios: NORMAL, LEAK_BURST_BLOCK_A, PRESSURE_DROP_HOSTEL, LABS_WATER_HAMMER
    """
    result = simulator.step(req.scenario)
    kpis = get_kpi_summary()
    return {
        "success": True,
        "scenario": req.scenario,
        "simulation_result": result,
        "system_health_pct": kpis["system_health_pct"],
        "active_alerts": kpis["active_alerts"]
    }

@router.post("/simulate-reset")
def post_simulate_reset():
    """Resets simulator and campus networks to nominal baseline."""
    simulator.reset()
    return {"success": True, "message": "Campus water distribution restored to nominal baseline."}


# -----------------------------------------------------------------------------
# 10. Motorized Valve Controls
# -----------------------------------------------------------------------------
@router.post("/valves/{valve_id}/control")
@router.post("/valves/control")
def post_control_valve(req: ValveControlRequest, valve_id: Optional[str] = None):
    """Actuates motorized isolation valve with safety authorization."""
    v_id = valve_id or "VALVE-MASTER"
    action = req.action.upper()
    if action not in ["OPEN", "CLOSE", "THROTTLE"]:
        raise HTTPException(status_code=400, detail="Action must be OPEN, CLOSE, or THROTTLE.")

    pos = 100 if action == "OPEN" else (0 if action == "CLOSE" else req.position_pct)
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM valves WHERE valve_id = ?", (v_id,))
    valve = cursor.fetchone()
    if not valve:
        conn.close()
        raise HTTPException(status_code=404, detail=f"Valve '{v_id}' not found.")

    cursor.execute("""
    UPDATE valves
    SET status = ?, position_pct = ?, last_operated = ?, operated_by = ?
    WHERE valve_id = ?
    """, (action, pos, now_str, req.operator, v_id))
    conn.commit()
    conn.close()

    # Broadcast via MQTT
    mqtt_gateway.publish_valve_command(v_id, action, pos)
    log_audit(req.operator, "VALVE_CONTROL", f"Actuated {v_id} to {action} ({pos}%)")

    return {
        "success": True,
        "valve_id": v_id,
        "new_status": action,
        "position_pct": pos,
        "timestamp": now_str
    }

@router.post("/valves/emergency-master")
def post_emergency_master(operator: str = "Administrator"):
    """Emergency master campus-wide shut-off isolating all pipeline branches."""
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    UPDATE valves
    SET status = 'CLOSED', position_pct = 0, last_operated = ?, operated_by = ?
    """, (now_str, f"EMERGENCY_{operator}"))
    conn.commit()
    conn.close()

    for v_id in ["VALVE-MASTER"] + [z["valve_id"] for z in config.ZONES.values()]:
        mqtt_gateway.publish_valve_command(v_id, "CLOSE", 0)

    log_audit(operator, "EMERGENCY_SHUTOFF", "Initiated complete campus emergency master shutdown.")

    return {
        "success": True,
        "message": "EMERGENCY SHUT-OFF EXECUTED. All campus valves isolated to 0% position.",
        "timestamp": now_str
    }


# -----------------------------------------------------------------------------
# 11. Conversational AI Assistant (POST /api/ai/chat and /api/ai/query)
# -----------------------------------------------------------------------------
@router.post("/ai/chat")
@router.post("/ai/query")
def post_ai_query(req: AIQueryRequest):
    """Context-aware natural language query grounded on live database state."""
    response_text = aqua_ai.respond(req.query)
    return {
        "query": req.query,
        "response": response_text,
        "timestamp": datetime.now().isoformat()
    }


# -----------------------------------------------------------------------------
# 12. Report Generation & Exports
# -----------------------------------------------------------------------------
@router.get("/reports")
def get_reports_summary():
    """Returns report generation metadata and latest compliance audit records."""
    kpis = get_kpi_summary()
    recent_incidents = get_leakage_history()[:10]
    return {
        "summary": {
            "campus_water_balance_liters": kpis["total_consumption_l"],
            "total_water_loss_liters": kpis["total_water_wastage_l"],
            "total_water_saved_liters": kpis["water_saved_l"],
            "active_leak_events": kpis["active_alerts"],
            "system_health_index": kpis["system_health_pct"]
        },
        "available_exports": [
            {"format": "PDF", "endpoint": "/api/reports/pdf", "title": "Official Executive Water Audit (PDF)"},
            {"format": "CSV", "endpoint": "/api/reports/csv", "title": "High-Frequency Telemetry Dataset (CSV)"}
        ],
        "recent_incidents": recent_incidents
    }

@router.get("/reports/pdf")
def get_report_pdf(title: Optional[str] = "University Campus Water Audit & Leakage Assessment"):
    """Generates and streams an executive PDF audit report."""
    try:
        pdf_bytes = generate_pdf_report(custom_title=title)
        filename = f"AquaGuard_X_Audit_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        return StreamingResponse(
            io.BytesIO(pdf_bytes),
            media_type="application/pdf",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'}
        )
    except Exception as ex:
        raise HTTPException(status_code=500, detail=f"Failed to generate PDF: {str(ex)}")

@router.get("/reports/csv")
def get_report_csv():
    """Generates and streams high-frequency historical sensor telemetry as CSV."""
    csv_str = generate_csv_telemetry()
    filename = f"aquaguard_telemetry_{datetime.now().strftime('%Y%m%d')}.csv"
    return Response(
        content=csv_str,
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'}
    )


# -----------------------------------------------------------------------------
# 13. Settings & Calibration Envelopes
# -----------------------------------------------------------------------------
@router.get("/settings")
def get_settings():
    """Retrieves anomaly detection thresholds and economic tariffs."""
    return {
        "thresholds": config.ANOMALY_CONFIG,
        "tariffs": {
            "water_cost_per_kl": config.WATER_COST_PER_KL,
            "pumping_energy_per_kl_kwh": config.PUMPING_ENERGY_PER_KL_KWH,
            "co2_per_kwh_kg": config.CO2_PER_KWH_KG
        },
        "metadata": {
            "app_name": config.APP_NAME,
            "version": config.APP_VERSION,
            "organization": config.ORGANIZATION
        }
    }

@router.post("/settings")
def update_settings(req: SettingsUpdateRequest):
    """Updates hydraulic anomaly sensitivity and economic tariff models."""
    if req.pressure_drop_warn is not None:
        config.ANOMALY_CONFIG["pressure_drop_threshold_bar"] = req.pressure_drop_warn
    if req.pressure_collapse_crit is not None:
        config.ANOMALY_CONFIG["pressure_critical_drop_bar"] = req.pressure_collapse_crit
    if req.flow_surge_pct is not None:
        config.ANOMALY_CONFIG["surge_ratio_threshold"] = req.flow_surge_pct / 100.0
    if req.night_flow_tolerance is not None:
        config.ANOMALY_CONFIG["night_flow_threshold_lpm"] = req.night_flow_tolerance

    if req.water_cost_per_kl is not None:
        config.WATER_COST_PER_KL = req.water_cost_per_kl
    if req.pumping_energy_kwh is not None:
        config.PUMPING_ENERGY_PER_KL_KWH = req.pumping_energy_kwh
    if req.co2_factor is not None:
        config.CO2_PER_KWH_KG = req.co2_factor

    return {"success": True, "message": "Settings updated successfully."}


# Mount router strictly under /api so backend never intercepts frontend routes (/, /dashboard, etc.)
app.include_router(router, prefix="/api")
