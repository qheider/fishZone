from app.config import settings


def retrieve_regulation_snippets(
    fmz: str | None,
    species: str | None,
    licence_type: str | None,
    date: str | None,
) -> dict:
    _ = (fmz, species, licence_type, date)
    return {
        "verified": False,
        "snippets": [],
        "warnings": ["source_required", "Could not verify this rule from retrieved public regulation data."],
        "source": {
            "name": "Ontario Fishing Regulations Summary",
            "url": settings.regulation_source_url,
        },
    }
