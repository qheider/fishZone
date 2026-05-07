import json
from pathlib import Path
from tempfile import TemporaryDirectory

from fastapi.testclient import TestClient

import app.services.geo_data_service as geo_data_service
from app.main import app


def test_location_report_with_geojson_polygon_lookup() -> None:
    with TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)
        fmz_file = temp_path / "fmz.geojson"
        bmz_file = temp_path / "bmz.geojson"

        fmz_geojson = {
            "type": "FeatureCollection",
            "features": [
                {
                    "type": "Feature",
                    "properties": {"ZONE": "16"},
                    "geometry": {
                        "type": "Polygon",
                        "coordinates": [
                            [
                                [-80.0, 43.0],
                                [-79.0, 43.0],
                                [-79.0, 44.0],
                                [-80.0, 44.0],
                                [-80.0, 43.0],
                            ]
                        ],
                    },
                }
            ],
        }

        bmz_geojson = {
            "type": "FeatureCollection",
            "features": [
                {
                    "type": "Feature",
                    "properties": {"BMZ": "Southern BMZ"},
                    "geometry": {
                        "type": "Polygon",
                        "coordinates": [
                            [
                                [-80.0, 43.0],
                                [-79.0, 43.0],
                                [-79.0, 44.0],
                                [-80.0, 44.0],
                                [-80.0, 43.0],
                            ]
                        ],
                    },
                }
            ],
        }

        fmz_file.write_text(json.dumps(fmz_geojson), encoding="utf-8")
        bmz_file.write_text(json.dumps(bmz_geojson), encoding="utf-8")

        original_fmz_path = geo_data_service.FMZ_GEOJSON_PATH
        original_bmz_path = geo_data_service.BMZ_GEOJSON_PATH

        geo_data_service.FMZ_GEOJSON_PATH = fmz_file
        geo_data_service.BMZ_GEOJSON_PATH = bmz_file
        geo_data_service._load_geojson_dataframe.cache_clear()

        try:
            client = TestClient(app)
            response = client.get("/location/report", params={"lat": 43.6532, "lon": -79.3832})

            assert response.status_code == 200
            payload = response.json()
            assert payload["fmz"] == "16"
            assert payload["bmz"] == "Southern BMZ"
            assert payload["source"] == "Ontario GeoHub"
        finally:
            geo_data_service.FMZ_GEOJSON_PATH = original_fmz_path
            geo_data_service.BMZ_GEOJSON_PATH = original_bmz_path
            geo_data_service._load_geojson_dataframe.cache_clear()


def test_location_report_returns_source_required_when_files_missing() -> None:
    with TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)
        missing_fmz = temp_path / "missing_fmz.geojson"
        missing_bmz = temp_path / "missing_bmz.geojson"

        original_fmz_path = geo_data_service.FMZ_GEOJSON_PATH
        original_bmz_path = geo_data_service.BMZ_GEOJSON_PATH

        geo_data_service.FMZ_GEOJSON_PATH = missing_fmz
        geo_data_service.BMZ_GEOJSON_PATH = missing_bmz
        geo_data_service._load_geojson_dataframe.cache_clear()

        try:
            client = TestClient(app)
            response = client.get("/location/report", params={"lat": 43.6532, "lon": -79.3832})

            assert response.status_code == 200
            payload = response.json()
            assert payload["fmz"] == "source_required"
            assert payload["bmz"] == "source_required"
            assert payload["source"] == "Ontario GeoHub"
        finally:
            geo_data_service.FMZ_GEOJSON_PATH = original_fmz_path
            geo_data_service.BMZ_GEOJSON_PATH = original_bmz_path
            geo_data_service._load_geojson_dataframe.cache_clear()
