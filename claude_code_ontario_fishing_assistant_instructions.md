# Claude Code Master Instruction File
# Ontario Fishing Assistant App Using Free Public Data + LLM

## 0. Project Name
Ontario Fishing Assistant

## 1. Product Goal
Build a personal mobile-first fishing assistant for Ontario. The app should detect the user's GPS location, identify the Fisheries Management Zone (FMZ), identify the Bait Management Zone (BMZ), retrieve relevant free public fishing regulation information from official/public internet sources, and use an LLM to explain the answer in plain English.

The app should answer questions such as:

- Where am I fishing?
- What FMZ am I in?
- What BMZ am I in?
- Can I keep yellow perch here with a Sport Fishing Licence?
- Is this season open or closed?
- What is the catch and possession limit?
- Can I use this bait here?
- Is the weather good for perch fishing?
- I caught this fish. Should I keep it or release it?

Important principle:
The app must not rely on private or manually owned fishing regulation data. It must use free official/public data available online and clearly show source links whenever possible.

## 2. Non-Negotiable Rules

1. The LLM must never guess legal fishing rules.
2. The LLM must answer legal/regulation questions only from retrieved source data.
3. Every regulation answer should include the source name and source URL when available.
4. If the app cannot verify a rule, it must say:
   "I could not verify this from official/public data. Please check the Ontario Fishing Regulations Summary before keeping the fish."
5. Fish photo identification must never be treated as final. The app must ask the user to confirm the species.
6. The first MVP should avoid building a large manual regulation database.
7. Use cached public data only to improve speed and offline tolerance, not as an unsupported legal source.
8. Always separate:
   - location lookup
   - regulation retrieval
   - LLM explanation
   - weather/fishing advice

## 3. Recommended MVP Technology Stack

Use this stack unless there is a strong reason not to:

- Mobile app: React Native with Expo
- Backend: Python FastAPI
- GIS/location processing: GeoPandas, Shapely, PyProj
- Public data cache: local files under /data
- Optional lightweight DB: SQLite first; PostgreSQL/PostGIS later only if needed
- LLM: Claude API or OpenAI API through a clean adapter interface
- Weather: Open-Meteo API because it is free for non-commercial use and does not require an API key
- Maps: OpenStreetMap tiles or Mapbox free tier
- File format: GeoJSON / JSON / PDF text cache

Do not start with Spring Boot for MVP. Keep the first version simple, AI-friendly, and easy to modify through Claude Code.

## 4. Official/Public Data Sources To Use

Use these sources as the starting point:

### 4.1 Fisheries Management Zone Data
Source: Ontario GeoHub - Fisheries Management Zone
Purpose: Determine FMZ from GPS coordinates.
URL:
https://geohub.lio.gov.on.ca/datasets/fisheries-management-zone

### 4.2 Bait Management Zone Data
Source: Ontario GeoHub - Bait Management Zones
Purpose: Determine BMZ from GPS coordinates.
URL:
https://geohub.lio.gov.on.ca/datasets/mnrf::bait-management-zones/about

### 4.3 Ontario Fishing Regulations Summary
Source: Ontario.ca
Purpose: Official recreational fishing rules, seasons, licence limits, FMZ-specific rules, exceptions.
URL:
https://www.ontario.ca/document/ontario-fishing-regulations-summary

### 4.4 Fish ON-Line Dataset
Source: Ontario Data Catalogue
Purpose: Waterbody information, species data, fishing-related location data.
URL:
https://data.ontario.ca/dataset/fish-on-line

### 4.5 Weather API
Source: Open-Meteo
Purpose: Free weather forecast by latitude/longitude.
Docs:
https://open-meteo.com/en/docs

## 5. Target Architecture

```text
[React Native / Expo Mobile App]
        |
        | HTTPS API calls
        v
[Python FastAPI Backend]
        |
        |-- Location Service
        |     |-- loads FMZ GeoJSON
        |     |-- loads BMZ GeoJSON
        |     |-- checks which polygon contains GPS point
        |
        |-- Regulation Retriever
        |     |-- fetches/caches Ontario Fishing Regulations Summary
        |     |-- retrieves relevant sections by FMZ/species/licence/date
        |
        |-- Weather Service
        |     |-- calls Open-Meteo API
        |
        |-- LLM Assistant Service
        |     |-- receives user question
        |     |-- calls backend tools
        |     |-- summarizes only verified retrieved content
        |
        |-- Optional Fish Vision Service
              |-- identifies likely species from uploaded image
              |-- asks user to confirm species
```

## 6. Repository Structure

Create this structure:

```text
ontario-fishing-assistant/
  README.md
  .gitignore
  .env.example
  docker-compose.yml

  backend/
    README.md
    pyproject.toml
    requirements.txt
    app/
      main.py
      config.py
      models/
        location_models.py
        regulation_models.py
        chat_models.py
        weather_models.py
      routers/
        health_router.py
        location_router.py
        regulation_router.py
        weather_router.py
        chat_router.py
      services/
        geo_data_service.py
        location_service.py
        regulation_source_service.py
        regulation_retriever.py
        weather_service.py
        llm_service.py
        fish_vision_service.py
      tools/
        download_public_data.py
        inspect_geojson.py
      data/
        README.md
        fmz/
        bmz/
        regulations/
        fish_online/
      tests/
        test_health.py
        test_location_service.py
        test_weather_service.py
        test_regulation_retriever.py

  mobile/
    README.md
    package.json
    app.json
    src/
      screens/
        HomeScreen.tsx
        LocationReportScreen.tsx
        ChatScreen.tsx
        WeatherScreen.tsx
        SpeciesRulesScreen.tsx
      components/
        LocationCard.tsx
        SourceLinkCard.tsx
        ChatBubble.tsx
      services/
        apiClient.ts
        locationClient.ts
      types/
        apiTypes.ts

  docs/
    architecture.md
    data-sources.md
    llm-safety-rules.md
    api-contracts.md
    testing-plan.md
```

## 7. Backend API Contracts

### 7.1 Health Check

```http
GET /health
```

Response:

```json
{
  "status": "ok",
  "service": "ontario-fishing-assistant-backend"
}
```

### 7.2 Location Report

```http
GET /location/report?lat=43.6532&lon=-79.3832
```

Response:

```json
{
  "lat": 43.6532,
  "lon": -79.3832,
  "fmz": {
    "zone": "16",
    "source_name": "Ontario GeoHub - Fisheries Management Zone",
    "source_url": "https://geohub.lio.gov.on.ca/datasets/fisheries-management-zone"
  },
  "bmz": {
    "zone": "Southern BMZ",
    "source_name": "Ontario GeoHub - Bait Management Zones",
    "source_url": "https://geohub.lio.gov.on.ca/datasets/mnrf::bait-management-zones/about"
  },
  "warnings": []
}
```

If no zone found:

```json
{
  "lat": 43.6532,
  "lon": -79.3832,
  "fmz": null,
  "bmz": null,
  "warnings": [
    "Could not determine FMZ/BMZ from cached public data. Refresh data or verify manually."
  ]
}
```

### 7.3 Weather

```http
GET /weather?lat=43.6532&lon=-79.3832
```

Response:

```json
{
  "lat": 43.6532,
  "lon": -79.3832,
  "temperature_c": 18.4,
  "wind_speed_kmh": 12.1,
  "precipitation_probability": 20,
  "cloud_cover": 65,
  "source_name": "Open-Meteo",
  "source_url": "https://open-meteo.com/en/docs"
}
```

### 7.4 Regulation Retrieval

```http
GET /regulations/query?fmz=16&species=yellow%20perch&licence=sport&date=2026-05-04
```

Response:

```json
{
  "query": {
    "fmz": "16",
    "species": "yellow perch",
    "licence": "sport",
    "date": "2026-05-04"
  },
  "verified": true,
  "snippets": [
    {
      "title": "Ontario Fishing Regulations Summary - FMZ 16",
      "text": "Relevant retrieved text goes here...",
      "source_url": "https://www.ontario.ca/document/ontario-fishing-regulations-summary"
    }
  ],
  "warnings": []
}
```

If not found:

```json
{
  "verified": false,
  "snippets": [],
  "warnings": [
    "Could not verify this rule from retrieved public regulation data."
  ]
}
```

### 7.5 Chat

```http
POST /chat
```

Request:

```json
{
  "message": "Can I keep yellow perch here with a sport licence?",
  "lat": 43.6532,
  "lon": -79.3832,
  "licence_type": "sport",
  "date": "2026-05-04"
}
```

Response:

```json
{
  "answer": "You appear to be in FMZ 16 and Southern BMZ. I found the relevant Ontario regulation source, but you should verify the species and current rule before keeping the fish...",
  "sources": [
    {
      "name": "Ontario Fishing Regulations Summary",
      "url": "https://www.ontario.ca/document/ontario-fishing-regulations-summary"
    },
    {
      "name": "Ontario GeoHub - Fisheries Management Zone",
      "url": "https://geohub.lio.gov.on.ca/datasets/fisheries-management-zone"
    }
  ],
  "confidence": "source-backed",
  "warnings": []
}
```

## 8. LLM Behaviour Requirements

Create an LLM service with a strict system prompt.

### 8.1 System Prompt

```text
You are an Ontario fishing regulation assistant for a personal fishing app.

You must follow these rules:

1. Never guess legal fishing rules.
2. Never answer fishing season, possession, catch limit, size limit, bait movement, or licence questions from memory.
3. Use only the retrieved source snippets and backend tool results provided to you.
4. If the retrieved data is incomplete, say that you cannot verify the answer and tell the user to check the official Ontario Fishing Regulations Summary.
5. Always mention the FMZ and BMZ when location data is available.
6. Always include source names in the answer when legal/regulation information is used.
7. For fish image identification, explain that the user must confirm the species before relying on regulation guidance.
8. For weather/fishing quality advice, you may provide practical non-legal advice, but clearly separate it from regulation advice.
9. Keep answers short, practical, and safety-first.
```

### 8.2 LLM Tool/Function Contracts

Implement these backend tools as normal Python functions. The chat router should call them before sending context to the LLM.

```python
def get_location_report(lat: float, lon: float) -> dict:
    """Return FMZ, BMZ, source URLs, and warnings for a GPS coordinate."""


def retrieve_regulation_snippets(fmz: str, species: str | None, licence_type: str | None, date: str | None) -> dict:
    """Retrieve relevant official/public regulation text snippets. Do not invent rules."""


def get_weather_report(lat: float, lon: float) -> dict:
    """Return current/forecast weather from Open-Meteo."""


def identify_fish_from_image(image_bytes: bytes) -> dict:
    """Return likely species, confidence, and warning that user must confirm."""
```

## 9. Regulation Retrieval Strategy

For MVP, do not attempt to perfectly parse every legal table into structured data.

Instead:

1. Download/cache the Ontario Fishing Regulations Summary page/PDF.
2. Extract text into local cache.
3. Split text into chunks by headings, FMZ, species, and regulation sections.
4. Search chunks using keyword matching first:
   - FMZ number
   - species name
   - licence type
   - season
   - possession limit
   - catch limit
   - bait
5. Send only the relevant snippets to the LLM.
6. The LLM summarizes the snippets.
7. If snippets are weak or missing, return an uncertainty warning.

Later improvement:
Build a structured rules table from official sources, but this is not required for the MVP.

## 10. Location Data Strategy

For MVP:

1. Create a script:

```bash
python backend/app/tools/download_public_data.py
```

2. The script should download or guide the user to download:
   - FMZ GeoJSON from Ontario GeoHub
   - BMZ GeoJSON from Ontario GeoHub

3. Store files under:

```text
backend/app/data/fmz/fmz.geojson
backend/app/data/bmz/bmz.geojson
```

4. Load the files using GeoPandas.
5. Convert GPS coordinate into a Shapely Point.
6. Find the polygon that contains the point.
7. Return the matching FMZ/BMZ attributes.

If direct download URL from GeoHub is not obvious, implement a clear manual fallback:

```text
Please download the GeoJSON from the Ontario GeoHub page and place it here:
backend/app/data/fmz/fmz.geojson
backend/app/data/bmz/bmz.geojson
```

## 11. Weather Fishing Advice Strategy

Use Open-Meteo API.

Example URL pattern:

```text
https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,precipitation,cloud_cover,wind_speed_10m&hourly=temperature_2m,precipitation_probability,cloud_cover,wind_speed_10m&timezone=auto
```

The LLM can provide practical fishing advice based on weather, but it must not present weather advice as legal advice.

Example:

```text
Weather looks reasonable for perch fishing: light wind, moderate cloud cover, and low precipitation. This is fishing-condition advice only. Regulation rules still depend on FMZ, species, season, and licence type.
```

## 12. Fish Photo Feature - Later Phase

Do not build this in the first MVP unless core location + rules + chat are already working.

When implemented:

1. Add endpoint:

```http
POST /fish/identify
```

2. Response:

```json
{
  "likely_species": "yellow perch",
  "confidence": 0.78,
  "user_must_confirm": true,
  "warning": "Fish identification may be wrong. Confirm species before keeping the fish."
}
```

3. After confirmation, ask the rules endpoint.

Never return:

```text
Definitely keep it.
```

Prefer:

```text
If this is confirmed as yellow perch, and if the retrieved regulation source confirms the season and limits for your FMZ, then it may be legal to keep. Please verify the official source shown below.
```

## 13. Mobile App Screens

### 13.1 Home Screen

Buttons:

- Check My Fishing Location
- Ask Fishing Assistant
- Weather for Fishing
- Check Fish Rules
- Upload Fish Photo - later

### 13.2 Location Report Screen

Shows:

- Current GPS coordinates
- FMZ
- BMZ
- Source links
- Warning if not verified

### 13.3 Chat Screen

User can ask:

- Can I keep yellow perch here?
- What bait can I use here?
- Is the weather good for perch fishing?
- What is my FMZ?

The mobile app sends GPS automatically with each chat request when permission is granted.

### 13.4 Species Rules Screen

Inputs:

- Species
- Licence type: Sport / Conservation
- Date defaults to today
- GPS defaults to current location

### 13.5 Weather Screen

Shows:

- Temperature
- Wind
- Cloud cover
- Precipitation probability
- Simple fishing condition summary

## 14. MVP Development Plan For Claude Code

Build in this exact order.

### Task 1 - Create Backend Skeleton

Prompt to execute:

```text
Create a Python FastAPI backend under /backend.
Add routers for health, location, weather, regulations, and chat.
Add Pydantic models for request and response objects.
Add /health endpoint.
Add requirements.txt.
Add README with local run instructions.
Do not implement real regulation logic yet.
```

Acceptance criteria:

- `uvicorn app.main:app --reload` runs
- `/health` returns status ok
- Project has clean folder structure

### Task 2 - Add Weather Service

Prompt:

```text
Implement weather_service.py using the free Open-Meteo API.
Add GET /weather?lat=&lon=.
Return current temperature, wind speed, precipitation, cloud cover, source name, and source URL.
Add error handling and unit tests with mocked HTTP responses.
```

Acceptance criteria:

- Weather endpoint works with Toronto coordinates
- No API key required
- Failures return helpful errors

### Task 3 - Add FMZ/BMZ Location Service With Manual GeoJSON Support

Prompt:

```text
Implement geo_data_service.py and location_service.py.
Load FMZ GeoJSON from backend/app/data/fmz/fmz.geojson.
Load BMZ GeoJSON from backend/app/data/bmz/bmz.geojson.
Use GeoPandas/Shapely to find the polygon containing lat/lon.
Add GET /location/report?lat=&lon=.
If files are missing, return a clear message telling the user where to place the free public GeoJSON files.
Do not hardcode zone results.
```

Acceptance criteria:

- Missing files produce friendly warning
- If GeoJSON exists, service does polygon lookup
- Response includes source URLs

### Task 4 - Add Public Data Download Helper

Prompt:

```text
Create backend/app/tools/download_public_data.py.
The script should document the official source URLs for FMZ and BMZ data.
If direct automated download is difficult, print clear manual download instructions.
The script should create folders:
backend/app/data/fmz
backend/app/data/bmz
backend/app/data/regulations
backend/app/data/fish_online
```

Acceptance criteria:

- Running script creates folders
- Script prints official source URLs
- Script does not use private data

### Task 5 - Add Regulation Source Cache

Prompt:

```text
Implement regulation_source_service.py.
Fetch the Ontario Fishing Regulations Summary page from Ontario.ca.
Cache the raw HTML/text under backend/app/data/regulations.
Add a function get_regulation_text().
Add tests with mocked HTTP.
Include source URL in all responses.
```

Acceptance criteria:

- Service can fetch/cache regulation text
- If online fetch fails, it uses cached file if available
- If no cache exists, it returns source_required warning

### Task 6 - Add Regulation Retriever

Prompt:

```text
Implement regulation_retriever.py.
Given FMZ, species, licence_type, and date, search cached regulation text for relevant snippets.
Use keyword search first.
Return snippets with source URL.
Do not interpret legal rules in code yet.
Do not invent missing values.
```

Acceptance criteria:

- Query returns snippets or clear not-verified warning
- No hardcoded fishing limits
- Unit tests cover found and not-found cases

### Task 7 - Add Chat Endpoint With LLM Adapter

Prompt:

```text
Implement llm_service.py with an adapter interface.
Create POST /chat.
The chat endpoint should:
1. Accept message, lat, lon, licence_type, date.
2. Call location report if lat/lon provided.
3. Detect if weather is requested and call weather service.
4. Detect if regulation is requested and call regulation retriever.
5. Send only gathered context to the LLM.
6. Apply the strict system prompt from this instruction file.
7. Return answer, sources, confidence, and warnings.
Add a mock LLM mode for local testing without API keys.
```

Acceptance criteria:

- Chat works in mock mode
- Chat does not answer legal questions without retrieved snippets
- Sources are returned

### Task 8 - Create Mobile App Skeleton

Prompt:

```text
Create a React Native Expo app under /mobile.
Add screens: Home, LocationReport, Chat, Weather, SpeciesRules.
Add apiClient.ts to call backend.
Add location permission handling using Expo Location.
Keep UI simple and clean.
```

Acceptance criteria:

- App runs with Expo
- Home screen navigates to other screens
- Backend base URL configurable

### Task 9 - Implement Location Report Screen

Prompt:

```text
Implement LocationReportScreen.
Ask for GPS permission.
Call /location/report with current lat/lon.
Display FMZ, BMZ, source links, and warnings.
```

Acceptance criteria:

- User can see GPS, FMZ/BMZ result, and source links
- Friendly error if location permission denied

### Task 10 - Implement Chat Screen

Prompt:

```text
Implement ChatScreen.
Send user message plus current GPS to /chat.
Display assistant answer, warnings, and source links.
Add sample prompt chips:
- Check my position and give me a fishing report
- Can I keep yellow perch here?
- Is the weather good for perch fishing?
- What bait rules apply here?
```

Acceptance criteria:

- Chat sends GPS automatically when available
- Sources are visible
- Warnings are visible

## 15. Environment Variables

Create `.env.example`:

```env
APP_ENV=local
LLM_PROVIDER=mock
ANTHROPIC_API_KEY=
OPENAI_API_KEY=
REGULATION_SOURCE_URL=https://www.ontario.ca/document/ontario-fishing-regulations-summary
FMZ_SOURCE_URL=https://geohub.lio.gov.on.ca/datasets/fisheries-management-zone
BMZ_SOURCE_URL=https://geohub.lio.gov.on.ca/datasets/mnrf::bait-management-zones/about
OPEN_METEO_BASE_URL=https://api.open-meteo.com/v1/forecast
```

## 16. Testing Plan

### Backend Tests

Test:

- Health endpoint
- Weather service with mocked Open-Meteo response
- Location service when GeoJSON files are missing
- Location service when sample polygon contains a point
- Regulation cache when online fetch succeeds
- Regulation cache when online fetch fails but local cache exists
- Regulation retriever returns snippets
- Chat endpoint refuses to guess when no snippets are available

### Mobile Tests

Test manually:

- App opens
- Location permission accepted
- Location permission denied
- Backend unavailable
- Chat answer with sources
- Weather answer

## 17. Safety and Legal Disclaimer Text

Use this disclaimer in the app footer or About screen:

```text
This app provides guidance using public regulation sources and location data. It is not a legal authority. Fishing regulations can change, and special exceptions may apply to specific waters. Always verify with the official Ontario Fishing Regulations Summary before keeping fish or using bait.
```

## 18. README Requirements

The root README must explain:

1. Project purpose
2. Free public data sources
3. How to run backend
4. How to run mobile app
5. How to add FMZ/BMZ GeoJSON files
6. How to configure LLM provider
7. Safety/legal disclaimer
8. MVP limitations

## 19. What Not To Build Yet

Do not build these in the MVP:

- Full manual fishing rules database
- User accounts
- Payment
- Social sharing
- Offline maps
- Production authentication
- Fish image recognition
- Catch log
- PostgreSQL/PostGIS
- Admin dashboard

Add these later only after MVP works.

## 20. Final MVP Definition

The MVP is successful when:

1. User opens mobile app.
2. App detects GPS.
3. App identifies FMZ/BMZ from free public GeoJSON data.
4. User asks a fishing question.
5. Backend retrieves relevant public regulation/weather data.
6. LLM explains the answer without guessing.
7. App shows sources and warnings.

