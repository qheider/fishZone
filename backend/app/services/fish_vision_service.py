def identify_fish_from_image(image_bytes: bytes) -> dict:
    _ = image_bytes
    return {
        "likely_species": None,
        "confidence": 0.0,
        "user_must_confirm": True,
        "warning": "source_required",
    }
