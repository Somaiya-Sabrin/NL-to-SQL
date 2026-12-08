import json
import re
from llm.gemini_client import ask_gemini
from llm.prompt_templates import QUERY_UNDERSTANDING_PROMPT, SQL_GENERATION_PROMPT

def extract_json(text):
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        return {}
    return json.loads(match.group())

def sanitize_sql(text):
    return (
        text.replace("```sql", "")
            .replace("```", "")
            .strip()
    )

def normalize_feedback(feedback):
    normalized = []
    for f in feedback:
        if isinstance(f, dict):
            normalized.append(f.get("message", str(f)))
        else:
            normalized.append(str(f))
    return normalized

def safe_join(x):
    if not x:
        return ""
    return ", ".join(
        str(i) if not isinstance(i, dict)
        else "; ".join(f"{k}: {v}" for k, v in i.items())
        for i in x
    )

def understand_query(question, feedback=None):
    prompt = QUERY_UNDERSTANDING_PROMPT.format(
        question=question,
        feedback=feedback or "None"
    )

    response = ask_gemini(prompt)
    try:
        return extract_json(response)
    except Exception:
        return {}

def generate_sql(query_understanding, semantic_layer, user_question, feedback=None):
    if feedback:
        feedback_list = normalize_feedback(feedback)

        judge_feedback = (
            "The previous SQL attempt had the following issues.\n"
            "You MUST fix ALL of them.\n"
            "You MUST NOT change intent, metrics, or dimensions.\n"
            + "\n".join(f"- {f}" for f in feedback_list)
        )

    else:
        judge_feedback = "No judge feedback. First attempt."


    prompt = SQL_GENERATION_PROMPT.format(
        user_question=user_question,
        domains=safe_join(query_understanding.get("domains")),
        intent=query_understanding.get("intent", ""),
        metric_concepts=safe_join(query_understanding.get("metric_concepts")),
        dimension_concepts=safe_join(query_understanding.get("dimension_concepts")),
        filters=safe_join(query_understanding.get("filters")),
        schema=semantic_layer["schema"],
        relationships=semantic_layer["relationships"],
        judge_feedback=judge_feedback
    )


    raw_sql = ask_gemini(prompt)
    return sanitize_sql(raw_sql)





    
  