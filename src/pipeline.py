import pandas as pd

from fetchers.jsearch import fetch_jobs
from normalize import normalize_jsearch_job
from output import append_jobs_to_excel

SEARCH_GROUPS = [
    {
        "sheet_name": "Consulting",
        "queries": [
            {
                "label": "Consulting",
                "query": "consulting intern",
                "params": {
                    "employment_type": "INTERN",
                    "location": "United States",
                    "remote_jobs_only": "false",
                    "date_posted": "week",
                    "page": 1,
                    "num_pages": 2,
                },
            },
            {
                "label": "Strategy",
                "query": "strategy intern",
                "params": {
                    "employment_type": "INTERN",
                    "location": "United States",
                    "remote_jobs_only": "false",
                    "date_posted": "week",
                    "page": 1,
                    "num_pages": 1,
                },
            },
        ],
    },
    {
        "sheet_name": "Data & Analytics",
        "queries": [
            {
                "label": "Data Analytics",
                "query": "data analytics intern",
                "params": {
                    "employment_type": "INTERN",
                    "location": "United States",
                    "remote_jobs_only": "false",
                    "date_posted": "week",
                    "page": 1,
                    "num_pages": 2,
                },
            },
            {
                "label": "Data Engineering",
                "query": "data engineer intern",
                "params": {
                    "employment_type": "INTERN",
                    "location": "United States",
                    "remote_jobs_only": "false",
                    "date_posted": "week",
                    "page": 1,
                    "num_pages": 1,
                },
            },
            {
                "label": "Data Science",
                "query": "data science intern",
                "params": {
                    "employment_type": "INTERN",
                    "location": "United States",
                    "remote_jobs_only": "false",
                    "date_posted": "week",
                    "page": 1,
                    "num_pages": 1,
                },
            },
        ],
    },
]

COLUMN_MAPPING = [
    ("date_posted", "Date Posted"),
    ("company", "Company"),
    ("title", "Title"),
    ("location", "Location"),
    ("url", "URL"),
    ("employment_type", "Type"),
    ("source", "Source"),
    ("category", "Category"),
]


def fetch_and_normalize(query_def: dict) -> pd.DataFrame:
    raw_jobs = fetch_jobs(query_def["query"], **query_def["params"])
    normalized = [
        normalize_jsearch_job(job, source_label="JSearch") for job in raw_jobs
    ]
    df = pd.DataFrame(normalized)
    if df.empty:
        return df

    df["category"] = query_def["label"]
    df = df.dropna(subset=["title", "url"])
    return df


def run_pipeline():
    for group in SEARCH_GROUPS:
        frames = []
        sheet_name = group["sheet_name"]

        for query_def in group["queries"]:
            df = fetch_and_normalize(query_def)
            if df.empty:
                print(f"  No results for {query_def['label']} ({query_def['query']})")
            else:
                print(f"  {len(df)} results for {query_def['label']} ({query_def['query']})")
                frames.append(df)

        if not frames:
            print(f"No postings found for sheet '{sheet_name}'.")
            continue

        combined = pd.concat(frames, ignore_index=True)

        # Select and rename columns
        subset = combined[[old for old, _ in COLUMN_MAPPING]].rename(columns=dict(COLUMN_MAPPING))

        # Optional: save a per-sheet CSV for debugging/history
        csv_path = f"data/jsearch_{sheet_name.lower().replace(' & ', '_').replace(' ', '_')}.csv"
        subset.to_csv(csv_path, index=False)
        print(f"  Saved {csv_path}")

        append_jobs_to_excel(subset, sheet_name=sheet_name)

    print("All sheets updated.")


if __name__ == "__main__":
    run_pipeline()