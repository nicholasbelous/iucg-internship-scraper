from dateutil import parser

def normalize_jsearch_job(job: dict, source_label: str = "JSearch") -> dict:
    """
    Normalize JSearch job structure to standard schema.
    """
    return {
        "title": job.get("job_title"),
        "company": job.get("employer_name"),
        "location": job.get("job_city") or job.get("job_state") or job.get("job_country"),
        "url": job.get("job_apply_link") or job.get("job_apply_is_direct"),
        "date_posted": parser.parse(job["job_posted_at"]).date().isoformat()
                        if job.get("job_posted_at") else None,
        "description": job.get("job_description"),
        "source": source_label,
        "employment_type": job.get("job_employment_type"),
        "salary": job.get("job_salary", {}).get("max"),
        "via": job.get("job_publisher"),
        "job_id": job.get("job_id"),
        "raw": job  # optional for debugging
    }