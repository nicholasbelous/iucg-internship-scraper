from __future__ import annotations

import argparse
import logging
from pathlib import Path

import pandas as pd

try:
    from src.fetchers.jsearch import fetch_jobs
    from src.normalize import normalize_jsearch_job
    from src.output import append_jobs_to_excel
except ModuleNotFoundError:
    # Supports `python src/pipeline.py` from repository root.
    from fetchers.jsearch import fetch_jobs
    from normalize import normalize_jsearch_job
    from output import append_jobs_to_excel


LOGGER_NAME = "internship_pipeline"
PROJECT_ROOT = Path(__file__).resolve().parents[1]
LOG_PATH = PROJECT_ROOT / "logs" / "pipeline.log"
DATA_DIR = PROJECT_ROOT / "data"

SEARCH_GROUPS = [
    {
        "sheet_name": "Consulting - Raw",
        "queries": [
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
                "label": "Strategy",
                "query": "strategy intern",
                "params": {
                    "employment_type": "INTERN",
                    "location": "United States",
                    "remote_jobs_only": "false",
                    "date_posted": "week",
                    "page": 1,
                    "num_pages": 1,
                },
            },
        ],
    },
    {
        "sheet_name": "Data & Analytics - Raw",
        "queries": [
            {
                "label": "Data Analytics",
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
                    "num_pages": 1,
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
                    "num_pages": 1,
                },
            },
        ],
    },
]

COLUMN_MAPPING = [
    ("date_posted", "Date Posted"),
    ("company", "Company"),
    ("title", "Title"),
    ("location", "Location"),
    ("url", "URL"),
    ("employment_type", "Type"),
]


def configure_logging(debug: bool = False) -> logging.Logger:
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)

    level = logging.DEBUG if debug else logging.INFO
    logger = logging.getLogger(LOGGER_NAME)
    logger.setLevel(level)
    logger.propagate = False

    if logger.handlers:
        for handler in logger.handlers:
            handler.setLevel(level)
        return logger

    formatter = logging.Formatter(
        "%(asctime)s %(levelname)s [%(name)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    stream_handler = logging.StreamHandler()
    stream_handler.setLevel(level)
    stream_handler.setFormatter(formatter)

    file_handler = logging.FileHandler(LOG_PATH)
    file_handler.setLevel(level)
    file_handler.setFormatter(formatter)

    logger.addHandler(stream_handler)
    logger.addHandler(file_handler)
    return logger


def fetch_and_normalize(query_def: dict) -> pd.DataFrame:
    raw_jobs = fetch_jobs(query_def["query"], **query_def["params"])
    normalized = [
        normalize_jsearch_job(job, source_label="JSearch") for job in raw_jobs
    ]
    df = pd.DataFrame(normalized)
    if df.empty:
        return df

    df["category"] = query_def["label"]
    df = df.dropna(subset=["title", "url"])
    return df


def _csv_path_for_sheet(sheet_name: str) -> Path:
    file_name = f"jsearch_{sheet_name.lower().replace(' & ', '_').replace(' ', '_')}.csv"
    return DATA_DIR / file_name


def run_pipeline(
    write_csv: bool = True,
    fail_fast: bool = False,
    logger: logging.Logger | None = None,
) -> dict[str, int]:
    logger = logger or configure_logging()
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    summary = {
        "queries_succeeded": 0,
        "queries_failed": 0,
        "rows_fetched": 0,
        "rows_added_after_dedupe": 0,
        "duplicates_removed": 0,
        "sheets_updated": 0,
    }

    for group in SEARCH_GROUPS:
        frames = []
        sheet_name = group["sheet_name"]
        logger.info("Processing sheet group '%s'.", sheet_name)

        for query_def in group["queries"]:
            label = query_def["label"]
            query = query_def["query"]
            try:
                df = fetch_and_normalize(query_def)
            except Exception:
                summary["queries_failed"] += 1
                logger.exception("Query failed for %s (%s).", label, query)
                if fail_fast:
                    raise
                continue

            summary["queries_succeeded"] += 1

            if df.empty:
                logger.info("No results for %s (%s).", label, query)
                continue

            row_count = len(df)
            summary["rows_fetched"] += row_count
            logger.info("%d results for %s (%s).", row_count, label, query)
            frames.append(df)

        if not frames:
            logger.warning("No postings found for sheet '%s'.", sheet_name)
            continue

        combined = pd.concat(frames, ignore_index=True)
        subset = combined[[old for old, _ in COLUMN_MAPPING]].rename(
            columns=dict(COLUMN_MAPPING)
        )

        if write_csv:
            csv_path = _csv_path_for_sheet(sheet_name)
            subset.to_csv(csv_path, index=False)
            logger.info("Saved CSV snapshot to %s.", csv_path)

        write_stats = append_jobs_to_excel(subset, sheet_name=sheet_name, logger=logger)
        summary["rows_added_after_dedupe"] += write_stats["new_rows_after_dedupe"]
        summary["duplicates_removed"] += write_stats["duplicates_removed"]
        summary["sheets_updated"] += 1

    logger.info(
        "Pipeline complete. sheets_updated=%d queries_succeeded=%d queries_failed=%d "
        "rows_fetched=%d rows_added_after_dedupe=%d duplicates_removed=%d",
        summary["sheets_updated"],
        summary["queries_succeeded"],
        summary["queries_failed"],
        summary["rows_fetched"],
        summary["rows_added_after_dedupe"],
        summary["duplicates_removed"],
    )
    return summary


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the IUCG internship pipeline.")
    parser.add_argument(
        "--no-csv",
        action="store_true",
        help="Skip writing CSV snapshots to the data directory.",
    )
    parser.add_argument(
        "--fail-fast",
        action="store_true",
        help="Stop immediately on the first query failure.",
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable debug-level logging.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    logger = configure_logging(debug=args.debug)
    run_pipeline(
        write_csv=not args.no_csv,
        fail_fast=args.fail_fast,
        logger=logger,
    )


if __name__ == "__main__":
    main()
