"""Module 1: WASH Rights, Regulatory & Remedy Observatory."""
import csv
from pathlib import Path

def load_verified_statutes(repo_root: Path) -> list[dict[str, str]]:
    path = repo_root / "data" / "reference" / "verified_indonesian_wash_statutes.csv"
    with path.open(encoding="utf-8") as fh:
        return list(csv.DictReader(fh))

def validate_observatory_separation(synthetic_rows: list[dict]) -> bool:
    return all(str(r.get("synthetic_flag", "")).lower() == "true" for r in synthetic_rows)
