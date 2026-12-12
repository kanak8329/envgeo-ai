from envgeo.prompts import SYSTEM_PROMPT, build_messages


def test_system_first_and_history_kept():
    msgs = build_messages([{"role": "user", "content": "hi"}])
    assert msgs[0] == {"role": "system", "content": SYSTEM_PROMPT}
    assert msgs[1]["content"] == "hi"


def test_history_truncated():
    hist = [{"role": "user", "content": str(i)} for i in range(50)]
    msgs = build_messages(hist, max_turns=5)
    assert len(msgs) == 6 and msgs[-1]["content"] == "49"