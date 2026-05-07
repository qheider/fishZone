from fastapi import APIRouter

from app.models.location_models import LocationReportResponse
from app.services.location_service import get_location_report

router = APIRouter(prefix="/location", tags=["location"])


@router.get("/report", response_model=LocationReportResponse)
def location_report(lat: float, lon: float) -> LocationReportResponse:
    return get_location_report(lat=lat, lon=lon)
