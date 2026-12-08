import re
from database.db import execute_sql
from engine.sql_validator import validate_sql


def clean_sql(sql: str) -> str:
    """
    Remove markdown code fences and extra whitespace
    """
    sql = re.sub(r"```(?:sql)?", "", sql, flags=re.IGNORECASE)
    return sql.strip()


def run_query(sql: str):
    sql_clean = clean_sql(sql)

    # Validate before execution
    validate_sql(sql_clean)

    rows, columns = execute_sql(sql_clean)
    return rows, columns
