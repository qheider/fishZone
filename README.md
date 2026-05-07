# Ontario Fishing Assistant

Personal mobile-first Ontario fishing assistant using free official/public sources and a safety-first backend.

## Free public data sources

- Ontario GeoHub - Fisheries Management Zone: https://geohub.lio.gov.on.ca/datasets/fisheries-management-zone
- Ontario GeoHub - Bait Management Zones: https://geohub.lio.gov.on.ca/datasets/mnrf::bait-management-zones/about
- Ontario Fishing Regulations Summary: https://www.ontario.ca/document/ontario-fishing-regulations-summary
- Fish ON-Line dataset: https://data.ontario.ca/dataset/fish-on-line
- Open-Meteo: https://open-meteo.com/en/docs

## Phase 1 status

This repository currently includes the project structure and a Phase 1 FastAPI backend with:

- `GET /health`
- `GET /location/report?lat=&lon=`
- `GET /weather?lat=&lon=`
- `POST /chat`

FMZ/BMZ lookup is a placeholder in Phase 1 and intentionally does not hardcode zone outcomes.

## Run backend

1. Create and activate a virtual environment.
2. Install dependencies:

   ```bash
   pip install -r backend/requirements.txt
   ```

3. Start API from `backend/`:

   ```bash
   uvicorn app.main:app --reload
   ```

4. Open docs: `http://127.0.0.1:8000/docs`

## Add FMZ/BMZ files (later phase)

Place free public GeoJSON files at:

- `backend/data/fmz/fmz.geojson`
- `backend/data/bmz/bmz.geojson`

## LLM provider

Set `LLM_PROVIDER` in `.env` (`mock`, `openai`, or `anthropic` adapter-ready pattern). Phase 1 uses mock-safe behavior.

## Safety / legal disclaimer

This app provides guidance using public regulation sources and location data. It is not a legal authority. Fishing regulations can change, and special exceptions may apply to specific waters. Always verify with the official Ontario Fishing Regulations Summary before keeping fish or using bait.

## MVP limitations (current)

- No full regulation parser yet
- No fish image identification endpoint yet
- No mobile implementation yet (folder scaffold only)
- No production auth
