from agentic.base import BaseAgent
from agentic.state import AgentState
from engine.sql_executor import run_query
from engine.result_formatter import format_result

class SQLExecutionAgent(BaseAgent):
    name = "sql_execution"

    def run(self, state: AgentState) -> AgentState:
        rows, cols = run_query(state["sql"])
        state["df"] = format_result(rows, cols)
        return state
