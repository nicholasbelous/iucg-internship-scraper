import pandas as pd
from src.output import append_jobs_to_excel

def build_sample_dataframe() -> pd.DataFrame:
    data = [
        {
            "Title": "Consulting Intern",
            "Company": "Example & Co.",
            "Location": "Boston, MA",
            "URL": "https://example.com/consulting-intern",
            "Date Posted": "2024-05-01",
            "Source": "Greenhouse",
            "Categories": "Consulting",
        },
        {
            "Title": "Data Analytics Intern",
            "Company": "DataCorp",
            "Location": "Remote (US)",
            "URL": "https://example.com/data-analytics-intern",
            "Date Posted": "2024-05-03",
            "Source": "Lever",
            "Categories": "Data",
        },
        {
            "Title": "Strategy Summer Analyst",
            "Company": "StrategyWorks",
            "Location": "New York, NY",
            "URL": "https://example.com/strategy-analyst",
            "Date Posted": "2024-04-28",
            "Source": "JSearch",
            "Categories": "Consulting, Strategy",
        },
    ]
    return pd.DataFrame(data)

if __name__ == "__main__":
    df = build_sample_dataframe()
    append_jobs_to_excel(df, sheet_name="Test")
    print("Sample data written to Excel successfully!")