"""
AQUAGUARD X - Smart Alert and Notification Service
Manages real-time alert broadcasts, priority categorization, and color coding.
"""

from datetime import datetime
from typing import Dict, Any, List
from backend.database import get_connection

SEVERITY_COLORS = {
    "NORMAL": {"bg": "rgba(0, 230, 118, 0.12)", "border": "#00E676", "text": "#00E676", "badge": "🟢 NORMAL"},
    "WARNING": {"bg": "rgba(255, 214, 0, 0.12)", "border": "#FFD600", "text": "#FFD600", "badge": "🟡 WARNING"},
    "CRITICAL": {"bg": "rgba(255, 23, 68, 0.15)", "border": "#FF1744", "text": "#FF1744", "badge": "🔴 CRITICAL"},
    "OFFLINE": {"bg": "rgba(120, 144, 156, 0.15)", "border": "#78909C", "text": "#B0BEC5", "badge": "⚪ OFFLINE"},
}

def get_color_scheme(severity: str) -> Dict[str, str]:
    """Returns color specifications for given incident severity."""
    return SEVERITY_COLORS.get(severity.upper(), SEVERITY_COLORS["NORMAL"])

def create_system_notification(
    title: str,
    message: str,
    severity: str = "WARNING",
    zone_id: str = "CAMPUS"
) -> Dict[str, Any]:
    """Creates a structured notification object."""
    return {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "title": title,
        "message": message,
        "severity": severity,
        "zone_id": zone_id,
        "color": get_color_scheme(severity)
    }

def get_recent_alerts(limit: int = 20) -> List[Dict[str, Any]]:
    """Retrieves list of recent incidents formatted as notifications."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT i.*, z.short_name, z.name as zone_name
    FROM incidents i
    JOIN zones z ON i.zone_id = z.zone_id
    ORDER BY i.id DESC
    LIMIT ?
    """, (limit,))
    rows = cursor.fetchall()
    conn.close()

    alerts = []
    for r in rows:
        d = dict(r)
        d["color"] = get_color_scheme(d["severity"])
        alerts.append(d)
    return alerts

