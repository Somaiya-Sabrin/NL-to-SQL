from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.messages import HumanMessage
import os
import truststore
truststore.inject_into_ssl()
from dotenv import load_dotenv

load_dotenv()


def ask_gemini(prompt: str) -> str:
    llm = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite",
        timeout=60,
    )

    print("[llm:gemini] Sending request (timeout: 60s)...", flush=True)
    try:
        response = llm.invoke([HumanMessage(content=prompt)])
    except Exception as error:
        print(f"[llm:gemini] Request failed: {error}", flush=True)
        raise

    print("[llm:gemini] Response received.", flush=True)
    content = response.content
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        text_parts = [
            part if isinstance(part, str) else part.get("text", "")
            for part in content
            if isinstance(part, str)
            or isinstance(part, dict) and isinstance(part.get("text"), str)
        ]
        if text_parts:
            return "".join(text_parts)

    raise TypeError(
        f"Gemini returned no usable text; response content type was "
        f"{type(content).__name__}."
    )

