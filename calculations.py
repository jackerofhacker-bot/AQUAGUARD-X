"""
AQUAGUARD X - Water Loss and Conservation Calculation Engine
High-precision hydraulic formulas, financial modeling, and ecological carbon analytics.
"""

from typing import Dict, Any, List
import config

def calculate_water_wastage_metrics(active_loss_lpm: float, total_cumulative_lost_l: float = 0.0) -> Dict[str, Any]:
    """
    Computes comprehensive loss rates, projections, financial impact, and carbon footprint.
    Clearly indicates simulated estimation versus metered cumulative data.
    """
    active_loss_lpm = max(0.0, float(active_loss_lpm))
    cumulative_lost_l = max(0.0, float(total_cumulative_lost_l))

    # Projections if current active leak rate were left unattended
    loss_per_hour_l = active_loss_lpm * 60.0
    daily_projected_loss_l = loss_per_hour_l * 24.0
    weekly_projected_loss_l = daily_projected_loss_l * 7.0
    monthly_projected_loss_l = daily_projected_loss_l * 30.0

    # Financial Cost (INR and USD estimate)
    cost_per_liter = config.WATER_COST_PER_KL / 1000.0
    
    current_financial_loss = cumulative_lost_l * cost_per_liter
    daily_projected_cost = daily_projected_loss_l * cost_per_liter
    weekly_projected_cost = weekly_projected_loss_l * cost_per_liter
    monthly_projected_cost = monthly_projected_loss_l * cost_per_liter

    # Energy and Carbon Footprint
    # Pumping energy wasted lifting/pressurizing lost water
    energy_wasted_kwh = (cumulative_lost_l / 1000.0) * config.PUMPING_ENERGY_PER_KL_KWH
    co2_emissions_kg = energy_wasted_kwh * config.CO2_PER_KWH_KG

    # Water Savings Benchmark (Automated Valve Cutoff vs Manual 4.5 hr Response)
    # Conventional campus manual detection latency: ~ 270 minutes (4.5 hours)
    # AquaGuard X automated isolation response latency: ~ 1 minute
    saved_liters_per_incident = max(0.0, active_loss_lpm * 269.0)
    saved_financial_per_incident = (saved_liters_per_incident / 1000.0) * config.WATER_COST_PER_KL

    return {
        "active_loss_lpm": round(active_loss_lpm, 2),
        "cumulative_lost_l": round(cumulative_lost_l, 1),
        "daily_projected_loss_l": round(daily_projected_loss_l, 1),
        "weekly_projected_loss_l": round(weekly_projected_loss_l, 1),
        "monthly_projected_loss_l": round(monthly_projected_loss_l, 1),
        
        # Financial
        "current_financial_loss_inr": round(current_financial_loss, 2),
        "current_financial_loss_usd": round(current_financial_loss / 84.0, 2),
        "daily_projected_cost_inr": round(daily_projected_cost, 2),
        "weekly_projected_cost_inr": round(weekly_projected_cost, 2),
        "monthly_projected_cost_inr": round(monthly_projected_cost, 2),
        
        # Ecological
        "energy_wasted_kwh": round(energy_wasted_kwh, 2),
        "co2_emissions_kg": round(co2_emissions_kg, 2),
        
        # Conservation & Automated Valve Protection Impact
        "potential_water_saved_l": round(saved_liters_per_incident, 1),
        "potential_cost_saved_inr": round(saved_financial_per_incident, 2),
        "response_time_comparison": "1 min (AquaGuard AI) vs 270 min (Manual Inspection)"
    }

def calculate_system_health(
    total_zones: int,
    normal_zones: int,
    warning_zones: int,
    critical_zones: int,
    online_sensors_pct: float
) -> float:
    """
    Computes overall campus hydraulic infrastructure health percentage (0.0 to 100.0%).
    """
    if total_zones <= 0:
        return 100.0
    
    # Base score from zone operational state
    zone_score = (
        (normal_zones * 1.0) +
        (warning_zones * 0.65) +
        (critical_zones * 0.10)
    ) / total_zones * 100.0

    # Composite with sensor availability (80% zones, 20% sensors)
    composite_health = (zone_score * 0.80) + (online_sensors_pct * 0.20)
    return round(max(5.0, min(100.0, composite_health)), 1)

