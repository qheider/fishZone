# Backend (FastAPI)

Phase 1 backend for the Ontario Fishing Assistant.

## Endpoints

- `GET /health`
- `GET /location/report?lat=&lon=`
- `GET /weather?lat=&lon=`
- `POST /chat`

## Quick start

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Notes

- FMZ/BMZ lookup is placeholder-only in Phase 1.
- Regulation answers are never guessed; if source data is unavailable, responses include `source_required`.
