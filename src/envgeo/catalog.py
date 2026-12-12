"""Dataset catalog: what each dataset is, where it came from, how far to trust it."""
import logging
from dataclasses import dataclass, field
from pathlib import Path

import yaml

log = logging.getLogger(__name__)

TRUST_LEVELS = ("observed", "derived", "unverified")


@dataclass
class Dataset:
    id: str
    name: str
    path: str
    trust_level: str
    format: str = "unknown"
    source: str = "unknown"
    license: str = "unknown"
    crs: str = "unknown"
    datum: str = "unknown"
    time_range: str = "unknown"
    resolution: str = "unknown"
    units: dict = field(default_factory=dict)
    known_issues: list = field(default_factory=list)
    notes: str = ""


def load_catalog(path="configs/catalog.yaml") -> dict:
    raw = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
    catalog = {}
    for entry in raw.get("datasets", []):
        missing = [k for k in ("id", "name", "path", "trust_level") if not entry.get(k)]
        if missing:
            raise ValueError(f"Catalog entry {entry.get('id', '?')} missing: {missing}")
        if entry["trust_level"] not in TRUST_LEVELS:
            raise ValueError(f"{entry['id']}: trust_level must be one of {TRUST_LEVELS}")
        if entry["id"] in catalog:
            raise ValueError(f"Duplicate dataset id: {entry['id']}")
        catalog[entry["id"]] = Dataset(**entry)
    log.info("Loaded %d catalog entries", len(catalog))
    return catalog


def missing_paths(catalog: dict, root=".") -> list:
    """Dataset ids whose path does not exist (data/ is gitignored, so check locally)."""
    return [d.id for d in catalog.values() if not (Path(root) / d.path).exists()]