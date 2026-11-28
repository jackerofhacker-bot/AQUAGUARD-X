# AQUAGUARD X
### Autonomous Industrial IoT & AI Water Leakage Detection and Management System
**Production-Grade Web Platform for Universities, Smart Campuses, and Commercial Facilities**

[![Framework](https://img.shields.io/badge/Frontend-Next.js%2015-black.svg)](https://nextjs.org/)
[![Backend](https://img.shields.io/badge/API-FastAPI-009688.svg)](https://fastapi.tiangolo.com/)
[![Deployment](https://img.shields.io/badge/Deployment-Vercel-blue.svg)](https://vercel.com/)
[![Database](https://img.shields.io/badge/Database-PostgreSQL%20%7C%20Neon-00E5FF.svg)](https://neon.tech/)
[![Machine Learning](https://img.shields.io/badge/ML-Isolation%20Forest-orange.svg)](https://scikit-learn.org/)
[![Status](https://img.shields.io/badge/Platform%20Health-Optimal-00E676.svg)]()

---

## 🌊 Executive Overview

**AQUAGUARD X** is a production-grade, AI-driven water distribution and leakage management platform designed specifically for university campuses, educational institutions, high-density residential buildings, and smart cities.

The platform unites **Machine Learning (Isolation Forest)**, **Hydraulic Physics**, and **Industrial IoT Edge Gateways (MQTT/ESP32)** to continuously safeguard pressurized water networks. It detects developing micro-fissures, flags anomalous night-time continuous draw, detects critical burst ruptures within seconds, quantifies physical and financial water losses, and automatically actuates motorized valves to isolate compromised pipeline branches.

---

## 🏗️ Architecture & Project Structure

The project uses a modern decoupled architecture designed for high availability on **Vercel**:
- **Frontend**: Next.js 15 (App Router), React 19, TypeScript, Tailwind CSS, Lucide Icons, Recharts.
- **Backend API**: Python FastAPI served as Vercel Serverless Functions via `@vercel/python` in `api/index.py`.
- **Database**: Cloud-hosted PostgreSQL (Neon or Supabase) with automatic fallback to local SQLite persistence.

```
AQUAGUARD-X/
│
├── api/
│   └── index.py             # Vercel Python Serverless Function Entry Point
│
├── app/                     # Next.js App Router (12 Interactive Pages)
│   ├── layout.tsx           # Global HTML & Dark Theme Provider
│   ├── page.tsx             # 1. Futuristic Landing Page & Architectural Overview
│   ├── globals.css          # Dark Navy Glassmorphism & Electric Cyan Highlights
│   ├── dashboard/page.tsx   # 2. Executive Central Dashboard (8 Core KPIs & Charts)
│   ├── monitoring/page.tsx  # 3. Live Pipeline Telemetry & Digital Twin Network
│   ├── detection/page.tsx   # 4. AI Leakage Detection Engine Sandbox
│   ├── sensors/page.tsx     # 5. Sensor Management & ESP32 Blueprints
│   ├── zones/page.tsx       # 6. Campus Building Zone Management
│   ├── analytics/page.tsx   # 7. Water Loss Calculator & Economic ROI Analytics
│   ├── alerts/page.tsx      # 8. Smart Alert & Notification Centre
│   ├── assistant/page.tsx   # 9. AQUA AI Contextual Conversational Assistant
│   ├── reports/page.tsx     # 10. Executive PDF Audit & CSV Export Generator
│   ├── valves/page.tsx      # 11. Motorized Valve Controls & Master Cutoff
│   └── settings/page.tsx    # 12. Threshold Tuning, Tariffs & Database Maintenance
│
├── components/
│   ├── Sidebar.tsx          # Responsive Sidebar with Live Health & Simulation Button
│   ├── Header.tsx           # Sticky Header with Live Status Pulsing Badges
│   ├── DashboardShell.tsx   # Unified Layout Shell for Dashboard Pages
│   ├── MetricCard.tsx       # Glassmorphism Metric Cards
│   ├── SimulationModal.tsx  # Interactive Scenario Stepper (Burst, Seepage, Hammer)
│   └── DigitalTwinView.tsx  # 2D Topological SVG Campus Hydraulic SCADA Graph
│
├── backend/
│   ├── api.py               # Complete FastAPI REST Endpoints & CORS
│   ├── database.py          # Dual-Mode Persistence Layer (PostgreSQL + SQLite)
│   ├── detection.py         # Anomaly Evaluation & Incident Lifecycle Manager
│   └── analytics.py         # Time-Series Aggregations & Volumetric Economics
│
├── ai/
│   ├── anomaly_model.py     # Hybrid Isolation Forest & Physics Correlation Engine
│   └── assistant.py         # AQUA AI Natural Language Processor Grounded on Live DB
│
├── sensors/
│   ├── simulator.py         # Multi-Zone Hydraulic & Scenario Simulation Engine
│   └── mqtt_client.py       # Industrial IoT MQTT Gateway & Firmware Schemas
│
├── utils/
│   ├── calculations.py      # Water Loss, Tariff & Carbon Formulas
│   ├── notifications.py     # Priority Alert Color Schemes
│   └── pdf_generator.py     # ReportLab Executive PDF Compiler & CSV Streamer
│
├── lib/
│   ├── types.ts             # TypeScript Type Definitions
│   ├── api.ts               # Frontend API Client with Error Handling
│   └── utils.ts             # Tailwind Class Merging & Currency/Number Formatters
│
├── data/
│   ├── aquaguard_x.db       # Embedded SQLite Database (Local Fallback)
│   └── sample_sensor_data.csv # 7-Day Baseline Telemetry Export
│
├── config.py                # System Constants, Tariffs & Thresholds
├── vercel.json              # Vercel Deployment Configuration & Rewrites
├── next.config.ts           # Next.js Configuration with API Rewrites
├── tailwind.config.ts       # Tailwind Industrial Color Themes
├── package.json             # Frontend Dependencies & Scripts
├── requirements.txt         # Python Dependencies (FastAPI, Scikit-Learn, Psycopg2)
├── .env.example             # Environment Variable Template
└── .gitignore               # Ignored Build Artifacts & Credentials
```

---

## ⚡ Local Development Setup

### 1. Prerequisites
- **Node.js**: v18.18+ or v20+
- **Python**: v3.10, v3.11, or v3.12

### 2. Install Dependencies
```bash
# Install Frontend Packages
npm install

# Install Python Packages
pip install -r requirements.txt
```

### 3. Run Development Servers
Open two terminal windows:

**Terminal 1 (Backend FastAPI Gateway):**
```bash
python -m uvicorn backend.api:app --reload --port 8000
```
*API documentation available at `http://127.0.0.1:8000/docs`.*

**Terminal 2 (Next.js Modern Web Interface):**
```bash
npm run dev
```
*Open `http://localhost:3000` to access the modern Next.js website.*

*(Optional Legacy Streamlit Mode)*:
```bash
streamlit run app.py
```

---

## 🌐 Production Vercel Deployment

### Step 1: Push Code to GitHub
```bash
git init
git add .
git commit -m "feat: complete AquaGuard X Next.js + FastAPI Vercel architecture"
git branch -M main
git remote add origin https://github.com/<your-username>/<your-repo-name>.git
git push -u origin main
```

### Step 2: Set up Cloud Database (PostgreSQL - Neon / Supabase)
1. Go to [Neon.tech](https://neon.tech/) (or [Supabase](https://supabase.com/)).
2. Create a free project named `aquaguard-x`.
3. Copy your PostgreSQL Connection String (`DATABASE_URL`), for example:
   ```
   postgresql://neondb_owner:your_password@ep-sample-pool-123456.us-east-2.aws.neon.tech/neondb?sslmode=require
   ```
*(Note: If `DATABASE_URL` is omitted, AquaGuard X automatically runs in resilient embedded SQLite fallback mode).*

### Step 3: Deploy to Vercel
1. Log in to [Vercel](https://vercel.com/) and click **"Add New Project"**.
2. Select and import your GitHub repository.
3. In **Project Settings**:
   - **Framework Preset**: `Next.js`
   - **Root Directory**: `./` (leave default)
4. Add **Environment Variables**:
   | Variable | Value | Description |
   | :--- | :--- | :--- |
   | `DATABASE_URL` | `postgresql://...` | Hosted PostgreSQL Connection String |
   | `NEXT_PUBLIC_APP_NAME` | `AQUAGUARD X` | Application Display Name |
   | `NEXT_PUBLIC_ORGANIZATION` | `Apex Metropolitan Smart Campus` | Campus Name |
   | `MQTT_BROKER_HOST` | `broker.emqx.io` | Cloud IoT Broker |
   | `CORS_ORIGINS` | `*` | Allowed CORS Origins |
5. Click **"Deploy"**.

Vercel will automatically build the Next.js frontend pages and package `api/index.py` as a serverless Python function. Your website will be live at `https://<your-project>.vercel.app`!

---

## 📡 REST API Reference

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/health` | System health %, active alerts count & DB metadata |
| `GET` | `/api/dashboard` | 8 core KPIs, 24-hour flow trendline & zone summaries |
| `GET` | `/api/sensors` | Inventory of all 16 ultrasonic & pressure sensors |
| `GET` | `/api/monitoring` | Live pipeline telemetry, digital twin nodes & edges |
| `GET` | `/api/alerts` | Prioritized incident notifications (Critical/Warning) |
| `GET` | `/api/analytics` | Water wastage calculations, 12-month budget & ROI |
| `GET` | `/api/zones` | 7 campus zones with floor risers & nominal thresholds |
| `GET` | `/api/reports` | Compliance summary, recent audits & download URLs |
| `GET` | `/api/reports/pdf` | Dynamically streams compiled Executive PDF Water Audit |
| `GET` | `/api/reports/csv` | Streams raw high-frequency telemetry dataset (.csv) |
| `POST`| `/api/detect-leakage` | Evaluates arbitrary sensor inputs with Isolation Forest |
| `POST`| `/api/simulate-sensor` | Triggers live multi-zone burst or seepage simulation |
| `POST`| `/api/valves/control` | Motorized valve actuation (`OPEN`, `CLOSE`, `THROTTLE`) |
| `POST`| `/api/valves/emergency-master` | Emergency campus-wide master isolation shutoff |
| `POST`| `/api/ai/chat` | Natural language queries grounded in live database |

---

## 🎬 Live Demonstration Walkthrough

1. **Landing Page (`/`)**: Show the dark industrial aesthetic, system overview, and architectural highlights.
2. **Main Dashboard (`/dashboard`)**: Observe the 8 core operational metric cards and real-time 24-hour inflow trajectory.
3. **Simulate Critical Pipe Burst**:
   - Click the prominent **"⚡ Simulate Scenario"** button in the header.
   - Select **"Critical Pipe Burst (Block A)"** and click **"🚀 START SIMULATION"**.
   - Notice the header badge immediately pulses **🔴 CRITICAL LEAK ACTIVE (1)**.
   - Flow surges to $>140\ L/min$ while pressure collapses to $<1.8\ Bar$.
4. **Inspect Campus Digital Twin (`/monitoring`)**:
   - The pipeline connecting the Central Reservoir to **Block A pulses red** with an active rupture halo.
5. **AI Leakage Detection (`/detection`)**:
   - Inspect the **Anomaly Score of 0.92+**.
   - Review the AI Root-Cause explanation: *Severe pipeline rupture detected. Pressure collapsed while flow surged.*
6. **Actuate Motorized Valve (`/valves`)**:
   - Click **"Full Close (0%)"** on `VALVE-BLK-A`.
   - Flow drops to zero, preserving thousands of liters.
7. **Chat with AQUA AI (`/assistant`)**:
   - Click *"🏢 Leak in Block A?"* & *"💸 Water Wasted Today?"*.
   - Watch AQUA AI analyze the live database and give real-time grounded answers.
8. **Generate Official PDF Audit (`/reports`)**:
   - Click **"📥 Download Executive PDF Audit"** to download the ReportLab publication-grade PDF report.

---

## 🔒 Security & Data Privacy

- Database connection strings and API credentials are kept exclusively in server-side environment variables (`.env.local` / Vercel secrets).
- No sensitive credentials, keys, or internal tokens are exposed in client-side bundles.
- Read-only and operational authorization checks protect motorized emergency master isolation.

---

## 📄 License
Developed for the Smart Campus Water Sustainability Hackathon. Distributed under the MIT License.
