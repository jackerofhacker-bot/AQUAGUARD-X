"""
AQUAGUARD X - FastAPI REST API Backend
Provides industrial IoT data endpoints, valve telemetry and control,
AI anomaly evaluation, and live simulation triggers.
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Dict, List, Any, Optional
from datetime import datetime

import config
from backend.database import get_connection, log_audit
from backend.analytics import get_kpi_summary, get_zone_status_table, get_leakage_history
from backend.detection import get_active_incidents, resolve_incident, evaluate_and_record_incident
from ai.assistant import aqua_ai
from sensors.simulator import simulator
from sensors.mqtt_client import mqtt_gateway

app = FastAPI(
    title=f"{config.APP_NAME} REST API",
    description="Industrial IoT Smart Water Leakage Detection & Autonomous Valve Control Platform",
    version=config.APP_VERSION,
    docs_url=config.API_CONFIG["docs_url"]
)

# Enable CORS for cross-origin web clients / mobile dashboards
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic Request Models
class ValveControlRequest(BaseModel):
    action: str = Field(..., description="Action: OPEN, CLOSE, or THROTTLE")
    position_pct: Optional[int] = Field(100, ge=0, le=100, description="Valve open percentage (0-100)")
    operator: Optional[str] = Field("API_USER", description="Username or system authorizing action")

class AIQueryRequest(BaseModel):
    query: str = Field(..., description="Natural language question for AQUA AI")

class SimulationStepRequest(BaseModel):
    scenario: str = Field("NORMAL", description="NORMAL, LEAK_BURST_BLOCK_A, PRESSURE_DROP_HOSTEL, LABS_WATER_HAMMER")

# API Endpoints
@app.get("/api/health")
def get_health():
    """System health check and version metadata."""
    kpis = get_kpi_summary()
    return {
        "status": "ONLINE",
        "app": config.APP_NAME,
        "version": config.APP_VERSION,
        "timestamp": datetime.now().isoformat(),
        "system_health_pct": kpis["system_health_pct"],
        "active_alerts": kpis["active_alerts"]
    }

@app.get("/api/zones")
def get_all_zones():
    """Retrieves all campus pipeline zones with live telemetry and valve status."""
    return {"zones": get_zone_status_table()}

@app.get("/api/zones/{zone_id}")
def get_zone_details(zone_id: str):
    """Retrieves specific zone details and real-time sensor metrics."""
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
        "valve": dict(valve) if valve else None
    }

@app.get("/api/telemetry/live")
def get_live_telemetry():
    """Returns latest sensor readings across all zones."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT s.sensor_id, s.zone_id, z.name as zone_name, s.sensor_type,
           s.flow_rate, s.pressure, s.battery_pct, s.status, s.last_communication
    FROM sensors s
    JOIN zones z ON s.zone_id = z.zone_id
    ORDER BY s.sensor_id ASC
    """)
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return {"telemetry": rows, "count": len(rows)}

@app.get("/api/incidents/active")
def get_active_incident_feed():
    """Retrieves all currently active leakage incidents and anomaly flags."""
    incidents = get_active_incidents()
    return {"active_incidents": incidents, "count": len(incidents)}

@app.get("/api/incidents/history")
def get_incident_history(limit: int = 50):
    """Retrieves historical leakage incidents."""
    return {"incidents": get_leakage_history()[:limit]}

@app.post("/api/incidents/{incident_id}/resolve")
def post_resolve_incident(incident_id: int, operator: str = "Operator"):
    """Marks an active incident as resolved."""
    resolve_incident(incident_id, resolved_by=operator)
    return {"success": True, "message": f"Incident #{incident_id} marked as resolved."}

@app.post("/api/valves/{valve_id}/control")
def control_valve(valve_id: str, req: ValveControlRequest):
    """Actuates motorized valve with safety checks."""
    action = req.action.upper()
    if action not in ["OPEN", "CLOSE", "THROTTLE"]:
        raise HTTPException(status_code=400, detail="Action must be OPEN, CLOSE, or THROTTLE.")

    position = 100 if action == "OPEN" else (0 if action == "CLOSE" else req.position_pct)
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM valves WHERE valve_id = ?", (valve_id,))
    v = cursor.fetchone()
    if not v:
        conn.close()
        raise HTTPException(status_code=404, detail=f"Valve '{valve_id}' not found.")

    cursor.execute("""
    UPDATE valves
    SET status = ?, position_pct = ?, last_operated = ?, operated_by = ?
    WHERE valve_id = ?
    """, (action, position, now_str, req.operator, valve_id))
    conn.commit()
    conn.close()

    # Publish MQTT command
    mqtt_gateway.publish_valve_command(valve_id, action, position)
    log_audit(req.operator, "VALVE_CONTROL", f"Actuated {valve_id} to {action} ({position}%)")

    return {
        "success": True,
        "valve_id": valve_id,
        "new_status": action,
        "position_pct": position,
        "timestamp": now_str
    }

@app.post("/api/ai/query")
def query_ai_assistant(req: AIQueryRequest):
    """Conversational AI query grounded on real-time database state."""
    response_text = aqua_ai.respond(req.query)
    return {
        "query": req.query,
        "response": response_text,
        "timestamp": datetime.now().isoformat()
    }

@app.get("/api/analytics/summary")
def get_analytics():
    """Retrieves operational KPIs, water wastage, and conservation metrics."""
    return get_kpi_summary()

@app.post("/api/simulation/step")
def trigger_simulation_step(req: SimulationStepRequest):
    """Executes a live simulation tick for hackathon demonstration."""
    result = simulator.step(req.scenario)
    return {"success": True, "result": result}

@app.post("/api/simulation/reset")
def trigger_simulation_reset():
    """Resets simulation and clears active incidents."""
    simulator.reset()
    return {"success": True, "message": "Simulation reset to nominal campus state."}

