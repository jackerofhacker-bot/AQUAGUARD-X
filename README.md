# AQUAGUARD X
### AI-Powered Smart Water Leakage Detection and Management System
**Autonomous Industrial IoT Intelligence Platform for Universities, Smart Campuses, and Commercial Facilities**

[![Python Version](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/)
[![Framework](https://img.shields.io/badge/UI-Streamlit-FF4B4B.svg)](https://streamlit.io/)
[![Backend](https://img.shields.io/badge/API-FastAPI-009688.svg)](https://fastapi.tiangolo.com/)
[![Machine Learning](https://img.shields.io/badge/ML-Isolation%20Forest-orange.svg)](https://scikit-learn.org/)
[![Status](https://img.shields.io/badge/Platform%20Health-Optimal-00E676.svg)]()

---

## 🌊 Overview

**AQUAGUARD X** is a production-grade, AI-driven water distribution and leakage management platform designed specifically for university campuses, educational institutions, high-density residential buildings, and smart cities.

The platform unites **Machine Learning (Isolation Forest)**, **Hydraulic Physics**, and **Industrial IoT Edge Gateways (MQTT/ESP32)** to continuously safeguard pressurized water networks. It detects developing micro-fissures, flags anomalous night-time continuous draw, detects critical burst ruptures within seconds, quantifies physical and financial water losses, and automatically actuates motorized valves to isolate compromised pipeline branches.

---

## 🚀 Key Features

1. **Futuristic Industrial UI/UX**:
   - Dark navy palette (`#070D1E`), electric cyan accents (`#00E5FF`), neon turquoise indicators (`#00FFC2`), and glassmorphism KPI cards.
   - Real-time animated pulse alerts for instant situational awareness.

2. **Executive Central Dashboard**:
   - **8 Core Metrics**: Total consumption ($m^3$), Current flow rate ($L/min$), Total leakage incidents, Estimated water wastage ($L$), Active zones, System health index (%), Water conserved by automated cutoff ($L$), and Active alerts.
   - Interactive Plotly visualizations for hourly, daily, weekly, and monthly trends, plus incident timeline scatters.

3. **Hybrid AI Leakage Anomaly Engine**:
   - Scikit-learn & Pure-Python resilient **Isolation Forest** ($s(x, n) = 2^{-\frac{E(h(x))}{c(n)}}$).
   - **Physics-Informed Hydraulic Evaluation**: Evaluates flow-to-pressure disparity ($\Delta P / Q$), minimum night flow (MNF) violations, and pressure-gradient drops.
   - Clear distinction between **Suspected Leakage** (transient drop/night seepage) and **Confirmed Leakage** (hydraulic pressure collapse + surge).
   - Natural language root-cause explanations and prioritized SOP recommendations.

4. **Campus Hydraulic Digital Twin**:
   - Interactive 2D topological graph of the university distribution network.
   - Master Intake Pump Station + 7 zone nodes and primary/secondary distribution loops.
   - Real-time branch color shifts and pulsing red halos around actively leaking zones.

5. **Divided Campus Zone Management**:
   - Monitored sections: **Block A**, **Block B**, **Block C**, **Library**, **Laboratories**, **Hostels**, and **Canteen**.
   - Floor-level riser diagnostics and localized valve override switches.

6. **Water Loss & Financial Calculator**:
   - Instantaneous loss rate ($L/min$), 24-hour daily projections ($L/day$), weekly and monthly extrapolations.
   - Incurred financial cost based on municipal bulk tariffs ($\text{INR } ₹58.50/kL$ or $\$0.70/m^3$).
   - Carbon and pumping energy footprint ($kWh$ and $kg\ CO_2$).
   - Automated valve cutoff ROI benchmark ($1\text{ min}$ vs $4.5\text{ hr}$ manual response).

7. **AQUA AI Conversational Assistant**:
   - Context-aware natural language assistant grounded directly on the live SQLite database.
   - Answers natural language questions on active leakages, highest consumers, pressure drop SOPs, and conservation strategies.
   - One-click demonstration quick prompts for hackathon judges.

8. **Automated Motorized Valve Management**:
   - Master Campus Intake Valve + 7 Zone Isolation Actuators.
   - Graduated motorized throttle ($0\%$ to $100\%$) and automated MQTT actuation commands.
   - Safety authorization confirmation for emergency shutdowns.

9. **ESP32 & Industrial MQTT Integration**:
   - Production-ready Arduino C++ firmware template for ESP32 + Ultrasonic Flow Sensors (YF-B7) + Piezoelectric Pressure Cells.
   - Bidirectional MQTT topics (`aquaguard/telemetry/+/data` and `aquaguard/valves/control/+`).

10. **Executive Report Generation**:
    - High-resolution, professional **PDF Audit Reports** compiled with ReportLab.
    - Full telemetry and incident history **CSV Exports**.

11. **One-Click Live Simulation Engine**:
    - **START LIVE SIMULATION** button: Generates realistic sensor readings, collapses pressure, flags anomalies, updates wastage calculations, and triggers alerts.
    - **RESET SIMULATION** button: Restores all zones and valves to nominal state.

---

## 🏛️ Monitored University Zones

| Zone ID | Facility Name | Category | Base Flow ($L/min$) | Nominal Pressure ($Bar$) | Isolation Valve |
| :--- | :--- | :--- | :---: | :---: | :---: |
| `BLK-A` | Block A (Engineering & Tech) | Academic | 65.0 | 3.8 | `VALVE-BLK-A` |
| `BLK-B` | Block B (Sciences & Humanities) | Academic | 55.0 | 3.6 | `VALVE-BLK-B` |
| `BLK-C` | Block C (Admin & Auditorium) | Administrative | 40.0 | 3.7 | `VALVE-BLK-C` |
| `LIB` | Central University Library | Study & Common | 30.0 | 3.5 | `VALVE-LIB` |
| `LABS` | Research & Cleanroom Complex | High-Precision | 85.0 | 4.1 | `VALVE-LABS` |
| `HOSTELS`| Hostels & Residential Quarters | Residential | 140.0 | 3.9 | `VALVE-HOSTEL` |
| `CANTEEN`| Central Canteen & Food Courts | Commercial | 95.0 | 3.5 | `VALVE-CANTEEN` |

---

## 🏗️ Architecture & Directory Structure

```
AquaGuard_X/
│
├── app.py                     # Streamlit Master Web Application & Navigation Controller
├── requirements.txt           # Project Dependencies
├── config.py                  # System Configuration, Tariffs, Thresholds, Theme Colors
│
├── backend/
│   ├── api.py                 # FastAPI REST API Gateway (Endpoints, CORS, Swagger Docs)
│   ├── detection.py           # Anomaly Evaluation Orchestrator & Incident Lifecycle
│   ├── analytics.py           # Time-Series Aggregations, Chart Models & KPI Calculations
│   └── database.py            # SQLite Persistence Layer & Initial Seed Dataset
│
├── ai/
│   ├── anomaly_model.py       # Hybrid Isolation Forest & Physics Correlation Engine
│   └── assistant.py           # AQUA AI Context-Aware Conversational Assistant
│
├── sensors/
│   ├── simulator.py           # Realistic Hydraulic & Burst Anomaly Simulator
│   └── mqtt_client.py         # Industrial IoT MQTT Gateway & Actuation Broker
│
├── pages/
│   ├── dashboard.py           # 1. Main Executive Dashboard & Interactive Charts
│   ├── monitoring.py          # 2. Live Pipeline Monitoring & Digital Telemetry Gauges
│   ├── detection.py           # 3. AI Leakage Detection & Anomaly Sandbox
│   ├── digital_twin.py        # 4. Campus Pipeline Digital Twin Network
│   ├── zones.py               # 5. Smart Zone Detection & Category Breakdown
│   ├── analytics.py           # 6. Water Loss Calculator & ROI Projections
│   ├── assistant.py           # 7. AQUA AI Interactive Chat Assistant
│   ├── alerts.py              # 8. Smart Color-Coded Alert & Notification Center
│   ├── valves.py              # 9. Motorized Valve Management & Emergency Master Cutoff
│   ├── sensors.py             # 10. Sensor Hardware Inventory & ESP32 Blueprint
│   ├── reports.py             # 11. Downloadable PDF Audits & CSV Dataset Exports
│   ├── settings.py            # 12. Threshold Tuning, Tariffs & Database Maintenance
│   └── login.py               # 13. Authentication & One-Click Demo Access
│
├── data/
│   ├── aquaguard_x.db         # SQLite Relational Database (WAL Mode)
│   └── sample_sensor_data.csv # Exported 7-Day Baseline Telemetry
│
└── utils/
    ├── calculations.py        # Volumetric, Financial & Carbon Formulas
    ├── notifications.py       # Priority Badging & Alert Schemes
    ├── ui_components.py       # Futuristic CSS, Metric Cards & Plotly Themes
    └── pdf_generator.py       # ReportLab PDF Document Engine
```

---

## ⚡ Quick Start & Run Instructions

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Launch the Web Application (Streamlit)
```bash
streamlit run app.py
```
*The platform will open automatically in your browser at `http://localhost:8501`.*

### 3. (Optional) Run the Backend FastAPI Gateway
In a separate terminal:
```bash
uvicorn backend.api:app --host 127.0.0.1 --port 8000 --reload
```
*Access interactive Swagger API documentation at `http://localhost:8000/docs`.*

---

## 🎬 Live Hackathon Demonstration Walkthrough

Follow these steps for an impressive, winning live demo:

1. **Open Dashboard**:
   - Notice the dark navy industrial UI and the **8 operational metric cards**.
   - Show the interactive **Hourly, Daily, and Weekly usage tabs**.
2. **Start Live Simulation**:
   - In the sidebar, select **"Critical Pipe Burst (Block A)"**.
   - Click the prominent **"🚀 START LIVE SIMULATION"** button.
   - Observe the live update:
     - Header badge pulses **🔴 CRITICAL LEAK ACTIVE**.
     - Flow surges to $>140\ L/min$ while pressure drops down to $<1.8\ Bar$.
     - Estimated wastage counter immediately starts calculating physical and financial loss.
3. **Inspect the Digital Twin**:
   - Navigate to **"Digital Twin Pipeline"**.
   - Show judges how the pipeline connecting the Central Reservoir to **Block A glows red with a pulsing alert halo**.
4. **Examine AI Anomaly Detection**:
   - Navigate to **"AI Leakage Detection"**.
   - Show the **Anomaly Score of 0.92+**.
   - Read the AI-generated root-cause explanation: *Severe pipeline rupture detected. Pressure collapsed while flow surged.*
5. **Actuate the Motorized Valve**:
   - Navigate to **"Automatic Valve Controls"**.
   - Click **"⛔ Full Close (0%)"** on `VALVE-BLK-A`.
   - The flow drops to zero, saving thousands of liters.
6. **Chat with AQUA AI**:
   - Open **"AQUA AI Assistant"**.
   - Click the quick button: *"Is there any leakage in Block A?"*
   - Watch AQUA AI analyze the live SQLite telemetry and confirm the exact rupture status.
   - Click *"How much water was wasted today?"* and *"Which building consumes the most water?"*.
7. **Generate Official PDF Audit**:
   - Open **"Report Generation"**.
   - Click **"📥 Download Official Executive PDF Report"** to download a beautifully styled PDF document with tables, KPIs, and recommendations.
8. **Reset**:
   - Click **"🔄 RESET SIMULATION"** in the sidebar to return all systems to nominal green.

---

## 🔒 Security & Roles

- **👑 Administrator (`admin` / `aquaguard2026`)**: Full master shutdown and system threshold tuning.
- **🛠️ Facility Operator (`operator` / `waterop123`)**: Zone valve controls and incident resolution.
- **📈 Conservation Analyst (`analyst` / `analyst123`)**: Analytics, reporting, and audit export.

---

## 📄 License

Developed for the Smart Campus Water Sustainability Hackathon. Distributed under the MIT License.

