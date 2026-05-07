from pydantic import BaseModel


class LocationReportResponse(BaseModel):
    lat: float
    lon: float
    fmz: str
    bmz: str
    source: str
