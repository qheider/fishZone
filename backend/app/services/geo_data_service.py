from functools import lru_cache
from pathlib import Path

import geopandas as gpd
from shapely.geometry import Point

from app.config import settings


BACKEND_DIR = Path(__file__).resolve().parent.parent.parent
DATA_DIR = BACKEND_DIR / "data"
FMZ_GEOJSON_PATH = DATA_DIR / "fmz" / "fmz.geojson"
BMZ_GEOJSON_PATH = DATA_DIR / "bmz" / "bmz.geojson"

FMZ_ZONE_KEYS = ["ZONE", "FMZ", "fmz", "Zone", "zone", "ZONE_ID", "FMZ_NUM"]
BMZ_ZONE_KEYS = ["BMZ", "bmz", "Zone", "zone", "ZONE", "BMZ_NAME", "NAME"]


def lookup_fmz_zone(lat: float, lon: float) -> str | None:
    gdf = _load_geojson_dataframe(FMZ_GEOJSON_PATH)
    if gdf is None:
        return None

    matched = _find_containing_row(gdf, lat=lat, lon=lon)
    if matched is None:
        return None

    return _extract_zone_value(matched, FMZ_ZONE_KEYS)


def lookup_bmz_zone(lat: float, lon: float) -> str | None:
    gdf = _load_geojson_dataframe(BMZ_GEOJSON_PATH)
    if gdf is None:
        return None

    matched = _find_containing_row(gdf, lat=lat, lon=lon)
    if matched is None:
        return None

    return _extract_zone_value(matched, BMZ_ZONE_KEYS)


def fmz_source_info() -> dict:
    return {
        "source_name": "Ontario GeoHub - Fisheries Management Zone",
        "source_url": settings.fmz_source_url,
    }


def bmz_source_info() -> dict:
    return {
        "source_name": "Ontario GeoHub - Bait Management Zones",
        "source_url": settings.bmz_source_url,
    }


@lru_cache(maxsize=2)
def _load_geojson_dataframe(path: Path) -> gpd.GeoDataFrame | None:
    if not path.exists():
        return None

    gdf = gpd.read_file(path)
    if gdf.empty:
        return None

    if gdf.crs is None:
        gdf = gdf.set_crs("EPSG:4326")
    elif gdf.crs.to_string().upper() != "EPSG:4326":
        gdf = gdf.to_crs("EPSG:4326")

    return gdf


def _find_containing_row(gdf: gpd.GeoDataFrame, lat: float, lon: float):
    point = Point(lon, lat)
    contains_mask = gdf.contains(point)

    if not contains_mask.any():
        intersects_mask = gdf.intersects(point)
        if not intersects_mask.any():
            return None
        return gdf.loc[intersects_mask].iloc[0]

    return gdf.loc[contains_mask].iloc[0]


def _extract_zone_value(row, candidates: list[str]) -> str | None:
    for key in candidates:
        if key in row and row[key] is not None:
            value = str(row[key]).strip()
            if value and value.lower() != "nan":
                return value

    for key in row.index:
        if key == "geometry":
            continue
        value = row[key]
        if value is None:
            continue
        cast_value = str(value).strip()
        if cast_value and cast_value.lower() != "nan":
            return cast_value

    return None
