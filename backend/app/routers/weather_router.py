from fastapi import APIRouter

from app.models.weather_models import WeatherReportResponse
from app.services.weather_service import get_weather_report

router = APIRouter(tags=["weather"])


@router.get("/weather", response_model=WeatherReportResponse)
async def weather(lat: float, lon: float) -> WeatherReportResponse:
    return await get_weather_report(lat=lat, lon=lon)
