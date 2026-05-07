from app.models.location_models import LocationReportResponse
from app.services.geo_data_service import lookup_bmz_zone, lookup_fmz_zone


def get_location_report(lat: float, lon: float) -> LocationReportResponse:
    fmz_zone = lookup_fmz_zone(lat=lat, lon=lon)
    bmz_zone = lookup_bmz_zone(lat=lat, lon=lon)

    return LocationReportResponse(
        lat=lat,
        lon=lon,
        fmz=fmz_zone or "source_required",
        bmz=bmz_zone or "source_required",
        source="Ontario GeoHub",
    )
