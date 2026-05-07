from pydantic import BaseModel, Field


class WeatherReportResponse(BaseModel):
    lat: float
    lon: float
    temperature_c: float | None
    wind_speed_kmh: float | None
    precipitation_probability: float | None
    cloud_cover: float | None
    source_name: str
    source_url: str
    warnings: list[str] = Field(default_factory=list)
