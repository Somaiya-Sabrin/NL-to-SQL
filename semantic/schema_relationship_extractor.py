import sqlite3
import yaml

conn = sqlite3.connect("chinook.db")
cursor = conn.cursor()

schema = {}

tables = cursor.execute("""
SELECT name FROM sqlite_master WHERE type='table'
""").fetchall()

for (table,) in tables:
    columns = cursor.execute(f"PRAGMA table_info({table})").fetchall()
    schema[table] = {
        "columns": [
            {
                "name": col[1],
                "type": col[2],
                "primary_key": bool(col[5])
            }
            for col in columns
        ]
    }

with open("schema.yml", "w") as f:
    yaml.dump(schema, f, sort_keys=False)

relationships = []

for (table,) in tables:
    fks = cursor.execute(f"PRAGMA foreign_key_list({table})").fetchall()
    for fk in fks:
        relationships.append({
            "from_table": table,
            "from_column": fk[3],
            "to_table": fk[2],
            "to_column": fk[4],
            "type": "many-to-one"
        })

with open("relationships.yml", "w") as f:
    yaml.dump({"relationships": relationships}, f, sort_keys=False)
