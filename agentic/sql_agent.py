from agentic.base import BaseAgent
from agentic.state import AgentState
from engine.query_planner import generate_sql

class SQLGenerationAgent(BaseAgent):
    name = "sql_generation"

    def __init__(self, semantic_layer):
        self.semantic_layer = semantic_layer

    def run(self, state: AgentState) -> AgentState:
        evaluation = state.get("evaluation") or {}
        feedback = (
            evaluation.get("issues", [])
            if evaluation.get("corrective_layer") == "SQL_Generation"
            else None
        )
        state["sql"] = generate_sql(
            state["query_understanding"],
            self.semantic_layer,
            state["user_question"],
            feedback=feedback
        )
        return state
