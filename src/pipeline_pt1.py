import pandas as pd
from fetchers.jsearch import fetch_jobs
from normalize import normalize_jsearch_job
from output import write_jobs_to_excel

SEARCHES = [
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
        "label": "Data / Analytics",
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
            "num_pages": 2,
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
            "num_pages": 2,
        },
    },
]

COLUMNS = [
    ("date_posted", "Date Posted"),
    ("company", "Company"),
    ("title", "Title"),
    ("location", "Location"),
    ("url", "URL"),
    ("employment_type", "Type"),
    ("category", "Category"),
]


def fetch_and_normalize(search_def):
    raw_jobs = fetch_jobs(search_def["query"], **search_def["params"])
    normalized = [
        normalize_jsearch_job(job, source_label="JSearch") for job in raw_jobs
    ]
    df = pd.DataFrame(normalized)
    if df.empty:
        return df

    df["category"] = search_def["label"]
    df = df.dropna(subset=["title", "url"])
    return df


def run_pipeline():
    frames = []
    for search_def in SEARCHES:
        df = fetch_and_normalize(search_def)
        if df.empty:
            print(f"No results for {search_def['label']}")
        else:
            print(f"Found {len(df)} results for {search_def['label']}")
            frames.append(df)

    if not frames:
        print("No jobs found across all searches.")
        return

    combined = pd.concat(frames, ignore_index=True)

    subset = combined[[old for old, _ in COLUMNS]].rename(columns=dict(COLUMNS))
    deduped = subset.drop_duplicates(subset=["Title", "Company", "Location", "URL"])
    deduped = deduped.sort_values("Date Posted", ascending=False)

    # Optional: save CSV
    csv_path = "data/jsearch_internships_combined.csv"
    deduped.to_csv(csv_path, index=False)
    print(f"Saved CSV to {csv_path}")

    write_jobs_to_excel(deduped)
    print("Excel updated.")

if __name__ == "__main__":
    run_pipeline()