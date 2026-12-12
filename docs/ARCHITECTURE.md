# Architecture (v0.1, Stage 1 draft)

## Principle
The LLM selects tools and explains results. It never computes numbers.
Every numeric claim comes from an executed tool and carries provenance.

## Data flow
User question (Streamlit chat)
  -> Central LLM (qwen3:14b via Ollama, tool calling)
  -> Router: picks a tool from the Registry (refuses if none fits)
  -> Tool executes (DuckDB SQL, stats, later specialist models)
  -> Validation engine checks inputs and outputs
  -> Result package: data source, method, operation, numbers, figure, limits
  -> LLM explains the package (it may not add numbers)

## Components (build order)
1. Data catalog: metadata for every dataset (source, license, CRS, units, datum, time range, trust level).
2. DuckDB store: Parquet/GeoParquet queried in place, never loaded into LLM context.
3. Tools: parameterized functions (trend, spatial query, compare periods). No free-form LLM-written code at first.
4. Registry: YAML entries for tools and models (domain, tasks, I/O, license, hardware, version, evaluation).
5. Router: single-agent tool loop. Multi-agent only if measured to help.
6. Validation engine: CRS, units, ROC-year, datum, missing data, jump detection, provenance.
7. UI: Streamlit MVP, FastAPI later.

## Trust levels for data
- observed: raw measurements with known source
- derived: computed from observed (method known)
- unverified: origin or method unknown (e.g. data/validated groundwater_level)
The LLM must state the trust level when reporting results.

## Planned repo layout (created stage by stage, not now)
src/envgeo/{catalog,tools,registry,router,validation,llm}/
tests/  configs/  docs/  scripts/  data/ (gitignored)

## Out of scope for now
Specialist foundation models (Prithvi, Aurora), fine-tuning, multi-agent orchestration,
LiDAR, air quality, soil moisture.
