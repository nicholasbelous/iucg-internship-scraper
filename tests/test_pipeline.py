import logging

import pandas as pd

from src import pipeline


def test_run_pipeline_continues_after_query_failure(monkeypatch):
    monkeypatch.setattr(
        pipeline,
        "SEARCH_GROUPS",
        [
            {
                "sheet_name": "Test Sheet",
                "queries": [
                    {"label": "Broken", "query": "broken", "params": {}},
                    {"label": "Working", "query": "working", "params": {}},
                ],
            }
        ],
    )

    def fake_fetch_and_normalize(query_def: dict) -> pd.DataFrame:
        if query_def["label"] == "Broken":
            raise RuntimeError("boom")
        return pd.DataFrame(
            [
                {
                    "date_posted": "2026-04-11",
                    "company": "Acme",
                    "title": "Intern",
                    "location": "Boston, MA",
                    "url": "https://example.com/1",
                    "employment_type": "INTERN",
                }
            ]
        )

    captured_writes = []

    def fake_append_jobs_to_excel(new_df, sheet_name, dedupe_columns=None, sort_by="Date Posted", logger=None):
        captured_writes.append((sheet_name, len(new_df)))
        return {
            "existing_rows": 0,
            "incoming_rows": len(new_df),
            "new_rows_after_dedupe": len(new_df),
            "duplicates_removed": 0,
            "total_rows": len(new_df),
        }

    monkeypatch.setattr(pipeline, "fetch_and_normalize", fake_fetch_and_normalize)
    monkeypatch.setattr(pipeline, "append_jobs_to_excel", fake_append_jobs_to_excel)

    logger = logging.getLogger("test_pipeline")
    summary = pipeline.run_pipeline(write_csv=False, fail_fast=False, logger=logger)

    assert summary["queries_failed"] == 1
    assert summary["queries_succeeded"] == 1
    assert summary["rows_fetched"] == 1
    assert summary["sheets_updated"] == 1
    assert captured_writes == [("Test Sheet", 1)]
