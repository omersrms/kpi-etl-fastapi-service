"""Pydantic schemas for ETL ingestion and KPI responses."""

from datetime import date
from pydantic import BaseModel, Field


class SaleRecord(BaseModel):
    transaction_id: str = Field(..., min_length=3, max_length=64)
    customer_id: str = Field(..., min_length=3, max_length=64)
    store_id: str = Field(..., min_length=2, max_length=32)
    category: str = Field(..., min_length=2, max_length=64)
    transaction_date: date
    gross_amount: float = Field(..., gt=0)
    discount_amount: float = Field(default=0.0, ge=0)


class IngestResponse(BaseModel):
    received: int
    inserted: int
    duplicates_skipped: int


class KPISummary(BaseModel):
    total_orders: int
    unique_customers: int
    gross_revenue: float
    net_revenue: float
    avg_order_value: float
    discount_rate_pct: float


class StoreKPI(BaseModel):
    store_id: str
    total_orders: int
    net_revenue: float
    avg_order_value: float
    discount_rate_pct: float
