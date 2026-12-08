from typing import TypedDict, Optional, Literal
import pandas as pd

class AgentState(TypedDict):
    user_question: str
    query_understanding: dict
    sql: Optional[str]
    df: Optional[pd.DataFrame]
    evaluation: Optional[dict]
    status: Literal[
        "SUCCESS",
        "SUCCESS_EMPTY",
        "STOPPED",
        "MANUAL_FIX"
    ]
    attempt: int
