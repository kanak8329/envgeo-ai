"""Tools the LLM may call. Results carry provenance; errors are returned as data."""
import json
import logging
from dataclasses import asdict

from envgeo.store import UnsafeQuery

log = logging.getLogger(__name__)
LLM_ROWS = 50

TOOL_SCHEMAS = [
    {"type": "function", "function": {
        "name": "describe_datasets",
        "description": "List available datasets with metadata (source, license, CRS, units, "
                       "trust level, known issues) and column names. Call this before writing SQL.",
        "parameters": {"type": "object", "properties": {
            "dataset_id": {"type": "string", "description": "Optional dataset id; omit to list all"}},
            "required": []}}},
    {"type": "function", "function": {
        "name": "run_sql",
        "description": "Run ONE read-only DuckDB SELECT query. Use exact dataset and column names "
                       "from describe_datasets.",
        "parameters": {"type": "object", "properties": {"sql": {"type": "string"}},
                       "required": ["sql"]}}},
]


class ToolBox:
    def __init__(self, store, catalog):
        self.store = store
        self.catalog = catalog

    def describe_datasets(self, dataset_id=None):
        ids = [dataset_id] if dataset_id else list(self.store.registered)
        out = []
        for i in ids:
            if i not in self.store.registered:
                return {"ok": False,
                        "error": f"Unknown or unavailable dataset: {i}. Available: {self.store.registered}"}
            d = asdict(self.catalog[i])
            d["columns"] = [{"name": c[0], "type": c[1]}
                            for c in self.store.con.execute(f"DESCRIBE {i}").fetchall()]
            out.append(d)
        return {"ok": True, "datasets": out}

    def run_sql(self, sql):
        try:
            r = self.store.run_query(sql)
        except UnsafeQuery as e:
            return {"ok": False, "error": f"Rejected: {e}"}
        except Exception as e:
            log.warning("SQL failed: %s", e)
            return {"ok": False, "error": f"SQL error: {e}"}
        rows = json.loads(r.data.head(LLM_ROWS).to_json(orient="records", date_format="iso"))
        return {"ok": True, "sql": r.sql, "n_rows": len(r.data), "rows_shown": len(rows),
                "truncated": r.truncated, "datasets": r.datasets, "rows": rows}

    def call(self, name, arguments):
        fns = {"describe_datasets": self.describe_datasets, "run_sql": self.run_sql}
        if name not in fns:
            return {"ok": False, "error": f"No such tool: {name}. Available: {sorted(fns)}"}
        try:
            result = fns[name](**(arguments or {}))
        except TypeError as e:
            result = {"ok": False, "error": f"Bad arguments: {e}"}
        log.info("Tool %s -> ok=%s", name, result.get("ok"))
        return result