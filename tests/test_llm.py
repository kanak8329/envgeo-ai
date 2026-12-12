from types import SimpleNamespace as NS

import pytest

from envgeo.llm import LLMClient


class FakeClient:
    def __init__(self, message=None, error=None):
        self.message, self.error, self.kwargs = message, error, None

    def chat(self, **kwargs):
        self.kwargs = kwargs
        if self.error:
            raise self.error
        return NS(message=self.message)


def test_tool_call_parsed():
    call = NS(function=NS(name="get_weather", arguments={"city": "Tainan"}))
    fake = FakeClient(NS(content="", tool_calls=[call]))
    reply = LLMClient(client=fake).chat([{"role": "user", "content": "x"}], tools=[{}])
    assert reply.tool_calls == [{"name": "get_weather", "arguments": {"city": "Tainan"}}]
    assert fake.kwargs["options"]["num_ctx"] == 8192


def test_plain_text_reply():
    fake = FakeClient(NS(content="hello", tool_calls=None))
    reply = LLMClient(client=fake).chat([{"role": "user", "content": "hi"}])
    assert reply.content == "hello" and reply.tool_calls == []


def test_error_propagates():
    with pytest.raises(RuntimeError):
        LLMClient(client=FakeClient(error=RuntimeError("down"))).chat([])