from app.config import settings
from app.models.chat_models import ChatRequest, ChatResponse, SourceItem
from app.services.location_service import get_location_report
from app.services.regulation_retriever import retrieve_regulation_snippets
from app.services.weather_service import get_weather_report


LEGAL_KEYWORDS = {
    "keep",
    "legal",
    "season",
    "limit",
    "possession",
    "catch",
    "bait",
    "licence",
    "license",
    "closed",
    "open",
}

WEATHER_KEYWORDS = {"weather", "wind", "temperature", "rain", "cloud", "forecast"}


async def respond_to_chat(request: ChatRequest) -> ChatResponse:
    message_lower = request.message.lower()

    sources: list[SourceItem] = []
    warnings: list[str] = []
    sections: list[str] = []

    location_report = None
    if request.lat is not None and request.lon is not None:
        location_report = get_location_report(lat=request.lat, lon=request.lon)
        if location_report.fmz == "source_required" or location_report.bmz == "source_required":
            warnings.append("source_required")
        sources.append(SourceItem(name="Ontario GeoHub", url=settings.fmz_source_url))
        sources.append(SourceItem(name="Ontario GeoHub", url=settings.bmz_source_url))

    wants_weather = any(keyword in message_lower for keyword in WEATHER_KEYWORDS)
    wants_legal = any(keyword in message_lower for keyword in LEGAL_KEYWORDS)

    if wants_weather and request.lat is not None and request.lon is not None:
        weather = await get_weather_report(lat=request.lat, lon=request.lon)
        warnings.extend(weather.warnings)
        sources.append(SourceItem(name=weather.source_name, url=weather.source_url))
        sections.append(
            f"Weather at your location: {weather.temperature_c}°C, wind {weather.wind_speed_kmh} km/h, cloud cover {weather.cloud_cover}%, precipitation probability {weather.precipitation_probability}%."
        )

    if wants_legal:
        fmz_value = (
            location_report.fmz
            if location_report and location_report.fmz != "source_required"
            else None
        )
        regulation = retrieve_regulation_snippets(
            fmz=fmz_value,
            species=None,
            licence_type=request.licence_type,
            date=request.date,
        )
        warnings.extend(regulation["warnings"])
        source = regulation["source"]
        sources.append(SourceItem(name=source["name"], url=source["url"]))

        if not regulation["verified"]:
            answer = (
                "I could not verify this from official/public data. Please check the Ontario Fishing Regulations Summary before keeping the fish."
            )
            return ChatResponse(
                answer=answer,
                sources=_dedupe_sources(sources),
                confidence="source_required",
                warnings=_dedupe_warnings(warnings + ["source_required"]),
            )

    if (
        location_report
        and location_report.fmz != "source_required"
        and location_report.bmz != "source_required"
    ):
        sections.append(f"You appear to be in FMZ {location_report.fmz} and BMZ {location_report.bmz}.")
    elif location_report:
        sections.append("I could not fully determine your FMZ/BMZ yet from local public data.")

    if not sections:
        sections.append(
            "I can help with location, weather, and source-backed regulation guidance. For legal rules, I only answer when official/public source snippets are available."
        )

    return ChatResponse(
        answer=" ".join(sections),
        sources=_dedupe_sources(sources),
        confidence="informational" if not wants_legal else "source_required",
        warnings=_dedupe_warnings(warnings),
    )


def _dedupe_sources(sources: list[SourceItem]) -> list[SourceItem]:
    seen: set[tuple[str, str]] = set()
    deduped: list[SourceItem] = []
    for source in sources:
        key = (source.name, source.url)
        if key not in seen:
            seen.add(key)
            deduped.append(source)
    return deduped


def _dedupe_warnings(warnings: list[str]) -> list[str]:
    return list(dict.fromkeys(warnings))


SYSTEM_PROMPT = """You are an Ontario fishing regulation assistant for a personal fishing app.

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
"""


def llm_provider_name() -> str:
    return settings.llm_provider
