import pandas as pd

from envgeo.agent import format_provenance, run_agent
from envgeo.catalog import Dataset
from envgeo.llm import LLMReply
from envgeo.store import Store
from envgeo.tools import ToolBox


def make_box(tmp_path):
    d = tmp_path / "data" / "demo" / "year=2020"
    d.mkdir(parents=True)
    pd.DataFrame({"x": [1.0, 2.0, 3.0]}).to_parquet(d / "a.parquet")
    ds = Dataset(id="demo", name="Demo", path="data/demo", trust_level="unverified")
    cat = {"demo": ds}
    return ToolBox(Store(cat, root=tmp_path), cat)


class FakeLLM:
    def __init__(self, replies):
        self.replies, self.seen = list(replies), []

    def chat(self, messages, tools=None):
        self.seen.append(list(messages))
        return self.replies.pop(0) if len(self.replies) > 1 else self.replies[0]


def call(name, **args):
    return LLMReply("", [{"name": name, "arguments": args}])


H = [{"role": "user", "content": "q"}]


def test_tool_then_answer(tmp_path):
    llm = FakeLLM([call("run_sql", sql="SELECT sum(x) AS s FROM demo"), LLMReply("Sum is 6.", [])])
    r = run_agent(llm, make_box(tmp_path), H)
    assert r.completed and r.answer == "Sum is 6." and len(r.trace) == 1
    assert "[unverified]" in format_provenance(r.provenance)


def test_direct_answer_has_no_provenance(tmp_path):
    r = run_agent(FakeLLM([LLMReply("hello", [])]), make_box(tmp_path), H)
    assert r.provenance == [] and format_provenance(r.provenance) == ""


def test_step_limit(tmp_path):
    r = run_agent(FakeLLM([call("run_sql", sql="SELECT 1 AS a FROM demo")]),
                  make_box(tmp_path), H, max_steps=2)
    assert r.completed is False and len(r.trace) == 2


def test_unknown_tool_fed_back(tmp_path):
    llm = FakeLLM([call("predict_flood"), LLMReply("Cannot do that.", [])])
    r = run_agent(llm, make_box(tmp_path), H)
    assert r.trace[0]["result"]["ok"] is False
    assert llm.seen[-1][-1]["role"] == "tool" and "No such tool" in llm.seen[-1][-1]["content"]