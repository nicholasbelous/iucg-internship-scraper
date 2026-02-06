import re
from datetime import datetime, timedelta
from dateutil import parser


def _parse_job_posted(value: str):
    if not value:
        return None

    # Try standard ISO/timestamp parsing first
    try:
        return parser.parse(value).date().isoformat()
    except (parser.ParserError, TypeError, ValueError):
        pass

    lowered = value.lower().strip()

    if lowered in {"just posted", "today"}:
        return datetime.utcnow().date().isoformat()
    if lowered == "yesterday":
        return (datetime.utcnow().date() - timedelta(days=1)).isoformat()

    match = re.search(r"(\d+)\s+(minute|hour|day|week|month|year)s?\s+ago", lowered)
    if match:
        num = int(match.group(1))
        unit = match.group(2)
        conversions = {
            "minute": 0,
            "hour": 0,
            "day": num,
            "week": num * 7,
            "month": num * 30,
            "year": num * 365,
        }
        delta_days = conversions.get(unit, 0)
        if unit in {"minute", "hour"} and num >= 0:
            return datetime.utcnow().date().isoformat()
        return (datetime.utcnow().date() - timedelta(days=delta_days)).isoformat()

    return None


def normalize_jsearch_job(job: dict, source_label: str = "JSearch") -> dict:
    salary_info = job.get("job_salary") or {}  # ensures it's a dict

    return {
        "title": job.get("job_title"),
        "company": job.get("employer_name"),
        "location": job.get("job_city") or job.get("job_state") or job.get("job_country"),
        "url": job.get("job_apply_link") or job.get("job_apply_is_direct"),
        "date_posted": _parse_job_posted(job.get("job_posted_at")),
        "description": job.get("job_description"),
        "source": source_label,
        "employment_type": job.get("job_employment_type"),
        "salary_min": salary_info.get("min"),
        "salary_max": salary_info.get("max"),
        "salary_currency": salary_info.get("currency"),
        "via": job.get("job_publisher"),
        "job_id": job.get("job_id"),
        "raw": job,
    }