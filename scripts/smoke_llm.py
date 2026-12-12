from envgeo.llm import LLMClient
from envgeo.logging_setup import setup_logging

setup_logging()
tools = [{"type": "function", "function": {
    "name": "get_weather", "description": "Get current weather for a city",
    "parameters": {"type": "object", "properties": {"city": {"type": "string"}}, "required": ["city"]}}}]
llm = LLMClient()
print(llm.chat([{"role": "user", "content": "What is the weather in Tainan?"}], tools=tools))
print(llm.chat([{"role": "user", "content": "In one sentence, what is land subsidence?"}]))