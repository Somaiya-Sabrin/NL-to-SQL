from langgraph.graph import StateGraph, START, END
from agentic.state import AgentState

from agentic.intent_agent import QueryUnderstandingAgent
from agentic.sql_agent import SQLGenerationAgent
from agentic.execution_agent import SQLExecutionAgent
from agentic.judge_agent import JudgeAgent
from agentic.router_agent import RouterAgent

def build_graph(semantic_layer, max_attempts=3):

    intent_agent = QueryUnderstandingAgent()
    sql_agent = SQLGenerationAgent(semantic_layer)
    exec_agent = SQLExecutionAgent()
    judge_agent = JudgeAgent()
    router_agent = RouterAgent()


    def intent_node(state: AgentState) -> AgentState:
        print("[stage:intent] Understanding the user's question...", flush=True)
        result = intent_agent.run(state)
        print(
            f"[stage:intent] Complete. Intent: "
            f"{result.get('query_understanding', {}).get('intent', 'not specified')}",
            flush=True,
        )
        return result

    def sql_node(state: AgentState) -> AgentState:
        print("[stage:sql] Generating SQL...", flush=True)
        result = sql_agent.run(state)
        print(f"[stage:sql] Generated query:\n{result.get('sql')}", flush=True)
        return result

    def execution_node(state: AgentState) -> AgentState:
        state["attempt"] += 1
        print(f"[stage:execute] Running query (attempt {state['attempt']})...", flush=True)
        result = exec_agent.run(state)
        row_count = len(result.get("df")) if result.get("df") is not None else 0
        print(f"[stage:execute] Complete. Returned {row_count} rows.", flush=True)
        return result

    def judge_node(state: AgentState) -> AgentState:
        print("[stage:judge] Evaluating SQL and query results...", flush=True)
        result = judge_agent.run(state)
        evaluation = result.get("evaluation") or {}
        print(
            f"[stage:judge] Complete. Verdict: {evaluation.get('verdict', 'unavailable')}; "
            f"score: {evaluation.get('score', 'unavailable')}; "
            f"corrective layer: {evaluation.get('corrective_layer', 'unavailable')}.",
            flush=True,
        )
        return result
    
    def route_path(state: AgentState) -> str:
        if state["attempt"] >= max_attempts:
            print("[stage:router] Maximum attempts reached; stopping.", flush=True)
            return "stop"
        route = router_agent.run(state)
        print(f"[stage:router] Next action: {route}.", flush=True)
        return route

    def manual_fix_node(state: AgentState) -> AgentState:
        print("[stage:manual_fix] Semantic layer needs manual intervention.", flush=True)
        state["system_message"] = (
        "Semantic Layer issue detected. Manual intervention required."
        )
        state["status"] = "MANUAL_FIX"
        return state


    def stop_node(state: AgentState) -> AgentState:
        print("[stage:stop] Retry limit reached; ending query processing.", flush=True)
        state["system_message"] = "Maximum retry attempts reached."
        state["status"] = "STOPPED"
        return state

    graph = StateGraph(AgentState)

    graph.add_node("intent", intent_node)
    graph.add_node("sql", sql_node)
    graph.add_node("execute", execution_node)
    graph.add_node("judge", judge_node)
    graph.add_node("manual_fix", manual_fix_node)
    graph.add_node("stop", stop_node)

    graph.add_edge(START, "intent")
    graph.add_edge("intent", "sql")
    graph.add_edge("sql", "execute")
    graph.add_edge("execute", "judge")
    
    graph.add_conditional_edges(
        "judge",          # source node
        route_path,       # routing function
        {
            "finalize": END,
            "retry_intent": "intent",
            "retry_sql": "sql",
            "MANUAL_FIX": "manual_fix",
            "stop": "stop"
        }
    )


    graph.add_edge("manual_fix", END)
    graph.add_edge("stop", END)

    return graph.compile()


