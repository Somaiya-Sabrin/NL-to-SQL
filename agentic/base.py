from agentic.state import AgentState

class BaseAgent:
    name: str

    def run(self, state: AgentState) -> AgentState:
        raise NotImplementedError
