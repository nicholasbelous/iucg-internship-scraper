import json
from pathlib import Path
import requests

API_URL = "https://jsearch.p.rapidapi.com/search"

def load_api_key():
    with open(Path("config/api_keys.json")) as fp:
        data = json.load(fp)
    return data["jsearch_api_key"]

def fetch_jobs(query: str, page: int = 1, num_pages: int = 1, **extra):
    """
    Fetch jobs from JSearch
    
    :param query: Search Keywords ("consulting intern)
    :param page: Starting page number
    :param num_pages: How many pages to fetch 1 = ~10 jobs
    :param extra: additional filters (location, employment type, etc.)
    """
    
    headers = {
        "X-RapidAPI-Key": load_api_key(),
        "X-RapidAPI-Host": "jsearch.p.rapidapi.com",
    }
    
    results = []
    
    for current_page in range(page, page + num_pages):
        params = {"query": query, "page": current_page, **extra}
        response = requests.get(API_URL, headers=headers, params=params, timeout=20)
        response.raise_for_status()
        payload = response.json()
        data = payload.get("data", [])
        if not data:
            break
        results.extend(data)
    return results