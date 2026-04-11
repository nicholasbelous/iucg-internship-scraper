import json
import logging
import os
from pathlib import Path
import pandas as pd

OUTPUT_PATH_ENV_VAR = "INTERNSHIP_EXCEL_PATH"
OUTPUT_PATH_CONFIG = Path("config/output_paths.json")
PROJECT_OUTPUT_PATH_CONFIG = Path(__file__).resolve().parents[1] / "config" / "output_paths.json"


def load_excel_path():
    env_path = os.getenv(OUTPUT_PATH_ENV_VAR, "").strip()
    if env_path:
        return Path(env_path).expanduser()

    config_path = OUTPUT_PATH_CONFIG if OUTPUT_PATH_CONFIG.exists() else PROJECT_OUTPUT_PATH_CONFIG
    if not config_path.exists():
        raise FileNotFoundError(
            "Missing output path config at config/output_paths.json and "
            "INTERNSHIP_EXCEL_PATH is not set."
        )

    with open(config_path) as fp:
        data = json.load(fp)

    excel_path = str(data.get("excel_path", "")).strip()
    if not excel_path:
        raise ValueError(
            "config/output_paths.json is missing 'excel_path', and "
            "INTERNSHIP_EXCEL_PATH is not set."
        )

    return Path(excel_path).expanduser()


def build_dedupe_key(df: pd.DataFrame, dedupe_columns: list[str]) -> pd.Series:
    normalized = (
        df[dedupe_columns]
        .fillna("")
        .astype(str)
        .apply(lambda col: col.str.strip().str.lower())
    )
    return normalized.agg("|".join, axis=1)


def append_jobs_to_excel(
    new_df: pd.DataFrame,
    sheet_name: str,
    dedupe_columns: list[str] | None = None,
    sort_by: str | None = "Date Posted",
    logger: logging.Logger | None = None,
) -> dict[str, int]:
    logger = logger or logging.getLogger(__name__)
    excel_path = load_excel_path()
    excel_path.parent.mkdir(parents=True, exist_ok=True)

    dedupe_columns = dedupe_columns or ["Title", "Company", "Location", "URL"]

    new_df = new_df.copy()
    for col in dedupe_columns:
        if col not in new_df.columns:
            raise ValueError(f"Missing required dedupe column '{col}' in new DataFrame.")

    if excel_path.exists():
        try:
            existing_df = pd.read_excel(excel_path, sheet_name=sheet_name)
        except ValueError:
            existing_df = pd.DataFrame(columns=new_df.columns)
    else:
        existing_df = pd.DataFrame(columns=new_df.columns)

    combined_df = pd.concat([existing_df, new_df], ignore_index=True)

    combined_df["__dedupe_key"] = build_dedupe_key(combined_df, dedupe_columns)
    combined_df = combined_df.drop_duplicates(subset="__dedupe_key", keep="first")
    combined_df = combined_df.drop(columns="__dedupe_key")

    if sort_by and sort_by in combined_df.columns:
        sort_key = pd.to_datetime(combined_df[sort_by], errors="coerce")
        combined_df = (
            combined_df.assign(__sort_key=sort_key)
            .sort_values("__sort_key", ascending=False, na_position="last")
            .drop(columns="__sort_key")
        )

    if excel_path.exists():
        with pd.ExcelWriter(
            excel_path,
            engine="openpyxl",
            mode="a",
            if_sheet_exists="replace",
        ) as writer:
            combined_df.to_excel(writer, sheet_name=sheet_name, index=False)
    else:
        combined_df.to_excel(excel_path, sheet_name=sheet_name, index=False)

    existing_rows = len(existing_df)
    incoming_rows = len(new_df)
    total_rows = len(combined_df)
    duplicates_removed = (existing_rows + incoming_rows) - total_rows
    new_rows_after_dedupe = max(total_rows - existing_rows, 0)

    logger.info(
        "Sheet '%s' updated. existing=%d incoming=%d duplicates_removed=%d total=%d",
        sheet_name,
        existing_rows,
        incoming_rows,
        duplicates_removed,
        total_rows,
    )

    return {
        "existing_rows": existing_rows,
        "incoming_rows": incoming_rows,
        "new_rows_after_dedupe": new_rows_after_dedupe,
        "duplicates_removed": duplicates_removed,
        "total_rows": total_rows,
    }
