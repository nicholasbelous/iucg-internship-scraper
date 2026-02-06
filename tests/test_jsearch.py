import json
from pathlib import Path
from unittest.mock import MagicMock

import pytest

from src.fetchers import jsearch


def test_load_api_key_reads_config(tmp_path, monkeypatch):
    """
    Ensure load_api_key() reads the RapidAPI key from config/api_keys.json.
    """
    config_dir = tmp_path / "config"
    config_dir.mkdir()
    config_path = config_dir / "api_keys.json"
    config_path.write_text(json.dumps({"jsearch_api_key": "fake-key"}))

    # Make sure jsearch looks in our temporary repository root
    monkeypatch.chdir(tmp_path)

    assert jsearch.load_api_key() == "fake-key"


def test_fetch_jobs_handles_multiple_pages(monkeypatch):
    """
    fetch_jobs() should aggregate results across pages and stop when no data is returned.
    """
    # Arrange mock API responses
    page_payloads = [
        {"data": [{"job_id": "1"}, {"job_id": "2"}]},  # page 1
        {"data": [{"job_id": "3"}]},                   # page 2
        {"data": []},                                  # page 3 → triggers break
    ]
    requests_called_with = []

    def fake_get(url, headers, params, timeout):
        requests_called_with.append(params.copy())
        payload = page_payloads.pop(0)

        response = MagicMock()
        response.json.return_value = payload
        response.raise_for_status.return_value = None
        return response

    # Patch dependencies
    monkeypatch.setattr(jsearch, "load_api_key", lambda: "fake-key")
    monkeypatch.setattr(jsearch.requests, "get", fake_get)

    # Act
    results = jsearch.fetch_jobs(
        query="consulting internship",
        page=1,
        num_pages=3,
        location="United States",
    )

    # Assert
    assert [job["job_id"] for job in results] == ["1", "2", "3"]
    assert requests_called_with == [
        {"query": "consulting internship", "page": 1, "location": "United States"},
        {"query": "consulting internship", "page": 2, "location": "United States"},
        {"query": "consulting internship", "page": 3, "location": "United States"},
    ]