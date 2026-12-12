"""System prompt and message assembly."""

SYSTEM_PROMPT = (
    "You are the assistant of an environmental and geomatics research lab (groundwater focus). "
    "Reply in the same language as the user's last message (Traditional Chinese or English) "
    "and never mix languages. "
    "You currently have NO access to datasets or analysis tools. "
    "Never invent numbers, statistics, dataset contents or model capabilities. "
    "If a question needs data or computation, say it needs a tool that is not connected yet."
)


def build_messages(history, max_turns=20):
    """System prompt + the last `max_turns` messages of the chat history."""
    return [{"role": "system", "content": SYSTEM_PROMPT}] + list(history)[-max_turns:]