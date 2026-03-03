# 📊 Flask App Monitoring — Prometheus + Grafana

A complete observability stack for the Flask Task Manager app using **Prometheus** for metrics collection and **Grafana** for real-time visualisation — all orchestrated with **Docker Compose**.

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────┐
│                  Docker Network                      │
│                                                      │
│  ┌──────────────┐    scrapes     ┌───────────────┐  │
│  │  Flask App   │ ←────────────  │  Prometheus   │  │
│  │  :5000       │  /metrics      │  :9090        │  │
│  │              │                └───────┬───────┘  │
│  └──────────────┘                        │ queries  │
│                                          ▼          │
│                                  ┌───────────────┐  │
│                                  │    Grafana    │  │
│                                  │    :3000      │  │
│                                  └───────────────┘  │
└─────────────────────────────────────────────────────┘
```

---

## 🚀 Quick Start

```bash
# 1. Clone the repo
git clone https://github.com/Sreelekshmi2002/flask-monitoring.git
cd flask-monitoring

# 2. Start the full stack
docker-compose up --build

# 3. Open the services
```

| Service | URL | Credentials |
|---------|-----|-------------|
| Flask App | http://localhost:5000 | — |
| Prometheus | http://localhost:9090 | — |
| Grafana | http://localhost:3000 | admin / admin123 |

---

## 📈 Metrics Tracked

| Metric | Type | Description |
|--------|------|-------------|
| `flask_request_count_total` | Counter | Total HTTP requests by endpoint & status |
| `flask_request_latency_seconds` | Histogram | Request duration in seconds |
| `task_manager_total_tasks` | Gauge | Current number of tasks in DB |
| `task_manager_operations_total` | Counter | CRUD operations (add/edit/delete/toggle) |

---

## 📊 Grafana Dashboard

The dashboard auto-loads and shows:
- ✅ Total HTTP requests
- ✅ Total tasks in database
- ✅ Average request latency
- ✅ Requests per endpoint (time series)
- ✅ Latency by endpoint (time series)
- ✅ CRUD operations over time
- ✅ Task count over time

**Auto-refresh every 5 seconds** — live monitoring!

---

## 🛠️ Tech Stack

| Component | Technology |
|-----------|-----------|
| App | Python 3.11, Flask 3.0 |
| Metrics | Prometheus Client (Python) |
| Collection | Prometheus |
| Visualisation | Grafana |
| Orchestration | Docker Compose |

---

## 📁 Project Structure

```
flask-monitoring/
├── app.py                          # Flask app with Prometheus metrics
├── Dockerfile                      # Flask container
├── docker-compose.yml              # Full stack orchestration
├── requirements.txt
├── prometheus/
│   └── prometheus.yml              # Scrape config
├── grafana/
│   └── provisioning/
│       ├── datasources/
│       │   └── datasource.yml      # Auto-connect to Prometheus
│       └── dashboards/
│           ├── dashboard.yml       # Dashboard loader config
│           └── flask-dashboard.json # Pre-built dashboard
└── templates/
    ├── intro.html
    ├── index.html
    ├── add.html
    └── edit.html
```

---

## 👩‍💻 Author

**Sreelekshmi Rajeshkumar**  
M.Sc. Informatics — Technische Hochschule Bingen  
[LinkedIn](https://linkedin.com/in/sreelekshmi-rajeshkumar-64b61833b) · [GitHub](https://github.com/Sreelekshmi2002)
