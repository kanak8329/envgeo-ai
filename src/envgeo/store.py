"""DuckDB store: query catalogued datasets in place, read-only, with provenance."""
import logging
import re
from dataclasses import dataclass
from pathlib import Path

import duckdb
import pandas as pd

log = logging.getLogger(__name__)

_ID = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
_FORBIDDEN = re.compile(
    r"\b(insert|update|delete|drop|create|alter|attach|detach|copy|pragma|install|load|export|call|set)\b"
    r"|\bread_\w+|\bglob\b|\bhttpfs\b",
    re.I,
)


class UnsafeQuery(ValueError):
    pass


@dataclass
class QueryResult:
    sql: str
    data: pd.DataFrame
    datasets: list  # [{"id": ..., "trust_level": ...}]
    truncated: bool


class Store:
    def __init__(self, catalog, root=".", max_rows=1000):
        self.con = duckdb.connect()
        self.catalog = catalog
        self.max_rows = max_rows
        self.registered = []
        for d in catalog.values():
            if not _ID.match(d.id):
                raise ValueError(f"Dataset id is not a valid SQL name: {d.id}")
            p = Path(root) / d.path
            if p.is_dir():
                pattern = (p / "*" / "*.parquet").as_posix()
            elif p.suffix == ".parquet" and p.exists():
                pattern = p.as_posix()
            else:
                log.warning("Skipping %s: no parquet data at %s", d.id, p)
                continue
            self.con.execute(
                f"CREATE VIEW {d.id} AS SELECT * FROM read_parquet('{pattern}', hive_partitioning=true)"
            )
            self.registered.append(d.id)
        log.info("Store ready, datasets: %s", self.registered)

    def run_query(self, sql: str) -> QueryResult:
        clean = (sql or "").strip().rstrip(";").strip()
        if not clean:
            raise UnsafeQuery("Empty query")
        if ";" in clean:
            raise UnsafeQuery("Only one statement is allowed")
        if not re.match(r"(?is)^\s*(select|with)\b", clean):
            raise UnsafeQuery("Only SELECT queries are allowed")
        if _FORBIDDEN.search(clean):
            raise UnsafeQuery("Query contains a forbidden keyword or function")
        df = self.con.execute(
            f"SELECT * FROM ({clean}) AS q LIMIT {self.max_rows + 1}"
        ).df()
        truncated = len(df) > self.max_rows
        if truncated:
            df = df.iloc[: self.max_rows]
        used = [
            {"id": i, "trust_level": self.catalog[i].trust_level}
            for i in self.registered
            if re.search(rf"\b{i}\b", clean)
        ]
        log.info("Query ok: %d rows, truncated=%s, datasets=%s", len(df), truncated, used)
        return QueryResult(sql=clean, data=df, datasets=used, truncated=truncated)