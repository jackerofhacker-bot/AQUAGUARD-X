export interface KPISummary {
  total_consumption_l: number;
  total_consumption_m3: number;
  current_flow_rate_lpm: number;
  total_leakage_incidents: number;
  total_water_wastage_l: number;
  active_loss_lpm: number;
  active_pipeline_zones: string;
  normal_zones_count: number;
  warning_zones_count: number;
  critical_zones_count: number;
  system_health_pct: number;
  water_saved_l: number;
  water_saved_m3: number;
  active_alerts: number;
  loss_metrics: LossMetrics;
  sensor_online_pct: number;
}

export interface LossMetrics {
  active_loss_lpm: number;
  daily_projected_loss_l: number;
  weekly_projected_loss_l: number;
  monthly_projected_loss_l: number;
  current_financial_loss_inr: number;
  daily_financial_loss_inr: number;
  weekly_financial_loss_inr: number;
  monthly_financial_loss_inr: number;
  pumping_energy_wasted_kwh: number;
  carbon_emissions_kg: number;
}

export interface Zone {
  zone_id: string;
  name: string;
  short_name: string;
  category: string;
  base_flow_lpm: number;
  nominal_pressure_bar: number;
  current_flow_lpm: number;
  current_pressure_bar: number;
  status: "NORMAL" | "WARNING" | "CRITICAL";
  leakage_detected: number;
  last_updated?: string;
  valve_status?: string;
  valve_position?: number;
}

export interface Sensor {
  sensor_id: string;
  zone_id: string;
  zone_name?: string;
  short_name?: string;
  sensor_type: string;
  location: string;
  flow_rate: number;
  pressure: number;
  battery_pct: number;
  rssi_dbm: number;
  status: "ONLINE" | "OFFLINE" | "CALIBRATING";
  last_communication?: string;
}

export interface AlertItem {
  id: number;
  timestamp: string;
  zone_id: string;
  short_name?: string;
  name?: string;
  sensor_id?: string;
  incident_type: string;
  severity: "CRITICAL" | "WARNING" | "NORMAL";
  flow_loss_rate_lpm: number;
  total_water_lost_l: number;
  estimated_financial_loss: number;
  anomaly_score: number;
  status: "ACTIVE" | "RESOLVED";
  is_confirmed?: number;
  explanation: string;
  recommendation: string;
}

export interface DigitalTwinNode {
  id: string;
  name: string;
  short_name?: string;
  type: "MASTER" | "ZONE";
  category?: string;
  x: number;
  y: number;
  status: string;
  is_leaking?: boolean;
  flow_lpm: number;
  base_flow_lpm?: number;
  pressure_bar: number;
  nominal_pressure_bar?: number;
  valve_id: string;
  valve_status?: string;
  valve_position?: number;
  floors?: number;
  leak_loss_lpm?: number;
}

export interface DigitalTwinEdge {
  from: string;
  to: string;
  is_primary: boolean;
  has_leak?: boolean;
}

export interface AnomalyDetectionResult {
  zone_id: string;
  anomaly_score: number;
  is_anomaly: boolean;
  is_confirmed: boolean;
  severity: "CRITICAL" | "WARNING" | "NORMAL";
  leak_status: string;
  flow_surge_pct: number;
  pressure_drop_bar: number;
  expected_flow_lpm: number;
  expected_pressure_bar: number;
  explanation: string;
  recommendation: string;
  valve_id: string;
}

export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  timestamp: string;
}
