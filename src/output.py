import json
from pathlib import Path
import pandas as pd

def load_excel_path():
    """
    Loading the Excel path from config/output_paths.json
    """
    
    with open("config/output_paths.json") as fp:
        data = data.load(fp)
    return Path(data["excel_path"])

def write_jobs_to_excel(df: pd.DataFrame):
    """
    Writing the DataFrame to to the shared excel file.
    
    :param df: Description
    :type df: pd.DataFrame
    """
    
    excel_path = load_excel_path()
    excel_path.parent.mkdir(parents = True, exist_ok = True)
    
    with pd.ExcelWriter(excel_path, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="Jobs", index=False)