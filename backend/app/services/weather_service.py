import httpx

from app.config import settings
from app.models.weather_models import WeatherReportResponse


async def get_weather_report(lat: float, lon: float) -> WeatherReportResponse:
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,wind_speed_10m,cloud_cover",
        "hourly": "precipitation_probability",
        "forecast_days": 1,
        "timezone": "auto",
    }

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(settings.open_meteo_base_url, params=params)
            response.raise_for_status()

        payload = response.json()
        current = payload.get("current", {})
        hourly = payload.get("hourly", {})
    except Exception:
        return WeatherReportResponse(
            lat=lat,
            lon=lon,
            temperature_c=None,
            wind_speed_kmh=None,
            precipitation_probability=None,
            cloud_cover=None,
            source_name="Open-Meteo",
            source_url="https://open-meteo.com/en/docs",
            warnings=["source_required"],
        )

    precipitation_probability = None
    hourly_prob = hourly.get("precipitation_probability")
    if isinstance(hourly_prob, list) and hourly_prob:
        first_value = hourly_prob[0]
        if isinstance(first_value, int | float):
            precipitation_probability = float(first_value)

    warnings: list[str] = []
    if current.get("temperature_2m") is None:
        warnings.append("source_required")

    return WeatherReportResponse(
        lat=lat,
        lon=lon,
        temperature_c=_to_float(current.get("temperature_2m")),
        wind_speed_kmh=_to_float(current.get("wind_speed_10m")),
        precipitation_probability=precipitation_probability,
        cloud_cover=_to_float(current.get("cloud_cover")),
        source_name="Open-Meteo",
        source_url="https://open-meteo.com/en/docs",
        warnings=warnings,
    )


def _to_float(value: object) -> float | None:
    if isinstance(value, int | float):
        return float(value)
    return None
