from pathlib import Path


def inspect(path: str) -> dict:
    file_path = Path(path)
    return {
        "exists": file_path.exists(),
        "path": str(file_path),
    }
