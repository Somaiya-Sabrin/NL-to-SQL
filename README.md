# NL → SQL Database Query System 
## Overview
This project implements a **Natural Language (NL) to SQL conversational query system** using a **LangGraph-based multi-agent architecture**. It enables users to ask business questions in plain English and receive accurate, validated SQL query results along with human-readable explanations.

Unlike traditional single-shot NL-to-SQL approaches, this system emphasizes **transparency, correctness, and trust** by decomposing the workflow into multiple specialized agents coordinated through a graph-based execution model.

The application is exposed through an interactive **Streamlit UI**.

---


## Key Features
- Conversational natural language querying
- Schema-governed SQL generation using a semantic layer
- Multi-agent orchestration with LangGraph
- Independent LLM-based evaluation (LLM-as-a-Judge)
- Automated retry and correction logic
- Human-readable result explanations
- Transparent inspection of SQL, results, and evaluation feedback

---

## System Architecture

![Architecture](architecture.png)

### Multi-Agent Design
This project follows a **multi-agent architecture**, where each agent is responsible for a distinct stage of the NL-to-SQL pipeline. Agents communicate via a shared state and are orchestrated using LangGraph’s conditional routing.

### Agent Responsibilities
- **QueryUnderstandingAgent**: Interprets the user’s natural language question and extracts structured intent.
- **SQLGenerationAgent**: Converts structured intent into valid SQL using the semantic layer.
- **SQLExecutionAgent**: Executes the SQL query against the database and returns results.
- **JudgeAgent**: Independently evaluates correctness, alignment, and quality of the results.
- **RouterAgent**: Decides whether to finalize, retry, request manual intervention, or stop execution.

---

## Tech Stack
- **Python**
- **LangGraph**
- **Google Gemini API**
- **SQLite**
- **Streamlit**


---
## Semantic Layer
The semantic layer bridges natural language intent and the physical database schema. It is constructed programmatically using SQLite PRAGMA commands to extract tables, columns, primary keys, and foreign key relationships.

The language model does not invent schema elements; instead, it relies on this governed metadata to generate valid SQL queries, ensuring correctness and preventing hallucinations. The semantic layer is cached at application startup for efficiency.

---

## Database
The project uses the **Chinook SQLite database**, a sample database representing a digital media store. Its rich relational structure makes it ideal for evaluating realistic analytical queries involving joins, filters, and aggregations.

---

## User Interface
The system is exposed via a **Streamlit-based web application** that allows users to:
- Enter natural language questions
- View generated SQL queries
- Inspect query results in tabular form
- See evaluation scores and feedback
- Read natural language explanations of results

Warnings are clearly shown when manual intervention or stopping conditions are triggered.

---
# Setup & Installation

### Prerequisites
Ensure the following are installed:

- **Python 3.12**
- **Git**
- A valid **Google Gemini API key**

---

### Clone the Repository
```bash
git clone https://github.com/UST-AI-Engagements/NL-to-SQL.git
cd NL-to-SQL
```
---

### Create and Activate a Virtual Environment
It is recommended to use a virtual environment to isolate project dependencies.

**Windows**
```bash
python -m venv venv
venv\Scripts\activate
```
**macOS / Linux**
```bash
python3 -m venv venv
source venv/bin/activate
```
---

### Install Dependencies
```bash
pip install -r requirements.txt
```
---

### Configure Environment Variables

Create a .env file (in the project root, inside llm folder and engine folder) and add your Gemini API key:
```env
GEMINI_API_KEY=your_gemini_api_key_here
```
---

### Database Setup
Download the Chinook.sqlite database file and put it in project root and inside semantic folder.

---

# Running the Application

Atfirst, there is a need to create the semantic layer:
```bash
python semantic\schema_relationship_extractor.py
```
Start the Streamlit application:
```bash
streamlit run app.py
```