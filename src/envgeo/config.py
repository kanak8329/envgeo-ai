"""Central settings, read from environment variables (.env supported)."""
import os
from dataclasses import dataclass
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

@dataclass(frozen=True)
class Settings:
    ollama_host: str
    llm_model: str
    data_dir: Path
    log_level: str

def get_settings() -> Settings:
    return Settings(
        ollama_host=os.getenv("OLLAMA_HOST", "http://localhost:11434"),
        llm_model=os.getenv("ENVGEO_LLM_MODEL", "qwen3:14b"),
        data_dir=Path(os.getenv("ENVGEO_DATA_DIR", "data")),
        log_level=os.getenv("ENVGEO_LOG_LEVEL", "INFO"),
    )
