import re
from datetime import datetime, timedelta, UTC
from dateutil import parser

def format_location(job: dict) -> str | None:
    city = job.get("job_city")
    state = job.get("job_state")
    country = job.get("job_country")

    def clean(part):
        if not part:
            return None
        part = str(part).strip()
        return part.title()

    city = clean(city)
    state = clean(state)
    country = clean(country)

    if city and state:
        return f"{city}, {state}"
    if city and country:
        return f"{city}, {country}"
    if state and country:
        return f"{state}, {country}"
    if city:
        return city
    if state:
        return state
    if country:
        return country
    return None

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
        return datetime.now(UTC).date().isoformat()
    if lowered == "yesterday":
        return (datetime.now(UTC).date() - timedelta(days=1)).isoformat()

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
            return datetime.now(UTC).date().isoformat()
        return (datetime.now(UTC).date() - timedelta(days=delta_days)).isoformat()

    return None

def normalize_jsearch_job(job: dict, source_label: str = "JSearch") -> dict:
    salary_info = job.get("job_salary")
    if not isinstance(salary_info, dict):
        # Some API responses may include salary as a simple value (int/str) instead of object
        salary_info = {}

    apply_link = job.get("job_apply_link")
    if not apply_link:
        apply_link = job.get("job_link")  # simple fallback

    return {
        "title": job.get("job_title"),
        "company": job.get("employer_name"),
        "location": format_location(job),
        "url": apply_link,
        "date_posted": _parse_job_posted(job.get("job_posted_at")),
        "description": job.get("job_description"),
        "platform": job.get("job_publisher"),
        "employment_type": job.get("job_employment_type"),
        "salary_currency": salary_info.get("currency"),
        "job_id": job.get("job_id"),
        "raw": job,
    }