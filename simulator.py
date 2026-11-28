"""
AQUAGUARD X - Realistic IoT Sensor & Hydraulic Network Simulator
Simulates multi-zone campus hydraulic dynamics, diurnal variations,
and realistic water burst, pressure collapse, and night-flow leakage scenarios.
"""

import random
from datetime import datetime
from typing import Dict, Any, List, Optional
import config
from backend.database import get_connection
from backend.detection import evaluate_and_record_incident

class CampusHydraulicSimulator:
    def __init__(self):
        self.current_scenario = "NORMAL"
        self.step_counter = 0

    def step(self, scenario: str = "NORMAL") -> Dict[str, Any]:
        """
        Executes a single simulation tick across all 7 campus zones.
        scenarios:
          - 'NORMAL': Regular diurnal flow with natural physical variance.
          - 'LEAK_BURST_BLOCK_A': Critical pipe rupture in Block A (flow surge, pressure drop).
          - 'PRESSURE_DROP_HOSTEL': Moderate night-flow / fixture leak in Hostels.
          - 'LABS_WATER_HAMMER': High pressure transient surge in Laboratories.
        """
        self.current_scenario = scenario
        self.step_counter += 1
        now = datetime.now()
        hour = now.hour
        
        # Diurnal consumption factor
        if 7 <= hour <= 9 or 18 <= hour <= 21:
            diurnal_mult = 1.35
        elif 1 <= hour <= 5:
            diurnal_mult = 0.20
        else:
            diurnal_mult = 0.95

        results = {}
        # Pre-fetch valve states to avoid holding connection during incident evaluations
        valves_dict = {}
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT zone_id, status, position_pct FROM valves")
            for row in cursor.fetchall():
                valves_dict[row["zone_id"]] = {"status": row["status"], "position_pct": row["position_pct"]}

        for zid, zdata in config.ZONES.items():
            base_f = zdata["base_flow_lpm"]
            nom_p = zdata["nominal_pressure_bar"]

            # Baseline flow & pressure with slight sensor jitter
            flow = base_f * diurnal_mult * (1.0 + random.uniform(-0.06, 0.06))
            pressure = nom_p * (1.0 + random.uniform(-0.03, 0.03))

            # Check if valve is closed or throttled
            valve_info = valves_dict.get(zid)
            if valve_info:
                if valve_info["status"] == "CLOSED" or valve_info["position_pct"] == 0:
                    flow = 0.0
                    pressure = nom_p * 0.15  # residual static head
                elif valve_info["position_pct"] < 100:
                    throttle_factor = valve_info["position_pct"] / 100.0
                    flow *= throttle_factor
                    pressure *= (0.7 + 0.3 * throttle_factor)

            # Scenario Injections
            if scenario == "LEAK_BURST_BLOCK_A" and zid == "BLK-A":
                # Severe rupture: flow surges dramatically, pressure plunges
                flow = zdata["max_flow_lpm"] * 1.15
                pressure = max(1.1, nom_p * 0.45)
            elif scenario == "PRESSURE_DROP_HOSTEL" and zid == "HOSTELS":
                # Continuous leak: moderate pressure attenuation, sustained above normal flow
                flow = base_f * 1.55
                pressure = max(1.8, nom_p * 0.68)
            elif scenario == "LABS_WATER_HAMMER" and zid == "LABS":
                # Pressure spike
                flow = base_f * 0.70
                pressure = nom_p * 1.38

            flow = round(max(0.0, flow), 2)
            pressure = round(max(0.1, pressure), 2)

            # Update primary sensor reading
            primary_sensor = zdata["sensors"][0]
            with get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                UPDATE sensors
                SET flow_rate = ?, pressure = ?, last_communication = ?
                WHERE sensor_id = ?
                """, (flow, pressure, now.strftime("%Y-%m-%d %H:%M:%S"), primary_sensor))
                conn.commit()

            # Run AI Anomaly Detection & Incident Recording
            analysis = evaluate_and_record_incident(
                zone_id=zid,
                sensor_id=primary_sensor,
                flow_rate=flow,
                pressure=pressure,
                hour=hour
            )
            results[zid] = analysis

        return {
            "scenario": scenario,
            "timestamp": now.strftime("%Y-%m-%d %H:%M:%S"),
            "step": self.step_counter,
            "zone_evaluations": results
        }

    def reset(self):
        """Resets all campus zones and valves to nominal state."""
        conn = get_connection()
        cursor = conn.cursor()
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Reset all valves to OPEN (100%)
        cursor.execute("""
        UPDATE valves
        SET status = 'OPEN', position_pct = 100, mode = 'AUTO', last_operated = ?, operated_by = 'SIM_RESET'
        """, (now_str,))

        # Reset all zones to NORMAL
        for zid, zdata in config.ZONES.items():
            cursor.execute("""
            UPDATE zones
            SET status = 'NORMAL', leakage_detected = 0,
                current_flow_lpm = ?, current_pressure_bar = ?, last_updated = ?
            WHERE zone_id = ?
            """, (zdata["base_flow_lpm"], zdata["nominal_pressure_bar"], now_str, zid))

            # Reset primary sensor
            cursor.execute("""
            UPDATE sensors
            SET flow_rate = ?, pressure = ?, status = 'ONLINE', last_communication = ?
            WHERE sensor_id = ?
            """, (zdata["base_flow_lpm"], zdata["nominal_pressure_bar"], now_str, zdata["sensors"][0]))

        # Mark active incidents as RESOLVED
        cursor.execute("UPDATE incidents SET status = 'RESOLVED' WHERE status = 'ACTIVE'")

        conn.commit()
        conn.close()
        self.current_scenario = "NORMAL"

# Global singleton
simulator = CampusHydraulicSimulator()
