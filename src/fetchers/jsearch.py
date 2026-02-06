import json
from pathlib import Path
import requests
from requests.adapters import HTTPAdapter, Retry

API_URL = "https://jsearch.p.rapidapi.com/search"

def load_api_key():
    with open(Path("config/api_keys.json")) as fp:
        data = json.load(fp)
    return data["jsearch_api_key"]

def _build_session():
    session = requests.Session()
    retry = Retry(
        total=3,
        backoff_factor=2,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"]
    )
    adapter = HTTPAdapter(max_retries=retry)
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    return session

def fetch_jobs(query: str, page: int = 1, num_pages: int = 1, **extra_params) -> list[dict]:
    """
    Fetch jobs from JSearch with retries and higher timeout.
    """
    session = _build_session()
    headers = {
        "X-RapidAPI-Key": load_api_key(),
        "X-RapidAPI-Host": "jsearch.p.rapidapi.com",
    }
    results = []
    for current_page in range(page, page + num_pages):
        params = {"query": query, "page": current_page, **extra_params}
        response = session.get(API_URL, headers=headers, params=params, timeout=40)
        response.raise_for_status()
        data = response.json().get("data", [])
        if not data:
            break
        results.extend(data)
    return results