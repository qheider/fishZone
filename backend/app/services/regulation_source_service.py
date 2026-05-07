from pathlib import Path

from app.config import settings


DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "regulations"
CACHE_FILE = DATA_DIR / "ontario_regulations_cache.txt"


def get_regulation_text() -> dict:
    if CACHE_FILE.exists():
        return {
            "ok": True,
            "source_url": settings.regulation_source_url,
            "text": CACHE_FILE.read_text(encoding="utf-8"),
            "warnings": [],
        }

    return {
        "ok": False,
        "source_url": settings.regulation_source_url,
        "text": "",
        "warnings": ["source_required"],
    }
