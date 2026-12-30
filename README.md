# KPI ETL & FastAPI Service

A production-style **Python ETL + REST API** microservice for ingesting retail transactions, applying schema validation & deduplication, storing records in SQL, and serving real-time store and executive KPIs.

---

## Features

- **Strict Schema Validation:** Pydantic v2 models reject malformed payloads and negative quantities/amounts.
- **Idempotent ETL Ingestion:** Duplicate `transaction_id` records are safely deduplicated before persistence.
- **Parameterized SQL Layer:** Clean SQLite storage layer (portable to PostgreSQL with minimal change).
- **Automated Testing:** Full `pytest` suite covering health checks, ingestion, deduplication, and KPI aggregation.
- **Containerized:** Ready-to-build `Dockerfile` for repeatable deployments.

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/health` | Service liveness check |
| `POST` | `/api/v1/etl/ingest` | Validate, deduplicate, and load a batch of sales records |
| `GET` | `/api/v1/kpis/summary` | Executive KPIs (net revenue, AOV, orders, active customers) |
| `GET` | `/api/v1/kpis/stores/{store_id}` | Store-level revenue, order count, and discount rate |

---

## Quickstart

### Local
```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Run Tests
```bash
pytest -v
```

### Docker
```bash
docker build -t kpi-etl-fastapi-service .
docker run -p 8000:8000 kpi-etl-fastapi-service
```
