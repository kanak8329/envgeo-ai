"""Thin wrapper around Ollama chat with tool calling."""
import logging
from dataclasses import dataclass, field

import ollama

from envgeo.config import get_settings

log = logging.getLogger(__name__)


@dataclass
class LLMReply:
    content: str
    tool_calls: list = field(default_factory=list)  # [{"name": str, "arguments": dict}]


class LLMClient:
    def __init__(self, client=None, model=None, num_ctx=8192):
        s = get_settings()
        self.model = model or s.llm_model
        self.num_ctx = num_ctx
        self._client = client or ollama.Client(host=s.ollama_host)

    def chat(self, messages, tools=None) -> LLMReply:
        try:
            resp = self._client.chat(
                model=self.model,
                messages=messages,
                tools=tools,
                think=False,
                options={"num_ctx": self.num_ctx},
            )
        except Exception:
            log.exception("LLM call failed (model=%s)", self.model)
            raise
        msg = resp.message
        calls = [
            {"name": c.function.name, "arguments": dict(c.function.arguments)}
            for c in (msg.tool_calls or [])
        ]
        log.info("LLM reply: %d chars, %d tool calls", len(msg.content or ""), len(calls))
        return LLMReply(content=msg.content or "", tool_calls=calls)