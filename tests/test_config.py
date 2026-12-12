from envgeo.config import get_settings

def test_defaults(monkeypatch):
    monkeypatch.delenv("ENVGEO_LLM_MODEL", raising=False)
    assert get_settings().llm_model == "qwen3:14b"

def test_env_override(monkeypatch):
    monkeypatch.setenv("ENVGEO_LLM_MODEL", "other:1b")
    assert get_settings().llm_model == "other:1b"
