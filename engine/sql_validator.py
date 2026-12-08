import re

FORBIDDEN = ["DROP", "DELETE", "UPDATE", "INSERT", "ALTER", "TRUNCATE"]

def validate_sql(sql: str):
    sql_upper = sql.upper()

    for word in FORBIDDEN:
        pattern = rf"\b{word}\b"
        if re.search(pattern, sql_upper):
            raise ValueError(f"Unsafe SQL detected: {word}")

    return True

