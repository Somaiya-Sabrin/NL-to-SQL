from agentic.state import AgentState

class RouterAgent:
    name = "router"

    def run(self, state: AgentState) -> str:
        evaluation = state["evaluation"]
        score = evaluation.get("score", 0)
        layer = evaluation.get("corrective_layer", "None")

        if score >= 75:
            return "finalize"

        if state["attempt"] >= 3:
            return "stop"

        if layer == "Query_Understanding":
            return "retry_intent"

        if layer == "SQL_Generation":
            return "retry_sql"

        if layer == "Semantic_Layer":
            return "MANUAL_FIX"

        return "stop"
