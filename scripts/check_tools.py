from envgeo.catalog import load_catalog
from envgeo.logging_setup import setup_logging
from envgeo.store import Store
from envgeo.tools import ToolBox

setup_logging()
cat = load_catalog()
box = ToolBox(Store(cat), cat)
d = box.call("describe_datasets", {})["datasets"][0]
print(d["id"], d["trust_level"], [c["name"] for c in d["columns"]][:6], "...")
r = box.call("run_sql", {"sql": "SELECT year, round(avg(rainfall), 1) AS rain FROM validated_grid_2001_2021 GROUP BY year ORDER BY year LIMIT 3"})
print(r["rows"], r["datasets"])
print(box.call("run_sql", {"sql": "DELETE FROM validated_grid_2001_2021"}))