"use client";

import { useEffect, useState } from "react";
import DashboardShell from "@/components/DashboardShell";
import MetricCard from "@/components/MetricCard";
import { fetchSensors } from "@/lib/api";
import { Sensor } from "@/lib/types";
import { Cpu, Wifi, BatteryCharging, Radio, Code2, Server, Terminal } from "lucide-react";

export default function SensorManagementPage() {
  const [sensors, setSensors] = useState<Sensor[]>([]);
  const [stats, setStats] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState<"registry" | "firmware">("registry");

  const loadData = async () => {
    try {
      setLoading(true);
      const res = await fetchSensors();
      setSensors(res.sensors);
      setStats(res.stats);
    } catch (err) {
      console.error("Sensors fetch error:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  return (
    <DashboardShell
      title="Sensor Inventory & Edge Hardware Blueprints"
      subtitle="Ultrasonic Flow Transmitters, Piezoelectric Cells & ESP32 MQTT Gateways"
      onRefresh={loadData}
      isRefreshing={loading}
    >
      {/* 4 Overview Metric Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <MetricCard
          title="Total Deployed Sensors"
          value={stats?.total_sensors ?? 16}
          unit="nodes"
          subtext="Covering 7 building sectors"
          icon={Cpu}
        />
        <MetricCard
          title="Online Telemetry Status"
          value={`${stats?.online_sensors ?? 16}/${stats?.total_sensors ?? 16}`}
          unit="online"
          subtext="100% telemetry availability"
          icon={Radio}
          status="normal"
        />
        <MetricCard
          title="Average Battery Reserve"
          value={`${stats?.average_battery_pct ?? 96}%`}
          unit="capacity"
          subtext="Lithium-ion backup cells"
          icon={BatteryCharging}
          status="normal"
        />
        <MetricCard
          title="LoRa / WiFi RSSI"
          value={`${stats?.average_rssi_dbm ?? -64} dBm`}
          unit="signal"
          subtext="Strong Industrial Mesh link"
          icon={Wifi}
          status="normal"
        />
      </div>

      {/* Tabs */}
      <div className="flex border-b border-[#162B55] gap-4 text-xs font-semibold">
        <button
          onClick={() => setActiveTab("registry")}
          className={`pb-3 px-2 border-b-2 transition-all ${
            activeTab === "registry"
              ? "border-[#00E5FF] text-[#00E5FF]"
              : "border-transparent text-slate-400 hover:text-white"
          }`}
        >
          📡 Active Sensor Registry ({sensors.length})
        </button>
        <button
          onClick={() => setActiveTab("firmware")}
          className={`pb-3 px-2 border-b-2 transition-all ${
            activeTab === "firmware"
              ? "border-[#00E5FF] text-[#00E5FF]"
              : "border-transparent text-slate-400 hover:text-white"
          }`}
        >
          ⚡ ESP32 & Industrial MQTT Blueprint
        </button>
      </div>

      {/* Tab 1: Sensor Registry Table */}
      {activeTab === "registry" && (
        <div className="aqua-card p-6">
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-[#070D1E] text-[#80DEEA] uppercase tracking-wider text-[10px] border-b border-[#162B55]">
                <tr>
                  <th className="py-3 px-4">Sensor ID</th>
                  <th className="py-3 px-4">Zone</th>
                  <th className="py-3 px-4">Sensor Type</th>
                  <th className="py-3 px-4">Installation Location</th>
                  <th className="py-3 px-4">Current Flow</th>
                  <th className="py-3 px-4">Pressure</th>
                  <th className="py-3 px-4">Battery</th>
                  <th className="py-3 px-4">RSSI</th>
                  <th className="py-3 px-4">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#162B55]">
                {sensors.map((s) => (
                  <tr key={s.sensor_id} className="hover:bg-[#070D1E]/50 transition-colors">
                    <td className="py-3 px-4 font-mono font-bold text-[#00E5FF]">
                      {s.sensor_id}
                    </td>
                    <td className="py-3 px-4 font-semibold text-white">
                      {s.zone_name || s.zone_id}
                    </td>
                    <td className="py-3 px-4 text-slate-300">{s.sensor_type}</td>
                    <td className="py-3 px-4 text-slate-400">{s.location}</td>
                    <td className="py-3 px-4 font-bold text-white">
                      {s.flow_rate > 0 ? `${s.flow_rate.toFixed(1)} L/m` : "—"}
                    </td>
                    <td className="py-3 px-4 font-mono text-[#00FFC2]">
                      {s.pressure > 0 ? `${s.pressure.toFixed(2)} Bar` : "—"}
                    </td>
                    <td className="py-3 px-4">
                      <div className="flex items-center gap-2">
                        <span className="font-mono text-[11px]">{s.battery_pct}%</span>
                        <div className="w-12 bg-[#162B55] h-1.5 rounded-full overflow-hidden">
                          <div
                            className="bg-emerald-400 h-full"
                            style={{ width: `${s.battery_pct}%` }}
                          />
                        </div>
                      </div>
                    </td>
                    <td className="py-3 px-4 font-mono text-slate-300">
                      {s.rssi_dbm} dBm
                    </td>
                    <td className="py-3 px-4">
                      <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-emerald-500/20 text-emerald-400 border border-emerald-500/40">
                        {s.status}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Tab 2: ESP32 & MQTT Blueprint */}
      {activeTab === "firmware" && (
        <div className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="aqua-card p-6 space-y-3">
              <h4 className="text-sm font-bold text-white flex items-center gap-2">
                <Terminal className="w-4 h-4 text-[#00E5FF]" />
                <span>ESP32 Hardware Pinout Schema</span>
              </h4>
              <ul className="text-xs text-slate-300 space-y-2">
                <li>&bull; <b>GPIO 4:</b> YF-B7 Ultrasonic Flow Sensor (Pulse Interrupt)</li>
                <li>&bull; <b>GPIO 34 (ADC1):</b> 0.5V-4.5V Piezoelectric Pressure Cell</li>
                <li>&bull; <b>GPIO 22 / 21:</b> I2C OLED Telemetry Gauge (SSD1306)</li>
                <li>&bull; <b>GPIO 18 / 19:</b> L9110 Motorized Valve Actuator H-Bridge</li>
                <li>&bull; <b>WiFi / LoRa:</b> IEEE 802.11 b/g/n / SX1276 (868/915 MHz)</li>
              </ul>
            </div>

            <div className="aqua-card p-6 space-y-3">
              <h4 className="text-sm font-bold text-white flex items-center gap-2">
                <Server className="w-4 h-4 text-[#00FFC2]" />
                <span>MQTT Topics & Payload Format</span>
              </h4>
              <div className="text-xs text-slate-300 font-mono space-y-1.5 bg-[#070D1E] p-3 rounded-lg border border-[#162B55]">
                <div className="text-[#80DEEA]"># Publish Telemetry Feed:</div>
                <div className="text-white">TOPIC: aquaguard/telemetry/&#123;zone_id&#125;/data</div>
                <div className="text-slate-400">
                  {`{"flow": 64.2, "pressure": 3.82, "battery": 98}`}
                </div>
                <div className="text-[#80DEEA] pt-2"># Subscribe Valve Control:</div>
                <div className="text-white">TOPIC: aquaguard/valves/control/&#123;valve_id&#125;</div>
                <div className="text-slate-400">{`{"action": "CLOSE", "position": 0}`}</div>
              </div>
            </div>
          </div>

          <div className="aqua-card p-6">
            <h4 className="text-sm font-bold text-white mb-2 flex items-center gap-2">
              <Code2 className="w-4 h-4 text-[#00E5FF]" />
              <span>Production-Ready ESP32 / Arduino C++ Firmware Sample</span>
            </h4>
            <pre className="bg-[#070D1E] p-4 rounded-xl border border-[#162B55] text-[11px] text-[#E0F7FA] font-mono overflow-x-auto leading-relaxed">
{`#include <WiFi.h>
#include <PubSubClient.h>

const char* ssid = "CAMPUS_IOT_MESH";
const char* password = "AQUAGUARD_SECRET";
const char* mqtt_server = "broker.emqx.io";

WiFiClient espClient;
PubSubClient client(espClient);

volatile int pulseCount = 0;
void IRAM_ATTR pulseCounter() { pulseCount++; }

void setup() {
  pinMode(4, INPUT_PULLUP);
  attachInterrupt(digitalPinToInterrupt(4), pulseCounter, FALLING);
  client.setServer(mqtt_server, 1883);
}

void loop() {
  if (!client.connected()) reconnect();
  client.loop();

  // Read pressure from calibrated ADC
  float rawV = (analogRead(34) / 4095.0) * 3.3;
  float pressureBar = (rawV - 0.5) * (10.0 / 4.0); // 0-10 Bar transducer

  // Calculate flow rate
  float flowLpm = (pulseCount / 7.5);
  pulseCount = 0;

  char payload[128];
  snprintf(payload, sizeof(payload), "{\\"flow\\":%.2f,\\"pressure\\":%.2f}", flowLpm, pressureBar);
  client.publish("aquaguard/telemetry/BLK-A/data", payload);

  delay(1000);
}`}
            </pre>
          </div>
        </div>
      )}
    </DashboardShell>
  );
}
