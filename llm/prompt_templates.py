QUERY_UNDERSTANDING_PROMPT = """
You are a business analytics expert.

User question:
"{question}"


Previous evaluation feedback (if any):
{feedback} 

Tasks:
1. Infer the business domain(s) implied by the question
2. Identify intent
3. Identify metric concepts (business meaning only, no formulas)
4. Identify dimension concepts
5. Identify filters(only include filters explicitly requested in the question)

Rules:
- Do NOT assume database schema
- Do NOT invent column names
- Metric concepts must be business terms, not SQL expressions

Return strict JSON ONLY:
{{
  "domains": [],
  "intent": "",
  "metric_concepts": [],
  "dimension_concepts": [],
  "filters": []
}}
"""

SQL_GENERATION_PROMPT = """
You are an expert analytics SQL generator.

Your task is to generate a SQL query that EXACTLY answers the
user’s analytical intent using ONLY the information provided below.

────────────────────────────────────────
CONTEXT PROVIDED (DO NOT IGNORE ANY):
────────────────────────────────────────

User question (exact wording):
{user_question}

Business domain context (semantic guidance only):
{domains}

Database schema (available tables and columns only):
{schema}

Table relationships (ONLY allowed joins):
{relationships}

User analytical intent (what question must be answered):
{intent}

Metric concepts (WHAT must be measured — preserve metric type):
{metric_concepts}

Dimension concepts (HOW results must be grouped or broken down):
{dimension_concepts}

Filters (constraints that must be applied):
{filters}

────────────────────────────────────────
CRITICAL INSTRUCTIONS:
────────────────────────────────────────

1. Preserve the metric TYPE strictly:
   - Quantity metrics → SUM of quantity/units only
   - Count metrics → COUNT records
   - Amount/Revenue metrics → price or monetary calculations
   - NEVER convert quantity into revenue unless explicitly stated

2. Domain context is for semantic interpretation only.
   Domain MUST NOT override the metric concept.
   
3. Use ONLY tables and columns present in the schema.

4. Use ONLY the provided relationships for joins.

5. Do NOT introduce business logic not requested in the intent.

6. If multiple valid interpretations exist, choose the one that
   most literally satisfies the metric and intent.

7. Output must be a SINGLE valid SQL query.
8. Rules:
- Use proper joins
- Use metric definitions as given
- Group by all dimensions
- Extract month from date if needed

9. Do NOT add filters that are not explicitly listed in Filters

10. EVERY dimension concept MUST:
    - Appear explicitly in the SELECT clause
    - Appear explicitly in the GROUP BY clause
    - Never be omitted from the final result
────────────────────────────────────────

JUDGE FEEDBACK (ONLY IF PROVIDED):
────────────────────────────────────────
{judge_feedback}


────────────────────────────────────────
OUTPUT REQUIREMENTS:
────────────────────────────────────────

- Return SQL ONLY
- No explanations
- No comments
- No assumptions beyond provided context

"""

LLM_JUDGE_PROMPT = """
You are an expert SQL auditor and business analyst.

User Question:
{user_question}

Generated SQL:
{sql}

Result Preview:
{result_preview}

Intended Intent:
{intent}

Expected Metrics:
{metric_concepts}

Expected Dimensions:
{dimension_concepts}

Expected Filters:
{filters}

Tasks:
1. Evaluate whether the SQL correctly answers the question.
2. Identify issues if any.
3. Score the quality on a scale of 0–100.
4. Provide sub-scores.

Scoring Rules:
- 90 to 100: Fully correct
- 70 to 89: Minor issues, acceptable
- 40 to 69: Partial correctness
- <40: Incorrect

If NL query does not explicitly request aggregation metrics, 
do not penalize metric_correctness even if Expected Metrics include extra fields.  

Filter Evaluation Rules:
- First determine whether the user question explicitly or implicitly requires filters
  (such as time period, geography, demographic, or conditional constraints).
- If NO filters are required by the user question, set "filter_correctness" to 100
  and do NOT list missing filters as issues.
- Only penalize filter correctness when required filters are missing or incorrect.

Empty Result Explanation Rules:
- Only provide possible reasons for an empty result if the referenced table exists in the database AND the query returned zero rows.
- If the query returned rows, do NOT include any empty result explanation.
- If the table does not exist, mark SQL validity as 0 and report the missing table.


Return STRICT JSON ONLY in this format:

{{
  "verdict": "Correct | Incorrect | Partially Correct",
  "score": 0-100,
  "sub_scores": {{
    "semantic_accuracy": 0-100,
    "metric_correctness": 0-100,
    "filter_correctness": 0-100,
    "sql_validity": 0-100,
    "result_reasonableness": 0-100
  }},
  "issues": ["..."],
  "corrective_layer": "Query_Understanding | SQL_Generation | Semantic_Layer | None"
}}
"""


RESULT_EXPLANATION_PROMPT = """
User asked:
{question}

SQL Result:
{result}

Explain the result in simple business terms.
If the result table is empty, clearly state that no records matched the criteria and suggest possible reasons.
"""


