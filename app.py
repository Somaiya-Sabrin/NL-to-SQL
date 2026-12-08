import os
import sys
# --------------------------------------------------
# Project Path Setup
# --------------------------------------------------
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import streamlit as st
import pandas as pd
import truststore
truststore.inject_into_ssl()
from agentic.langgraph_flow import build_graph
from llm.gemini_client import ask_gemini
from llm.prompt_templates import RESULT_EXPLANATION_PROMPT

@st.cache_resource
def get_semantic_layer():
    from semantic.semantic_loader import load_semantic_layer
    return load_semantic_layer()


def stringify_issues(issues):
    """
    Convert issues (list/dict/str/None) into a flat list of strings.
    - dict -> "key: value; key2: value2"
    - list/tuple -> recurse and flatten
    - other scalars -> str(value)
    """
    out = []
    if issues is None:
        return out
    if isinstance(issues, dict):
        out.append("; ".join(f"{k}: {v}" for k, v in issues.items()))
    elif isinstance(issues, (list, tuple)):
        for item in issues:
            out.extend(stringify_issues(item))
    else:
        out.append(str(issues))
    return out

# --------------------------------------------------
# Streamlit Page Config
# --------------------------------------------------
st.set_page_config(page_title="NL to SQL", layout="wide")
st.title("NL to SQL Database Query System")
st.write("Ask questions in natural language.")

# --------------------------------------------------
# Session State
# --------------------------------------------------
if "conversation" not in st.session_state:
    st.session_state.conversation = []

st.session_state.semantic_layer = get_semantic_layer()

semantic_layer = st.session_state.semantic_layer

if "graph" not in st.session_state:
    st.session_state.graph = build_graph(semantic_layer)

graph = st.session_state.graph

# --------------------------------------------------
# User Input
# --------------------------------------------------
question = st.text_input("Enter your question")
submit = st.button("Ask")

# --------------------------------------------------
# Main Interaction
# --------------------------------------------------
if submit and question:
    with st.spinner("Processing..."):
        try:
            print("[app] Received a question; starting the agent workflow...", flush=True)
            initial_state = {
                "user_question": question,
                "query_understanding": {},
                "sql": None,
                "df": None,
                "evaluation": None,
                "attempt": 0
            }

            state = graph.invoke(initial_state)

            status = state.get("status", "SUCCESS")
            system_message = state.get("system_message")

            if system_message:
                if status == "MANUAL_FIX":
                    st.warning(system_message)
                elif status == "STOPPED":
                    st.error(system_message)
                else:
                    st.info(system_message)

            df = state.get("df")
            evaluation = state.get("evaluation", {})
            sql = state.get("sql", "")
            
            explanation = None
            if status == "SUCCESS" and df is not None and not df.empty:
                
                issues_raw = evaluation.get("issues", [])
                issues_text = stringify_issues(issues_raw)

                print("[app] Generating a natural-language explanation of the results...", flush=True)
                explanation = ask_gemini(
                    RESULT_EXPLANATION_PROMPT.format(
                        question=question,
                        result=df.to_string(),
                        verdict=str(evaluation.get("verdict", "")),
                        issues=", ".join(issues_text)  # guaranteed strings
                    )
                )
                print("[app] Result explanation complete.", flush=True)


            st.session_state.conversation.append({
            "question": question,
            "status": status,
            "system_message": system_message,
            "sql": sql,
            "df": df,
            "evaluation": evaluation,
            "explanation": explanation
            })


        except Exception as e:
            print(f"[app] Query processing failed: {e}", flush=True)
            st.session_state.conversation.append({
                "question": question,
                "error": str(e)
            })

# --------------------------------------------------
# Display Conversation
# --------------------------------------------------
for entry in reversed(st.session_state.conversation):
    st.divider()
    st.markdown(f"### Question")
    st.write(entry["question"])

    if "error" in entry:
        st.error(entry["error"])
        continue
    # System / agent messages
    if entry.get("system_message"):
        status = entry.get("status", "")
        if status == "MANUAL_FIX":
            st.warning(entry["system_message"])
        elif status == "STOPPED":
            st.error(entry["system_message"])
        else:
            st.info(entry["system_message"])

    # Best-effort disclaimer 
    if entry.get("status") in ["STOPPED", "MANUAL_FIX"]:
        st.caption("This result is a best-effort output and may require validation.")

    if entry.get("explanation"):
        st.subheader("Answer")
        st.write(entry["explanation"])

    st.subheader("Generated SQL")
    if entry.get("sql"):
        st.code(entry["sql"], language="sql")
    else:
        st.info("SQL was not generated.")


    st.subheader("Query Result")
    df = entry.get("df")

    if df is None:
        st.info("No data was returned.")
    elif df.empty:
        st.info("The query executed successfully, but no records matched the criteria.")
        st.dataframe(df)
    else:
        st.dataframe(df)


    eval_ = entry.get("evaluation") or {}

    score = eval_.get("score")

    if score is not None:
        st.metric("Answer Quality Score", f"{score}/100")
        st.progress(score / 100)

    if eval_.get("issues"):
        st.subheader("Judge Feedback")
        st.write(eval_["issues"])

    if eval_.get("sub_scores"):
        st.subheader("Evaluation Breakdown")
        st.json(eval_["sub_scores"])
