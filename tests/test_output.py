import pandas as pd

from src.output import append_jobs_to_excel, load_excel_path


def _row(title: str, company: str, location: str, url: str, date_posted: str) -> dict:
    return {
        "Title": title,
        "Company": company,
        "Location": location,
        "URL": url,
        "Date Posted": date_posted,
        "Type": "INTERN",
    }


def test_load_excel_path_prefers_env(monkeypatch, tmp_path):
    excel_path = tmp_path / "jobs.xlsx"
    monkeypatch.setenv("INTERNSHIP_EXCEL_PATH", str(excel_path))
    resolved = load_excel_path()
    assert resolved == excel_path


def test_append_jobs_to_excel_dedupes_and_sorts(monkeypatch, tmp_path):
    excel_path = tmp_path / "jobs.xlsx"
    monkeypatch.setenv("INTERNSHIP_EXCEL_PATH", str(excel_path))

    first_batch = pd.DataFrame(
        [
            _row("Consulting Intern", "Example Co", "Boston, MA", "https://example.com/a", "2026-04-09"),
            _row("Data Intern", "DataCorp", "Remote", "https://example.com/b", "2026-04-08"),
        ]
    )
    second_batch = pd.DataFrame(
        [
            # Duplicate of first_batch row 1, with casing/spacing differences.
            _row(" consulting intern ", "EXAMPLE CO", "Boston, MA", "https://example.com/a", "2026-04-10"),
            _row("Strategy Intern", "StrategyWorks", "New York, NY", "https://example.com/c", "2026-04-11"),
        ]
    )

    append_jobs_to_excel(first_batch, sheet_name="Test")
    stats = append_jobs_to_excel(second_batch, sheet_name="Test")

    final_df = pd.read_excel(excel_path, sheet_name="Test")
    assert len(final_df) == 3
    assert stats["duplicates_removed"] == 1
    assert stats["new_rows_after_dedupe"] == 1

    ordered_dates = pd.to_datetime(final_df["Date Posted"], errors="coerce")
    assert ordered_dates.is_monotonic_decreasing
