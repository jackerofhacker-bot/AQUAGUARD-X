"""
AQUAGUARD X - Database Layer (SQLite)
Handles persistence for telemetry, incidents, zones, sensors, valves, audit logs, and users.
"""

import sqlite3
import hashlib
import json
import csv
from datetime import datetime, timedelta
import random
from pathlib import Path
import config

# Graceful optional pandas support
try:
    import pandas as pd
    HAS_PANDAS = True
except Exception:
    HAS_PANDAS = False
    pd = None

DB_PATH = config.DB_PATH

def get_connection():
    """Returns an active SQLite connection with row factory and WAL mode enabled."""
    conn = sqlite3.connect(DB_PATH, timeout=30.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode = WAL")
    conn.execute("PRAGMA busy_timeout = 10000")
    return conn

def hash_password(password: str) -> str:
    """Generates a secure SHA-256 hash for authentication."""
    return hashlib.sha256(password.encode("utf-8")).hexdigest()

def init_db():
    """Initializes tables and seeds initial campus data if not already populated."""
    conn = get_connection()
    cursor = conn.cursor()

    # Users Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        full_name TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT 'operator',
        created_at TEXT NOT NULL
    )
    """)

    # Zones Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS zones (
        zone_id TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        short_name TEXT NOT NULL,
        category TEXT NOT NULL,
        base_flow_lpm REAL NOT NULL,
        nominal_pressure_bar REAL NOT NULL,
        current_flow_lpm REAL DEFAULT 0.0,
        current_pressure_bar REAL DEFAULT 0.0,
        status TEXT DEFAULT 'NORMAL',
        leakage_detected INTEGER DEFAULT 0,
        last_updated TEXT
    )
    """)

    # Sensors Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS sensors (
        sensor_id TEXT PRIMARY KEY,
        zone_id TEXT NOT NULL,
        sensor_type TEXT NOT NULL,
        location TEXT NOT NULL,
        flow_rate REAL DEFAULT 0.0,
        pressure REAL DEFAULT 0.0,
        battery_pct INTEGER DEFAULT 100,
        rssi_dbm INTEGER DEFAULT -65,
        status TEXT DEFAULT 'ONLINE',
        last_communication TEXT,
        FOREIGN KEY (zone_id) REFERENCES zones(zone_id)
    )
    """)

    # Telemetry Time-Series Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS telemetry (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT NOT NULL,
        zone_id TEXT NOT NULL,
        sensor_id TEXT NOT NULL,
        flow_rate_lpm REAL NOT NULL,
        pressure_bar REAL NOT NULL,
        temperature_c REAL DEFAULT 24.5,
        total_flow_l REAL DEFAULT 0.0,
        is_anomaly INTEGER DEFAULT 0
    )
    """)
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_telemetry_time ON telemetry(timestamp)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_telemetry_zone ON telemetry(zone_id)")

    # Incidents / Alerts Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS incidents (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT NOT NULL,
        zone_id TEXT NOT NULL,
        sensor_id TEXT NOT NULL,
        incident_type TEXT NOT NULL,
        severity TEXT NOT NULL,
        flow_loss_rate_lpm REAL DEFAULT 0.0,
        total_water_lost_l REAL DEFAULT 0.0,
        estimated_financial_loss REAL DEFAULT 0.0,
        anomaly_score REAL DEFAULT 0.0,
        status TEXT DEFAULT 'ACTIVE',
        is_confirmed INTEGER DEFAULT 0,
        explanation TEXT,
        recommendation TEXT
    )
    """)

    # Valves Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS valves (
        valve_id TEXT PRIMARY KEY,
        zone_id TEXT NOT NULL,
        name TEXT NOT NULL,
        status TEXT DEFAULT 'OPEN',
        position_pct INTEGER DEFAULT 100,
        mode TEXT DEFAULT 'AUTO',
        last_operated TEXT,
        operated_by TEXT DEFAULT 'SYSTEM'
    )
    """)

    # Audit Logs Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS audit_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT NOT NULL,
        username TEXT NOT NULL,
        action TEXT NOT NULL,
        details TEXT
    )
    """)

    conn.commit()

    # Seed Default Users
    cursor.execute("SELECT COUNT(*) FROM users")
    if cursor.fetchone()[0] == 0:
        now_str = datetime.now().isoformat()
        cursor.execute("""
        INSERT INTO users (username, password_hash, full_name, role, created_at)
        VALUES (?, ?, ?, ?, ?)
        """, ("admin", hash_password("aquaguard2026"), "System Administrator", "admin", now_str))
        cursor.execute("""
        INSERT INTO users (username, password_hash, full_name, role, created_at)
        VALUES (?, ?, ?, ?, ?)
        """, ("operator", hash_password("waterop123"), "Campus Facility Operator", "operator", now_str))
        cursor.execute("""
        INSERT INTO users (username, password_hash, full_name, role, created_at)
        VALUES (?, ?, ?, ?, ?)
        """, ("analyst", hash_password("analyst123"), "Water Conservation Analyst", "analyst", now_str))

    # Seed Zones
    cursor.execute("SELECT COUNT(*) FROM zones")
    if cursor.fetchone()[0] == 0:
        now_str = datetime.now().isoformat()
        for zid, zdata in config.ZONES.items():
            cursor.execute("""
            INSERT INTO zones (zone_id, name, short_name, category, base_flow_lpm, nominal_pressure_bar, current_flow_lpm, current_pressure_bar, status, leakage_detected, last_updated)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'NORMAL', 0, ?)
            """, (
                zid, zdata["name"], zdata["short_name"], zdata["category"],
                zdata["base_flow_lpm"], zdata["nominal_pressure_bar"],
                zdata["base_flow_lpm"] * 0.95, zdata["nominal_pressure_bar"],
                now_str
            ))

    # Seed Valves
    cursor.execute("SELECT COUNT(*) FROM valves")
    if cursor.fetchone()[0] == 0:
        now_str = datetime.now().isoformat()
        # Master Valve
        cursor.execute("""
        INSERT INTO valves (valve_id, zone_id, name, status, position_pct, mode, last_operated, operated_by)
        VALUES (?, ?, ?, 'OPEN', 100, 'AUTO', ?, 'SYSTEM_INIT')
        """, (config.MASTER_NODE["valve_id"], "MASTER", config.MASTER_NODE["name"], now_str))

        # Zone Valves
        for zid, zdata in config.ZONES.items():
            cursor.execute("""
            INSERT INTO valves (valve_id, zone_id, name, status, position_pct, mode, last_operated, operated_by)
            VALUES (?, ?, ?, 'OPEN', 100, 'AUTO', ?, 'SYSTEM_INIT')
            """, (zdata["valve_id"], zid, f"Isolation Valve - {zdata['short_name']}", now_str))

    # Seed Sensors
    cursor.execute("SELECT COUNT(*) FROM sensors")
    if cursor.fetchone()[0] == 0:
        now_str = datetime.now().isoformat()
        sensor_list = [
            ("SEN-FL-01", "BLK-A", "Ultrasonic Flow Meter", "Block A Main Inflow Riser", 64.2, 3.82, 98, -62),
            ("SEN-PR-01", "BLK-A", "Piezoelectric Pressure", "Block A 3rd Floor Header", 0.0, 3.75, 94, -68),
            ("SEN-AC-01", "BLK-A", "Acoustic Leak Sensor", "Block A Underground Trunk", 0.0, 0.0, 91, -72),
            ("SEN-FL-02", "BLK-B", "Ultrasonic Flow Meter", "Block B Inflow Line", 52.8, 3.61, 96, -64),
            ("SEN-PR-02", "BLK-B", "Piezoelectric Pressure", "Block B Rooftop Tank Inlet", 0.0, 3.58, 92, -67),
            ("SEN-FL-03", "BLK-C", "Electromagnetic Flow", "Block C Admin Junction", 38.4, 3.68, 99, -58),
            ("SEN-PR-03", "BLK-C", "Piezoelectric Pressure", "Block C Basement Manifold", 0.0, 3.72, 95, -60),
            ("SEN-FL-04", "LIB", "Ultrasonic Flow Meter", "Library HVAC & Domestic Riser", 29.1, 3.48, 97, -65),
            ("SEN-PR-04", "LIB", "Piezoelectric Pressure", "Library West Wing Gauge", 0.0, 3.52, 93, -69),
            ("SEN-FL-05", "LABS", "Electromagnetic Flow", "Research Labs Dedicated Main", 86.5, 4.12, 100, -55),
            ("SEN-PR-05", "LABS", "Piezoelectric Pressure", "Cleanroom High Pressure Loop", 0.0, 4.08, 97, -59),
            ("SEN-AC-02", "LABS", "Acoustic Leak Sensor", "Solvent & Acid Neutral Line", 0.0, 0.0, 89, -74),
            ("SEN-FL-06", "HOSTELS", "Dual Ultrasonic Flow", "Hostel Quad Primary Trunk", 138.5, 3.88, 95, -63),
            ("SEN-PR-06", "HOSTELS", "Piezoelectric Pressure", "Hostel Water Tower Manifold", 0.0, 3.84, 91, -70),
            ("SEN-FL-07", "CANTEEN", "Electromagnetic Flow", "Canteen Kitchen & Wash Supply", 94.2, 3.54, 96, -61),
            ("SEN-PR-07", "CANTEEN", "Piezoelectric Pressure", "Canteen Steam Boiler Inlet", 0.0, 3.49, 93, -66),
        ]
        for s in sensor_list:
            cursor.execute("""
            INSERT INTO sensors (sensor_id, zone_id, sensor_type, location, flow_rate, pressure, battery_pct, rssi_dbm, status, last_communication)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'ONLINE', ?)
            """, (s[0], s[1], s[2], s[3], s[4], s[5], s[6], s[7], now_str))

    # Seed Initial Telemetry (Past 7 days hourly readings for ML baseline & charts)
    cursor.execute("SELECT COUNT(*) FROM telemetry")
    if cursor.fetchone()[0] == 0:
        seed_historical_telemetry(cursor)

    conn.commit()
    conn.close()

def seed_historical_telemetry(cursor):
    """Generates 7 days of realistic baseline campus water telemetry."""
    print("Seeding realistic historical telemetry...")
    now = datetime.now()
    records = []
    
    # 7 days * 24 hours = 168 intervals
    start_time = now - timedelta(days=7)
    
    for i in range(168):
        current_step_time = start_time + timedelta(hours=i)
        hour = current_step_time.hour
        iso_str = current_step_time.strftime("%Y-%m-%d %H:%M:%S")

        # Diurnal pattern multiplier
        if 7 <= hour <= 9:
            diurnal = 1.35  # Morning peak
        elif 12 <= hour <= 14:
            diurnal = 1.25  # Lunch peak
        elif 18 <= hour <= 21:
            diurnal = 1.40  # Evening peak
        elif 1 <= hour <= 5:
            diurnal = 0.20  # Night baseline
        else:
            diurnal = 0.90  # Normal business daytime

        for zid, zdata in config.ZONES.items():
            base_f = zdata["base_flow_lpm"]
            nom_p = zdata["nominal_pressure_bar"]

            # Add natural fluctuations
            f_noise = random.uniform(-0.08, 0.08)
            p_noise = random.uniform(-0.04, 0.04)

            flow = round(base_f * diurnal * (1.0 + f_noise), 2)
            pressure = round(nom_p * (1.0 - (diurnal - 1.0) * 0.12) + p_noise, 2)
            temp = round(23.5 + 4.0 * ((hour - 4) / 12 if 4 <= hour <= 16 else (28 - hour) / 12), 1)

            # Insert deliberate historical anomalies 3 days ago and yesterday for training/demo
            is_anomaly = 0
            if (i == 48 and zid == "HOSTELS") or (i == 120 and zid == "BLK-B"):
                # Burst anomaly: high flow, sudden pressure plunge
                flow = round(flow * 1.85, 2)
                pressure = round(pressure * 0.55, 2)
                is_anomaly = 1

            records.append((
                iso_str, zid, zdata["sensors"][0], flow, pressure, temp, flow * 60, is_anomaly
            ))

    cursor.executemany("""
    INSERT INTO telemetry (timestamp, zone_id, sensor_id, flow_rate_lpm, pressure_bar, temperature_c, total_flow_l, is_anomaly)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, records)

    # Export a copy to data/sample_sensor_data.csv for inspection
    fieldnames = ["timestamp", "zone_id", "sensor_id", "flow_rate_lpm", "pressure_bar", "temperature_c", "total_flow_l", "is_anomaly"]
    if HAS_PANDAS and pd is not None:
        df = pd.DataFrame(records, columns=fieldnames)
        df.to_csv(config.SAMPLE_DATA_PATH, index=False)
    else:
        with open(config.SAMPLE_DATA_PATH, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(fieldnames)
            writer.writerows(records)

def authenticate_user(username, password):
    """Verifies credentials."""
    conn = get_connection()
    cursor = conn.cursor()
    pwd_hash = hash_password(password)
    cursor.execute("SELECT * FROM users WHERE username = ? AND password_hash = ?", (username, pwd_hash))
    user = cursor.fetchone()
    conn.close()
    if user:
        return dict(user)
    return None

def register_user(username, password, full_name, role="operator"):
    """Registers a new authorized platform user."""
    conn = get_connection()
    cursor = conn.cursor()
    pwd_hash = hash_password(password)
    now_str = datetime.now().isoformat()
    try:
        cursor.execute("""
        INSERT INTO users (username, password_hash, full_name, role, created_at)
        VALUES (?, ?, ?, ?, ?)
        """, (username, pwd_hash, full_name, role, now_str))
        conn.commit()
        return True, "User registered successfully."
    except sqlite3.IntegrityError:
        return False, "Username already exists."
    finally:
        conn.close()

def log_audit(username: str, action: str, details: str = ""):
    """Records security and operational actions."""
    conn = get_connection()
    cursor = conn.cursor()
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute("""
    INSERT INTO audit_logs (timestamp, username, action, details)
    VALUES (?, ?, ?, ?)
    """, (now_str, username, action, details))
    conn.commit()
    conn.close()

# Auto-initialize database on module import
init_db()
