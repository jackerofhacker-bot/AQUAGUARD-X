"""
AQUAGUARD X - System Configuration
AI-Powered Smart Water Leakage Detection and Management System
"""

import os
from pathlib import Path

# Base Paths
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)
DB_PATH = DATA_DIR / "aquaguard_x.db"
SAMPLE_DATA_PATH = DATA_DIR / "sample_sensor_data.csv"

# Application Metadata
APP_NAME = "AQUAGUARD X"
APP_TAGLINE = "Intelligent Industrial IoT & AI Water Leakage Management"
APP_VERSION = "2.4.0-ENTERPRISE"
ORGANIZATION = "Apex Metropolitan Smart University Campus"

# Financial & Conservation Economics
WATER_COST_PER_KL = 58.50       # INR (approx $0.70) per 1000 Liters (kL)
PUMPING_ENERGY_PER_KL_KWH = 0.45 # kWh consumed to lift/pump 1 kL
CO2_PER_KWH_KG = 0.82            # kg CO2 emitted per kWh of grid electricity

# UI Futuristic Industrial Theme Colors
COLORS = {
    "bg_dark": "#070D1E",
    "card_bg": "#0D1B3E",
    "card_border": "#1A2E66",
    "cyan_electric": "#00E5FF",
    "turquoise_neon": "#00FFC2",
    "blue_accent": "#2979FF",
    "blue_deep": "#0A2558",
    "green_success": "#00E676",
    "yellow_warning": "#FFD600",
    "red_critical": "#FF1744",
    "text_primary": "#E0F7FA",
    "text_muted": "#80DEEA",
    "text_dim": "#546E7A",
}

# University Campus Zones Configuration
ZONES = {
    "BLK-A": {
        "id": "BLK-A",
        "name": "Block A (Engineering & Tech)",
        "short_name": "Block A",
        "category": "Academic",
        "floors": 5,
        "base_flow_lpm": 65.0,
        "nominal_pressure_bar": 3.8,
        "max_flow_lpm": 130.0,
        "min_pressure_bar": 2.2,
        "max_pressure_bar": 4.6,
        "valve_id": "VALVE-BLK-A",
        "sensors": ["SEN-FL-01", "SEN-PR-01", "SEN-AC-01"],
        "coordinates": {"lat": 28.5451, "lng": 77.1926, "grid_x": 180, "grid_y": 140}
    },
    "BLK-B": {
        "id": "BLK-B",
        "name": "Block B (Sciences & Humanities)",
        "short_name": "Block B",
        "category": "Academic",
        "floors": 4,
        "base_flow_lpm": 55.0,
        "nominal_pressure_bar": 3.6,
        "max_flow_lpm": 110.0,
        "min_pressure_bar": 2.2,
        "max_pressure_bar": 4.5,
        "valve_id": "VALVE-BLK-B",
        "sensors": ["SEN-FL-02", "SEN-PR-02"],
        "coordinates": {"lat": 28.5458, "lng": 77.1935, "grid_x": 340, "grid_y": 140}
    },
    "BLK-C": {
        "id": "BLK-C",
        "name": "Block C (Administrative & Auditorium)",
        "short_name": "Block C",
        "category": "Administrative",
        "floors": 3,
        "base_flow_lpm": 40.0,
        "nominal_pressure_bar": 3.7,
        "max_flow_lpm": 90.0,
        "min_pressure_bar": 2.4,
        "max_pressure_bar": 4.5,
        "valve_id": "VALVE-BLK-C",
        "sensors": ["SEN-FL-03", "SEN-PR-03"],
        "coordinates": {"lat": 28.5465, "lng": 77.1920, "grid_x": 500, "grid_y": 140}
    },
    "LIB": {
        "id": "LIB",
        "name": "Central University Library",
        "short_name": "Library",
        "category": "Study & Common",
        "floors": 3,
        "base_flow_lpm": 30.0,
        "nominal_pressure_bar": 3.5,
        "max_flow_lpm": 70.0,
        "min_pressure_bar": 2.2,
        "max_pressure_bar": 4.4,
        "valve_id": "VALVE-LIB",
        "sensors": ["SEN-FL-04", "SEN-PR-04"],
        "coordinates": {"lat": 28.5442, "lng": 77.1942, "grid_x": 220, "grid_y": 280}
    },
    "LABS": {
        "id": "LABS",
        "name": "Laboratories & Research Complex",
        "short_name": "Laboratories",
        "category": "High-Precision Research",
        "floors": 4,
        "base_flow_lpm": 85.0,
        "nominal_pressure_bar": 4.1,
        "max_flow_lpm": 160.0,
        "min_pressure_bar": 2.8,
        "max_pressure_bar": 5.0,
        "valve_id": "VALVE-LABS",
        "sensors": ["SEN-FL-05", "SEN-PR-05", "SEN-AC-02"],
        "coordinates": {"lat": 28.5472, "lng": 77.1948, "grid_x": 420, "grid_y": 280}
    },
    "HOSTELS": {
        "id": "HOSTELS",
        "name": "Hostels & Residential Quarters",
        "short_name": "Hostels",
        "category": "Residential",
        "floors": 8,
        "base_flow_lpm": 140.0,
        "nominal_pressure_bar": 3.9,
        "max_flow_lpm": 260.0,
        "min_pressure_bar": 2.3,
        "max_pressure_bar": 4.8,
        "valve_id": "VALVE-HOSTEL",
        "sensors": ["SEN-FL-06", "SEN-PR-06"],
        "coordinates": {"lat": 28.5430, "lng": 77.1910, "grid_x": 160, "grid_y": 420}
    },
    "CANTEEN": {
        "id": "CANTEEN",
        "name": "Central Canteen & Food Courts",
        "short_name": "Canteen",
        "category": "Commercial Services",
        "floors": 2,
        "base_flow_lpm": 95.0,
        "nominal_pressure_bar": 3.5,
        "max_flow_lpm": 180.0,
        "min_pressure_bar": 2.1,
        "max_pressure_bar": 4.5,
        "valve_id": "VALVE-CANTEEN",
        "sensors": ["SEN-FL-07", "SEN-PR-07"],
        "coordinates": {"lat": 28.5438, "lng": 77.1960, "grid_x": 460, "grid_y": 420}
    }
}

# Master Supply Node
MASTER_NODE = {
    "id": "PUMP-CENTRAL",
    "name": "Central Reservoir & Primary Pump Station",
    "nominal_pressure_bar": 4.8,
    "total_inlet_flow_lpm": 510.0,
    "valve_id": "VALVE-MASTER",
    "grid_x": 320,
    "grid_y": 30
}

# AI Anomaly Detection Engine Parameters
ANOMALY_CONFIG = {
    "contamination": 0.05,
    "n_estimators": 120,
    "random_state": 42,
    "pressure_drop_threshold_bar": 0.75,     # Sudden drop > 0.75 Bar flags warning
    "pressure_critical_drop_bar": 1.25,      # Drop > 1.25 Bar flags critical burst
    "surge_ratio_threshold": 1.45,           # Flow > 145% of expected baseline
    "night_flow_threshold_lpm": 18.0,        # Flow above this between 02:00 - 05:00 is abnormal
    "confidence_min": 0.70
}

# MQTT Industrial IoT Configuration
MQTT_CONFIG = {
    "broker_host": os.getenv("MQTT_BROKER", "broker.hivemq.com"),
    "broker_port": int(os.getenv("MQTT_PORT", 1883)),
    "keepalive": 60,
    "client_id": "AQUAGUARD_X_CORE_SERVER",
    "topic_telemetry_prefix": "aquaguard/telemetry/",
    "topic_commands_prefix": "aquaguard/valves/control/",
    "topic_alerts": "aquaguard/alerts/broadcast",
    "use_mock_broker": True  # Clean fallback when no external broker is reachable
}

# FASTAPI API Gateway Configuration
API_CONFIG = {
    "host": "127.0.0.1",
    "port": 8000,
    "docs_url": "/docs"
}

