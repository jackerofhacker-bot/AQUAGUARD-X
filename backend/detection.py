"""
AQUAGUARD X - Detection Service
Orchestrates anomaly detection across all campus zones and manages incident lifecycle.
"""

from datetime import datetime
import json
from typing import Dict, List, Any, Optional
import config
from backend.database import get_connection
from ai.anomaly_model import anomaly_engine

def evaluate_and_record_incident(
    zone_id: str,
    sensor_id: str,
    flow_rate: float,
    pressure: float,
    hour: Optional[int] = None
) -> Dict[str, Any]:
    """
    Evaluates current reading and persists incident if abnormal.
    Returns the anomaly analysis result.
    """
    if hour is None:
        hour = datetime.now().hour

    analysis = anomaly_engine.evaluate_reading(zone_id, flow_rate, pressure, hour)

    conn = get_connection()
    cursor = conn.cursor()
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Update zone current reading and status
    new_zone_status = analysis["severity"]
    has_leak = 1 if analysis["is_anomaly"] else 0
    cursor.execute("""
    UPDATE zones
    SET current_flow_lpm = ?, current_pressure_bar = ?, status = ?, leakage_detected = ?, last_updated = ?
    WHERE zone_id = ?
    """, (round(flow_rate, 2), round(pressure, 2), new_zone_status, has_leak, now_str, zone_id))

    # Also log to telemetry table
    total_flow_min = flow_rate * 1.0  # incremental minute
    cursor.execute("""
    INSERT INTO telemetry (timestamp, zone_id, sensor_id, flow_rate_lpm, pressure_bar, temperature_c, total_flow_l, is_anomaly)
    VALUES (?, ?, ?, ?, ?, 24.0, ?, ?)
    """, (now_str, zone_id, sensor_id, round(flow_rate, 2), round(pressure, 2), round(total_flow_min, 2), has_leak))

    if analysis["is_anomaly"]:
        # Calculate water loss rate: difference between actual flow and diurnal expected flow
        surplus_loss_rate = max(0.0, flow_rate - analysis["expected_flow_lpm"])
        if surplus_loss_rate == 0.0 and analysis["pressure_drop_bar"] > 0.5:
            # Local pipe loss estimate based on orifice equation approximation
            surplus_loss_rate = round(analysis["pressure_drop_bar"] * 25.0, 1)

        # Check if an active incident already exists for this zone
        cursor.execute("""
        SELECT id, total_water_lost_l, estimated_financial_loss FROM incidents
        WHERE zone_id = ? AND status = 'ACTIVE'
        ORDER BY id DESC LIMIT 1
        """, (zone_id,))
        existing = cursor.fetchone()

        if existing:
            incident_id = existing["id"]
            # Increment water lost (assuming ~1 minute elapsed per tick)
            updated_lost = existing["total_water_lost_l"] + surplus_loss_rate
            updated_cost = (updated_lost / 1000.0) * config.WATER_COST_PER_KL

            cursor.execute("""
            UPDATE incidents
            SET severity = ?, flow_loss_rate_lpm = ?, total_water_lost_l = ?,
                estimated_financial_loss = ?, anomaly_score = ?, is_confirmed = ?,
                explanation = ?, recommendation = ?
            WHERE id = ?
            """, (
                analysis["severity"], round(surplus_loss_rate, 2), round(updated_lost, 2),
                round(updated_cost, 2), analysis["anomaly_score"],
                1 if analysis["is_confirmed"] else 0,
                analysis["explanation"], analysis["recommendation"], incident_id
            ))
            analysis["incident_id"] = incident_id
            analysis["total_water_lost_l"] = round(updated_lost, 2)
            analysis["estimated_cost"] = round(updated_cost, 2)
        else:
            initial_cost = (surplus_loss_rate / 1000.0) * config.WATER_COST_PER_KL
            cursor.execute("""
            INSERT INTO incidents (
                timestamp, zone_id, sensor_id, incident_type, severity,
                flow_loss_rate_lpm, total_water_lost_l, estimated_financial_loss,
                anomaly_score, status, is_confirmed, explanation, recommendation
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'ACTIVE', ?, ?, ?)
            """, (
                now_str, zone_id, sensor_id, analysis["leak_status"], analysis["severity"],
                round(surplus_loss_rate, 2), round(surplus_loss_rate, 2), round(initial_cost, 2),
                analysis["anomaly_score"], 1 if analysis["is_confirmed"] else 0,
                analysis["explanation"], analysis["recommendation"]
            ))
            analysis["incident_id"] = cursor.lastrowid
            analysis["total_water_lost_l"] = round(surplus_loss_rate, 2)
            analysis["estimated_cost"] = round(initial_cost, 2)
    else:
        # Check if zone had an active incident that now normalized
        cursor.execute("""
        UPDATE incidents
        SET status = 'RESOLVED'
        WHERE zone_id = ? AND status = 'ACTIVE'
        """, (zone_id,))

    conn.commit()
    conn.close()
    return analysis

def get_active_incidents() -> List[Dict[str, Any]]:
    """Retrieves all currently active or investigating incidents."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT i.*, z.name as zone_name, z.short_name
    FROM incidents i
    JOIN zones z ON i.zone_id = z.zone_id
    WHERE i.status IN ('ACTIVE', 'INVESTIGATING')
    ORDER BY i.severity DESC, i.id DESC
    """)
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def get_all_incidents(limit: int = 50) -> List[Dict[str, Any]]:
    """Retrieves incident log history."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT i.*, z.name as zone_name, z.short_name
    FROM incidents i
    JOIN zones z ON i.zone_id = z.zone_id
    ORDER BY i.id DESC LIMIT ?
    """, (limit,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def resolve_incident(incident_id: int, resolved_by: str = "Operator"):
    """Marks an incident as resolved."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE incidents SET status = 'RESOLVED' WHERE id = ?", (incident_id,))
    cursor.execute("""
    INSERT INTO audit_logs (timestamp, username, action, details)
    VALUES (?, ?, 'RESOLVE_INCIDENT', ?)
    """, (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), resolved_by, f"Incident #{incident_id} marked resolved."))
    conn.commit()
    conn.close()

