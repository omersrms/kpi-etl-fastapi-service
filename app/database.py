"""Lightweight SQL repository layer for KPI storage and querying."""

import sqlite3
from pathlib import Path
from typing import Iterable
from app.schemas import SaleRecord

DEFAULT_DB = Path(__file__).resolve().parent.parent / "kpi_warehouse.db"


class KPIRepository:
    def __init__(self, db_path: str | Path = DEFAULT_DB) -> None:
        self.db_path = str(db_path)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS sales (
                    transaction_id TEXT PRIMARY KEY,
                    customer_id TEXT NOT NULL,
                    store_id TEXT NOT NULL,
                    category TEXT NOT NULL,
                    transaction_date TEXT NOT NULL,
                    gross_amount REAL NOT NULL,
                    discount_amount REAL NOT NULL,
                    net_amount REAL NOT NULL
                )
                """
            )
            conn.execute("CREATE INDEX IF NOT EXISTS idx_sales_store ON sales(store_id)")

    def insert_records(self, records: Iterable[SaleRecord]) -> tuple[int, int]:
        inserted = 0
        skipped = 0
        with self._connect() as conn:
            for r in records:
                net_amount = round(max(0.0, r.gross_amount - r.discount_amount), 2)
                cur = conn.execute(
                    """
                    INSERT OR IGNORE INTO sales (
                        transaction_id, customer_id, store_id, category,
                        transaction_date, gross_amount, discount_amount, net_amount
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        r.transaction_id.strip(),
                        r.customer_id.strip(),
                        r.store_id.strip().upper(),
                        r.category.strip(),
                        r.transaction_date.isoformat(),
                        round(r.gross_amount, 2),
                        round(r.discount_amount, 2),
                        net_amount,
                    ),
                )
                if cur.rowcount == 1:
                    inserted += 1
                else:
                    skipped += 1
        return inserted, skipped

    def get_summary(self) -> dict:
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT
                    COUNT(*) AS total_orders,
                    COUNT(DISTINCT customer_id) AS unique_customers,
                    COALESCE(SUM(gross_amount), 0.0) AS gross_revenue,
                    COALESCE(SUM(net_amount), 0.0) AS net_revenue,
                    COALESCE(SUM(discount_amount), 0.0) AS total_discount
                FROM sales
                """
            ).fetchone()
        total_orders = int(row["total_orders"])
        gross = round(float(row["gross_revenue"]), 2)
        net = round(float(row["net_revenue"]), 2)
        aov = round(net / total_orders, 2) if total_orders > 0 else 0.0
        disc_pct = round(100.0 * float(row["total_discount"]) / gross, 2) if gross > 0 else 0.0
        return {
            "total_orders": total_orders,
            "unique_customers": int(row["unique_customers"]),
            "gross_revenue": gross,
            "net_revenue": net,
            "avg_order_value": aov,
            "discount_rate_pct": disc_pct,
        }

    def get_store_kpi(self, store_id: str) -> dict | None:
        normalized = store_id.strip().upper()
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT
                    COUNT(*) AS total_orders,
                    COALESCE(SUM(gross_amount), 0.0) AS gross_revenue,
                    COALESCE(SUM(net_amount), 0.0) AS net_revenue,
                    COALESCE(SUM(discount_amount), 0.0) AS total_discount
                FROM sales
                WHERE store_id = ?
                """,
                (normalized,),
            ).fetchone()
        total_orders = int(row["total_orders"])
        if total_orders == 0:
            return None
        gross = round(float(row["gross_revenue"]), 2)
        net = round(float(row["net_revenue"]), 2)
        return {
            "store_id": normalized,
            "total_orders": total_orders,
            "net_revenue": net,
            "avg_order_value": round(net / total_orders, 2),
            "discount_rate_pct": round(100.0 * float(row["total_discount"]) / gross, 2) if gross > 0 else 0.0,
        }
