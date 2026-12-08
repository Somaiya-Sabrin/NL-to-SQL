from agentic.base import BaseAgent
from agentic.state import AgentState
from engine.query_planner import understand_query

class QueryUnderstandingAgent(BaseAgent):
    name = "query_understanding"

    def run(self, state: AgentState) -> AgentState:
        evaluation = state.get("evaluation") or {}
        if evaluation.get("corrective_layer") == "Query_Understanding":
            state["query_understanding"] = understand_query(
                state["user_question"],
                feedback=evaluation.get("issues", [])
            )
        else:
            state["query_understanding"] = understand_query(
                state["user_question"]
            )
        return state
