import pandas as pd
import pytest

from envgeo.catalog import Dataset
from envgeo.store import Store, UnsafeQuery


def make_store(tmp_path, n=5, max_rows=1000, path="data/demo"):
    d = tmp_path / "data" / "demo" / "year=2020"
    d.mkdir(parents=True)
    pd.DataFrame({"x": range(n)}).to_parquet(d / "a.parquet")
    ds = Dataset(id="demo", name="Demo", path=path, trust_level="derived")
    return Store({"demo": ds}, root=tmp_path, max_rows=max_rows)


def test_select_and_provenance(tmp_path):
    res = make_store(tmp_path).run_query("SELECT count(*) AS n FROM demo;")
    assert int(res.data["n"][0]) == 5
    assert res.datasets == [{"id": "demo", "trust_level": "derived"}]
    assert res.truncated is False


def test_truncation(tmp_path):
    res = make_store(tmp_path, n=10, max_rows=3).run_query("SELECT * FROM demo")
    assert len(res.data) == 3 and res.truncated is True


@pytest.mark.parametrize("bad", [
    "DROP VIEW demo",
    "SELECT * FROM read_parquet('x.parquet')",
    "SELECT 1; SELECT 2",
    "",
])
def test_unsafe_rejected(tmp_path, bad):
    with pytest.raises(UnsafeQuery):
        make_store(tmp_path).run_query(bad)


def test_missing_path_skipped(tmp_path):
    assert make_store(tmp_path, path="data/nope").registered == []