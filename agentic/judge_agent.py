# agentic/judge_agent.py

from agentic.state import AgentState
from llm.gemini_client import ask_gemini
from llm.prompt_templates import LLM_JUDGE_PROMPT
import re, json

def extract_json(text: str):
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        return None
    return json.loads(match.group())

def normalize_issues(issues):
    out = []
    for item in issues or []:
        if isinstance(item, dict):
            out.append("; ".join(f"{k}: {v}" for k, v in item.items()))
        else:
            out.append(str(item))
    return out

def safe_join(x):
    if not x:
        return ""
    return ", ".join(
        str(i) if not isinstance(i, dict)
        else "; ".join(f"{k}: {v}" for k, v in i.items())
        for i in x
    )

class JudgeAgent:
    name = "judge"

    def run(self, state: AgentState) -> AgentState:
        df = state["df"]
        sql = state["sql"]
        question = state["user_question"]
        qu = state["query_understanding"]

        preview = df.head(5).to_string().replace('"', '\\"')

        judge_prompt = LLM_JUDGE_PROMPT.format(
            user_question=question,
            sql=sql.replace('"', '\\"'),
            result_preview=preview,
            intent=qu.get("intent", ""),
            metric_concepts=safe_join(qu.get("metric_concepts")),
            dimension_concepts=safe_join(qu.get("dimension_concepts")),
            filters=safe_join(qu.get("filters"))
)


        raw = ask_gemini(judge_prompt)
        evaluation = extract_json(raw) or {}
        if "issues" in evaluation:
            evaluation["issues"] = normalize_issues(evaluation["issues"])

        state["evaluation"] = evaluation
        return state
