import pandas as pd

from envgeo.catalog import Dataset
from envgeo.store import Store
from envgeo.tools import ToolBox


def make_box(tmp_path):
    d = tmp_path / "data" / "demo" / "year=2020"
    d.mkdir(parents=True)
    pd.DataFrame({"x": [1.0, float("nan"), 3.0]}).to_parquet(d / "a.parquet")
    ds = Dataset(id="demo", name="Demo", path="data/demo",
                 trust_level="unverified", units={"x": "m"})
    cat = {"demo": ds}
    return ToolBox(Store(cat, root=tmp_path), cat)


def test_describe_all(tmp_path):
    res = make_box(tmp_path).call("describe_datasets", {})
    d = res["datasets"][0]
    assert res["ok"] and d["trust_level"] == "unverified"
    assert "x" in [c["name"] for c in d["columns"]]


def test_describe_unknown(tmp_path):
    assert make_box(tmp_path).call("describe_datasets", {"dataset_id": "nope"})["ok"] is False


def test_run_sql_provenance(tmp_path):
    res = make_box(tmp_path).call("run_sql", {"sql": "SELECT x FROM demo ORDER BY x"})
    assert res["ok"] and res["datasets"][0]["trust_level"] == "unverified"
    assert None in [r["x"] for r in res["rows"]]


def test_run_sql_rejected(tmp_path):
    res = make_box(tmp_path).call("run_sql", {"sql": "DROP VIEW demo"})
    assert res["ok"] is False and "Rejected" in res["error"]


def test_unknown_tool(tmp_path):
    res = make_box(tmp_path).call("predict_flood", {})
    assert res["ok"] is False and "No such tool" in res["error"]


def test_bad_arguments(tmp_path):
    assert make_box(tmp_path).call("run_sql", {"query": "x"})["ok"] is False


def test_sql_error_returned(tmp_path):
    assert make_box(tmp_path).call("run_sql", {"sql": "SELECT nope FROM demo"})["ok"] is False