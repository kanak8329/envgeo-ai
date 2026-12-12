# Agent Rules: Environmental & Geospatial AI Platform

## Context
Private, modular, multi-model environmental AI platform for an NCKU geomatics lab.
First domain: groundwater. Research-grade, not a chatbot.
The owner is learning the architecture and wants to understand every decision.

## Working rules
1. Do only the task given. Do not create files, folders, or modules not requested.
2. Do not add dependencies without explaining why and getting approval.
3. State your plan in a few lines and wait for OK before writing code.
4. After changes, explain what changed and why, briefly.
5. Never generate the whole application at once.
6. No hardcoded secrets. Use environment variables; .env is gitignored.
7. Every module needs logging, error handling, and tests.
8. Propose commit messages; the owner runs git commit.
9. Never delete or overwrite files in data/. Treat data as read-only.
10. Never run git push.

## Scientific integrity
- Never invent numbers, statistics, or model capabilities.
- Numbers come only from executed code or verified models.
- Keep units, CRS, time range, and source with every result.
- Taiwan files use ROC years (Gregorian = ROC + 1911). Always check.
- Do not send lab data to external services.

## Environment
- Windows 11, PowerShell. Python venv in .venv.
- GPU: RTX 5060 Ti 16 GB. Verify CUDA support; do not assume.
- Central LLM candidate: qwen3:14b via Ollama (see docs/DECISIONS.md).
