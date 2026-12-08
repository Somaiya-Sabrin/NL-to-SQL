import pandas as pd

def format_result(rows, columns):
    return pd.DataFrame(rows, columns=columns)
