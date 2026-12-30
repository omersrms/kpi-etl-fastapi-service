"""Unit and integration tests for the KPI ETL FastAPI service."""

from fastapi.testclient import TestClient
from app.main import create_app


def test_ingest_deduplication_and_kpis(tmp_path):
    db_file = tmp_path / "test_kpi.db"
    client = TestClient(create_app(str(db_file)))

    assert client.get("/health").json() == {"status": "ok"}

    payload = [
        {
            "transaction_id": "TX-1001",
            "customer_id": "CUST-01",
            "store_id": "IST-01",
            "category": "Apparel",
            "transaction_date": "2026-12-01",
            "gross_amount": 1000.0,
            "discount_amount": 100.0,
        },
        {
            "transaction_id": "TX-1002",
            "customer_id": "CUST-02",
            "store_id": "IST-01",
            "category": "Footwear",
            "transaction_date": "2026-12-02",
            "gross_amount": 500.0,
            "discount_amount": 50.0,
        },
        {
            "transaction_id": "TX-1001",  # duplicate
            "customer_id": "CUST-01",
            "store_id": "IST-01",
            "category": "Apparel",
            "transaction_date": "2026-12-01",
            "gross_amount": 1000.0,
            "discount_amount": 100.0,
        },
    ]

    ingest_res = client.post("/api/v1/etl/ingest", json=payload)
    assert ingest_res.status_code == 200
    assert ingest_res.json() == {"received": 3, "inserted": 2, "duplicates_skipped": 1}

    summary = client.get("/api/v1/kpis/summary").json()
    assert summary["total_orders"] == 2
    assert summary["unique_customers"] == 2
    assert summary["net_revenue"] == 1350.0
    assert summary["discount_rate_pct"] == 10.0

    store = client.get("/api/v1/kpis/stores/ist-01").json()
    assert store["store_id"] == "IST-01"
    assert store["avg_order_value"] == 675.0

    missing = client.get("/api/v1/kpis/stores/UNKNOWN")
    assert missing.status_code == 404
