import json
import os
from pathlib import Path
import requests
from requests.adapters import HTTPAdapter, Retry

API_URL = "https://jsearch.p.rapidapi.com/search"
API_KEY_ENV_VAR = "JSEARCH_API_KEY"
API_KEY_PATH = Path("config/api_keys.json")
PROJECT_API_KEY_PATH = Path(__file__).resolve().parents[2] / "config" / "api_keys.json"

def load_api_key():
    env_key = os.getenv(API_KEY_ENV_VAR, "").strip()
    if env_key:
        return env_key

    api_key_path = API_KEY_PATH if API_KEY_PATH.exists() else PROJECT_API_KEY_PATH
    if not api_key_path.exists():
        raise FileNotFoundError(
            "Missing API key config file at config/api_keys.json and "
            "JSEARCH_API_KEY is not set."
        )

    with open(api_key_path) as fp:
        data = json.load(fp)

    api_key = str(data.get("jsearch_api_key", "")).strip()
    if not api_key:
        raise ValueError(
            "config/api_keys.json is missing 'jsearch_api_key', and "
            "JSEARCH_API_KEY is not set."
        )
    return api_key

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
        try:
            response = session.get(API_URL, headers=headers, params=params, timeout=40)
            response.raise_for_status()
        except requests.RequestException as exc:
            raise RuntimeError(
                f"Failed to fetch JSearch results for query='{query}' page={current_page}."
            ) from exc

        payload = response.json()
        if not isinstance(payload, dict):
            break

        data = payload.get("data", [])
        if not isinstance(data, list):
            break
        if not data:
            break
        results.extend(data)
    return results
