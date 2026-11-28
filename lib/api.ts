import {
  KPISummary,
  Zone,
  Sensor,
  AlertItem,
  DigitalTwinNode,
  DigitalTwinEdge,
  AnomalyDetectionResult,
} from "./types";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "";

async function fetcher<T>(url: string, options?: RequestInit): Promise<T> {
  const fullUrl = `${API_BASE}${url}`;
  const res = await fetch(fullUrl, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...(options?.headers || {}),
    },
    cache: "no-store",
  });

  if (!res.ok) {
    const errorText = await res.text();
    throw new Error(`API error (${res.status}): ${errorText}`);
  }

  return res.json();
}

// -----------------------------------------------------------------------------
// Core API Calls
// -----------------------------------------------------------------------------

export async function fetchHealth() {
  return fetcher<{
    status: string;
    app: string;
    version: string;
    database: string;
    timestamp: string;
    system_health_pct: number;
    active_alerts: number;
  }>("/api/health");
}

export async function fetchDashboard() {
  return fetcher<{
    kpis: KPISummary;
    loss_metrics: any;
    zones: Zone[];
    recent_alerts: AlertItem[];
    hourly_chart: Array<{ time: string; total_flow: number; [key: string]: any }>;
    timestamp: string;
  }>("/api/dashboard");
}

export async function fetchSensors() {
  return fetcher<{
    sensors: Sensor[];
    stats: {
      total_sensors: number;
      online_sensors: number;
      offline_sensors: number;
      average_battery_pct: number;
      average_rssi_dbm: number;
      coverage_pct: number;
    };
  }>("/api/sensors");
}

export async function fetchMonitoring() {
  return fetcher<{
    zones: Zone[];
    active_incidents: AlertItem[];
    digital_twin: {
      master: any;
      nodes: DigitalTwinNode[];
      edges: DigitalTwinEdge[];
    };
    timestamp: string;
  }>("/api/monitoring");
}

export async function fetchAlerts(status?: string, severity?: string) {
  const params = new URLSearchParams();
  if (status) params.set("status", status);
  if (severity) params.set("severity", severity);
  return fetcher<{
    alerts: AlertItem[];
    counts: {
      critical: number;
      warning: number;
      resolved: number;
      total: number;
    };
  }>(`/api/alerts?${params.toString()}`);
}

export async function fetchAnalytics() {
  return fetcher<{
    kpis: KPISummary;
    loss_metrics: any;
    daily_chart: Array<{ day: string; total_liters: number; [key: string]: any }>;
    weekly_chart: Array<{ week: string; zone_name: string; consumption_m3: number }>;
    monthly_chart: Array<{ month: string; consumption_m3: number; cost_inr: number }>;
    roi_benchmark: {
      manual_response_time_min: number;
      automated_response_time_min: number;
      water_saved_per_incident_liters: number;
      cost_saved_per_incident_inr: number;
      roi_summary: string;
    };
    tariffs: {
      water_cost_per_kl_inr: number;
      pumping_energy_kwh_per_kl: number;
      co2_factor_kg_per_kwh: number;
    };
  }>("/api/analytics");
}

export async function fetchZones() {
  return fetcher<{ zones: Zone[] }>("/api/zones");
}

export async function fetchReports() {
  return fetcher<{
    summary: {
      campus_water_balance_liters: number;
      total_water_loss_liters: number;
      total_water_saved_liters: number;
      active_leak_events: number;
      system_health_index: number;
    };
    available_exports: Array<{ format: string; endpoint: string; title: string }>;
    recent_incidents: AlertItem[];
  }>("/api/reports");
}

export async function detectLeakage(
  zone_id: string,
  flow_rate: number,
  pressure: number,
  hour?: number
): Promise<AnomalyDetectionResult> {
  return fetcher<AnomalyDetectionResult>("/api/detect-leakage", {
    method: "POST",
    body: JSON.stringify({ zone_id, flow_rate, pressure, hour }),
  });
}

export async function simulateSensor(scenario: string) {
  return fetcher<{
    success: boolean;
    scenario: string;
    simulation_result: any;
    system_health_pct: number;
    active_alerts: number;
  }>("/api/simulate-sensor", {
    method: "POST",
    body: JSON.stringify({ scenario }),
  });
}

export async function resetSimulation() {
  return fetcher<{ success: boolean; message: string }>("/api/simulate-reset", {
    method: "POST",
  });
}

export async function controlValve(
  valve_id: string,
  action: "OPEN" | "CLOSE" | "THROTTLE",
  position_pct: number = 100,
  operator: string = "NextJS_Operator"
) {
  return fetcher<{
    success: boolean;
    valve_id: string;
    new_status: string;
    position_pct: number;
    timestamp: string;
  }>(`/api/valves/${valve_id}/control`, {
    method: "POST",
    body: JSON.stringify({ action, position_pct, operator }),
  });
}

export async function emergencyMasterShutdown(operator: string = "Admin_NextJS") {
  return fetcher<{ success: boolean; message: string; timestamp: string }>(
    `/api/valves/emergency-master?operator=${encodeURIComponent(operator)}`,
    { method: "POST" }
  );
}

export async function resolveAlert(incident_id: number, operator: string = "Operator") {
  return fetcher<{ success: boolean; message: string }>("/api/alerts/resolve", {
    method: "POST",
    body: JSON.stringify({ incident_id, operator }),
  });
}

export async function chatWithAI(query: string): Promise<string> {
  const data = await fetcher<{ response: string }>("/api/ai/chat", {
    method: "POST",
    body: JSON.stringify({ query }),
  });
  return data.response;
}

export async function fetchSettings() {
  return fetcher<{
    thresholds: any;
    tariffs: any;
    metadata: any;
  }>("/api/settings");
}

export async function updateSettings(data: any) {
  return fetcher<{ success: boolean; message: string }>("/api/settings", {
    method: "POST",
    body: JSON.stringify(data),
  });
}
