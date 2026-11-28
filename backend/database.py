"""
AQUAGUARD X - Database Layer (Dual Mode: PostgreSQL & SQLite)
Provides persistence for telemetry, incidents, zones, sensors, valves, audit logs, and users.
Automatically connects to hosted PostgreSQL (Neon / Supabase) when DATABASE_URL is set,
with resilient SQLite fallback (including /tmp directory support for Vercel Serverless).
"""

import os
import sqlite3
import hashlib
import json
import csv
from datetime import datetime, timedelta
import random
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple
import config

# Try importing psycopg2 for PostgreSQL support
HAS_PSYCOPG2 = False
try:
    import psycopg2
    from psycopg2.extras import RealDictCursor
    HAS_PSYCOPG2 = True
except Exception:
    HAS_PSYCOPG2 = False

DATABASE_URL = os.environ.get("DATABASE_URL", "").strip()
IS_POSTGRES = bool(DATABASE_URL and (DATABASE_URL.startswith("postgres://") or DATABASE_URL.startswith("postgresql://")))

# Determine SQLite path: in Vercel serverless, root filesystem is read-only, so use /tmp
IS_VERCEL = bool(os.environ.get("VERCEL") or os.environ.get("AWS_LAMBDA_FUNCTION_NAME"))
if IS_VERCEL and not IS_POSTGRES:
    SQLITE_PATH = Path("/tmp") / "aquaguard_x.db"
else:
    SQLITE_PATH = config.DB_PATH


class DualConnectionWrapper:
    """
    Unified database connection wrapper providing standard dict-like row access,
    parameter substitution (? to %s for PostgreSQL), and consistent context management.
    """
    def __init__(self, raw_conn, is_postgres: bool):
        self.raw_conn = raw_conn
        self.is_postgres = is_postgres

    def cursor(self):
        if self.is_postgres:
            return DualCursorWrapper(self.raw_conn.cursor(cursor_factory=RealDictCursor), is_postgres=True)
        else:
            return DualCursorWrapper(self.raw_conn.cursor(), is_postgres=False)

    def commit(self):
        self.raw_conn.commit()

    def rollback(self):
        self.raw_conn.rollback()

    def close(self):
        self.raw_conn.close()

    def execute(self, sql: str, params: Tuple = ()):
        cur = self.cursor()
        cur.execute(sql, params)
        return cur

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type:
            self.rollback()
        else:
            self.commit()
        self.close()


class DualCursorWrapper:
    """
    Unified cursor wrapper translating '?' query placeholders into '%s' when running on Postgres.
    """
    def __init__(self, raw_cursor, is_postgres: bool):
        self.raw_cursor = raw_cursor
        self.is_postgres = is_postgres

    def execute(self, sql: str, params: Tuple = ()):
        if self.is_postgres:
            # Replace '?' with '%s' for psycopg2
            sql_pg = sql.replace("?", "%s")
            # Replace AUTOINCREMENT if present in DDL
            sql_pg = sql_pg.replace("INTEGER PRIMARY KEY AUTOINCREMENT", "SERIAL PRIMARY KEY")
            sql_pg = sql_pg.replace("IF NOT EXISTS", "IF NOT EXISTS")
            self.raw_cursor.execute(sql_pg, params)
        else:
            self.raw_cursor.execute(sql, params)
        return self

    def executemany(self, sql: str, seq_of_params):
        if self.is_postgres:
            sql_pg = sql.replace("?", "%s")
            self.raw_cursor.executemany(sql_pg, seq_of_params)
        else:
            self.raw_cursor.executemany(sql, seq_of_params)
        return self

    def fetchone(self):
        row = self.raw_cursor.fetchone()
        if row is None:
            return None
        if self.is_postgres:
            return dict(row)
        return row

    def fetchall(self):
        rows = self.raw_cursor.fetchall()
        if self.is_postgres:
            return [dict(r) for r in rows]
        return rows

    @property
    def lastrowid(self):
        if hasattr(self.raw_cursor, "lastrowid"):
            return self.raw_cursor.lastrowid
        return None

    def close(self):
        self.raw_cursor.close()


def get_connection() -> DualConnectionWrapper:
    """
    Returns an active database connection.
    If DATABASE_URL is configured, connects to PostgreSQL (Neon/Supabase).
    Otherwise falls back to SQLite.
    """
    if IS_POSTGRES and HAS_PSYCOPG2:
        url = DATABASE_URL
        if url.startswith("postgres://"):
            url = url.replace("postgres://", "postgresql://", 1)
        conn = psycopg2.connect(url)
        return DualConnectionWrapper(conn, is_postgres=True)
    else:
        # SQLite mode
        conn = sqlite3.connect(str(SQLITE_PATH), timeout=30.0)
        conn.row_factory = sqlite3.Row
        try:
            conn.execute("PRAGMA journal_mode = WAL")
            conn.execute("PRAGMA busy_timeout = 10000")
        except Exception:
            pass
        return DualConnectionWrapper(conn, is_postgres=False)


def hash_password(password: str) -> str:
    """Generates a secure SHA-256 hash for authentication."""
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def _extract_count(row):
    if row is None:
        return 0
    if isinstance(row, dict):
        return list(row.values())[0]
    try:
        return row[0]
    except Exception:
        return 0

def init_db():
    """Initializes tables and seeds initial campus data if not already populated."""
    conn = get_connection()
    cursor = conn.cursor()

    if conn.is_postgres:
        # PostgreSQL Schema
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id SERIAL PRIMARY KEY,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            full_name TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'operator',
            created_at TEXT NOT NULL
        )
        """)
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
            last_communication TEXT
        )
        """)
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS telemetry (
            id SERIAL PRIMARY KEY,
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
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS incidents (
            id SERIAL PRIMARY KEY,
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
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS audit_logs (
            id SERIAL PRIMARY KEY,
            timestamp TEXT NOT NULL,
            username TEXT NOT NULL,
            action TEXT NOT NULL,
            details TEXT
        )
        """)
    else:
        # SQLite Schema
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
            last_communication TEXT
        )
        """)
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
    count_users = _extract_count(cursor.fetchone())
    
    if count_users == 0:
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
    count_zones = _extract_count(cursor.fetchone())
    if count_zones == 0:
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
    count_valves = _extract_count(cursor.fetchone())
    if count_valves == 0:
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
    count_sensors = _extract_count(cursor.fetchone())
    if count_sensors == 0:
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

    # Seed Initial Telemetry
    cursor.execute("SELECT COUNT(*) FROM telemetry")
    count_telemetry = _extract_count(cursor.fetchone())
    if count_telemetry == 0:
        seed_historical_telemetry(cursor)

    conn.commit()
    conn.close()


def seed_historical_telemetry(cursor):
    """Generates 7 days of realistic baseline campus water telemetry."""
    now = datetime.now()
    records = []
    start_time = now - timedelta(days=7)

    for i in range(168):
        current_step_time = start_time + timedelta(hours=i)
        hour = current_step_time.hour
        iso_str = current_step_time.strftime("%Y-%m-%d %H:%M:%S")

        if 7 <= hour <= 9:
            diurnal = 1.35
        elif 12 <= hour <= 14:
            diurnal = 1.25
        elif 18 <= hour <= 21:
            diurnal = 1.40
        elif 1 <= hour <= 5:
            diurnal = 0.20
        else:
            diurnal = 0.90

        for zid, zdata in config.ZONES.items():
            base_f = zdata["base_flow_lpm"]
            nom_p = zdata["nominal_pressure_bar"]

            f_noise = random.uniform(-0.08, 0.08)
            p_noise = random.uniform(-0.04, 0.04)

            flow = round(base_f * diurnal * (1.0 + f_noise), 2)
            pressure = round(nom_p * (1.0 - (diurnal - 1.0) * 0.12) + p_noise, 2)
            temp = round(23.5 + 4.0 * ((hour - 4) / 12 if 4 <= hour <= 16 else (28 - hour) / 12), 1)

            is_anomaly = 0
            if (i == 48 and zid == "HOSTELS") or (i == 120 and zid == "BLK-B"):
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
    except Exception as ex:
        return False, f"Registration error: {str(ex)}"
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


# Auto-initialize database on import
init_db()
