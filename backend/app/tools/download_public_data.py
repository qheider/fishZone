from pathlib import Path

import httpx

from app.config import settings


def main() -> None:
    backend_dir = Path(__file__).resolve().parent.parent.parent
    data_dir = backend_dir / "data"

    targets = [
        data_dir / "fmz",
        data_dir / "bmz",
        data_dir / "regulations",
        data_dir / "fish_online",
    ]

    for target in targets:
        target.mkdir(parents=True, exist_ok=True)

    print("Created data folders:")
    for target in targets:
        print(f"- {target}")

    print("\nOfficial/public sources:")
    print("FMZ: https://geohub.lio.gov.on.ca/datasets/fisheries-management-zone")
    print("BMZ: https://geohub.lio.gov.on.ca/datasets/mnrf::bait-management-zones/about")
    print("Regulations: https://www.ontario.ca/document/ontario-fishing-regulations-summary")
    print("Fish ON-Line: https://data.ontario.ca/dataset/fish-on-line")

    print("\nManual fallback:")
    print("Please download the GeoJSON from Ontario GeoHub and place files at:")
    print(f"- {data_dir / 'fmz' / 'fmz.geojson'}")
    print(f"- {data_dir / 'bmz' / 'bmz.geojson'}")

    download_pairs = [
        (settings.fmz_geojson_download_url, data_dir / "fmz" / "fmz.geojson", "FMZ"),
        (settings.bmz_geojson_download_url, data_dir / "bmz" / "bmz.geojson", "BMZ"),
    ]

    print("\nAttempting direct GeoJSON download when URLs are configured...")
    for url, target_file, label in download_pairs:
        if not url:
            print(f"- {label}: skipped (no *_GEOJSON_DOWNLOAD_URL configured)")
            continue

        try:
            download_geojson(url=url, target_file=target_file)
            print(f"- {label}: downloaded to {target_file}")
        except Exception as exc:
            print(f"- {label}: failed to download from {url}")
            print(f"  reason: {exc}")


def download_geojson(url: str, target_file: Path) -> None:
    with httpx.Client(timeout=30.0, follow_redirects=True) as client:
        response = client.get(url)
        response.raise_for_status()

    payload = response.text
    if "FeatureCollection" not in payload:
        raise ValueError("Downloaded content does not look like GeoJSON FeatureCollection.")

    target_file.parent.mkdir(parents=True, exist_ok=True)
    target_file.write_text(payload, encoding="utf-8")


if __name__ == "__main__":
    main()
