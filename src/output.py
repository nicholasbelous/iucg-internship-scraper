import json
from pathlib import Path
import pandas as pd


def load_excel_path():
    with open("config/output_paths.json") as fp:
        data = json.load(fp)
    return Path(data["excel_path"])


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
):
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
        combined_df = combined_df.sort_values(sort_by, ascending=False, na_position="last")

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

    print(f"Sheet '{sheet_name}' updated. {len(combined_df)} total rows after dedupe.")