from envgeo.catalog import load_catalog
from envgeo.logging_setup import setup_logging
from envgeo.store import Store

setup_logging()
store = Store(load_catalog())
r = store.run_query("SELECT count(*) AS n, count(DISTINCT year) AS years FROM validated_grid_2001_2021")
print(r.data, r.datasets)
r = store.run_query("SELECT year, round(avg(groundwater_level), 2) AS mean_gwl FROM validated_grid_2001_2021 GROUP BY year ORDER BY year")
print(r.data.head(3), r.sql)