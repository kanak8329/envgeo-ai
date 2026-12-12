from envgeo.agent import format_provenance, run_agent
from envgeo.catalog import load_catalog
from envgeo.llm import LLMClient
from envgeo.logging_setup import setup_logging
from envgeo.store import Store
from envgeo.tools import ToolBox

setup_logging("WARNING")
cat = load_catalog()
box, llm = ToolBox(Store(cat), cat), LLMClient()
questions = [
    "What is the average rainfall per year from 2001 to 2003?",
    "Which monitoring wells had the lowest groundwater level in 2015?",
    "Forecast the groundwater level for 2030.",
]
for q in questions:
    r = run_agent(llm, box, [{"role": "user", "content": q}])
    print("=" * 70, "\nQ:", q, "\nSteps:", r.steps, "| completed:", r.completed)
    print("Tools:", [t["tool"] for t in r.trace])
    print("A:", r.answer, "\n" + format_provenance(r.provenance))