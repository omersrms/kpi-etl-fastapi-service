"""FastAPI entrypoint for the KPI ETL & Analytics Service."""

from fastapi import FastAPI, HTTPException
from app.database import KPIRepository
from app.schemas import IngestResponse, KPISummary, SaleRecord, StoreKPI


def create_app(db_path: str | None = None) -> FastAPI:
    app = FastAPI(
        title="KPI ETL & FastAPI Service",
        version="1.0.0",
        description="Automated retail sales ETL ingestion and KPI reporting API.",
    )
    repo = KPIRepository(db_path) if db_path else KPIRepository()

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.post("/api/v1/etl/ingest", response_model=IngestResponse)
    def ingest_sales(records: list[SaleRecord]) -> IngestResponse:
        inserted, skipped = repo.insert_records(records)
        return IngestResponse(
            received=len(records),
            inserted=inserted,
            duplicates_skipped=skipped,
        )

    @app.get("/api/v1/kpis/summary", response_model=KPISummary)
    def kpi_summary() -> KPISummary:
        return KPISummary(**repo.get_summary())

    @app.get("/api/v1/kpis/stores/{store_id}", response_model=StoreKPI)
    def store_kpi(store_id: str) -> StoreKPI:
        result = repo.get_store_kpi(store_id)
        if result is None:
            raise HTTPException(status_code=404, detail=f"Store '{store_id}' not found")
        return StoreKPI(**result)

    return app


app = create_app()
