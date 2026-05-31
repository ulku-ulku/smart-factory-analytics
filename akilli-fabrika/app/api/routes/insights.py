"""İçgörü API endpointleri."""

from datetime import datetime

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.services.insight_service import InsightEngine

router = APIRouter(prefix="/insights", tags=["AI İçgörüler"])


class InsightResponse(BaseModel):
    insights: list[str]
    count: int


@router.get("", response_model=InsightResponse, summary="Otomatik içgörüler")
def get_insights(
    start_date: datetime | None = Query(None),
    end_date: datetime | None = Query(None),
    db: Session = Depends(get_db),
) -> InsightResponse:
    """Fabrika verilerinden otomatik Türkçe içgörüler üretir."""
    engine = InsightEngine(db)
    insights = engine.generate_insights(start_date, end_date)
    return InsightResponse(insights=insights, count=len(insights))
