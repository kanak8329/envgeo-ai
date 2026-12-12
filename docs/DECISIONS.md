# Architectural Decisions

## ADR-001: Local-first operation
- Status: Accepted (assumption, pending supervisor confirmation)
- Decision: All LLM inference and data processing run locally.
- Reason: Lab data must not go to external services without authorization.
- Consequence: Only open-weight models; hardware limits model size.

## ADR-002: Central LLM candidate = qwen3:14b (via Ollama)
- Status: Accepted as candidate; to be compared on paper in Stage 1.
- Evidence (measured on RTX 5060 Ti 16 GB, 2026-12-13):
  - 100% GPU, 9.7 GB, 42.9 tokens/s
  - Correct native tool call (get_weather, city=Tainan)
  - Fluent Traditional Chinese
- Rejected for now: qwen2.5-coder:14b (code-tuned; reported unreliable tool calling, not tested here).
- Known issue: default context is 4096; must raise in Stage 3 and re-check VRAM.

## ADR-003: LLM never computes numbers
- Decision: Numerical results come only from executed tools; the LLM selects tools and explains results.
