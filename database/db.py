from sqlalchemy import create_engine,text

engine = create_engine("sqlite:///chinook.db")

def execute_sql(sql):
    # Wrap SQL string with text() so SQLAlchemy can execute it
    with engine.connect() as conn:
        result = conn.execute(text(sql))
        columns = result.keys()
        rows = result.fetchall()
        return rows, columns