import pandas as pd
from fetchers.jsearch import fetch_jobs
from normalize import normalize_jsearch_job

def run_phase1():
    query = "consulting internship"
    search_params = {
        "employment_type": "INTERN",
        "remote_jobs_only": "false",
        "date_posted": "month",  # 'any', 'month', 'week', or 'day'
        "page": 1,
        "num_pages": 2  # fetch ~20 results
    }

    raw_jobs = fetch_jobs(query, **search_params)
    if not raw_jobs:
        print("No jobs returned from JSearch.")
        return

    normalized = [normalize_jsearch_job(job, source_label="JSearch – Consulting") for job in raw_jobs]
    df = pd.DataFrame(normalized)

    # Basic cleanup and sort
    df = df.dropna(subset=["title", "url"])
    df = df.sort_values("date_posted", ascending=False, na_position="last")

    output_path = "data/jsearch_consulting_internships.csv"
    df.to_csv(output_path, index=False)
    print(f"Fetched {len(df)} jobs. Saved to {output_path}")

if __name__ == "__main__":
    run_phase1()