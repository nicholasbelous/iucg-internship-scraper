## IUCG Internship Scraper

Automates collection of U.S. consulting and data-focused internships for IUCG.
The pipeline pulls postings from JSearch (RapidAPI), normalizes and deduplicates
them, then updates an Excel workbook in a shared OneDrive/SharePoint location.

## Current Capabilities

1. Runs grouped JSearch queries for:
   - Consulting (`consulting intern`)
   - Strategy (`strategy intern`)
   - Data Analytics (`data analytics intern`)
   - Data Engineering (`data engineer intern`)
   - Data Science (`data science intern`)
2. Applies filters for internship roles in the United States, posted in the last week.
3. Normalizes fields such as title, company, location, apply URL, date posted, and employment type.
4. Saves per-group CSV snapshots to `data/`.
5. Writes and deduplicates results in Excel sheets:
   - `Consulting - Raw`
   - `Data & Analytics - Raw`
6. Logs each run (query counts, failures, dedupe stats) to console and `logs/pipeline.log`.
7. Continues processing other queries if one query fails (unless `--fail-fast` is used).

## Project Structure

```text
.
├── config/
│   ├── api_keys.json
│   └── output_paths.json
├── data/
├── logs/
├── src/
│   ├── pipeline.py
│   ├── normalize.py
│   ├── output.py
│   └── fetchers/
│       └── jsearch.py
└── tests/
```

## Setup

### 1) Create and activate a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2) Install dependencies

```bash
pip install -r requirements.txt
```

### 3) Configure credentials and output path

Create `config/api_keys.json`:

```json
{
  "jsearch_api_key": "YOUR_RAPIDAPI_KEY"
}
```

Create `config/output_paths.json`:

```json
{
  "excel_path": "/absolute/path/to/Internship_Postings.xlsx"
}
```

Optional environment variable overrides:
- `JSEARCH_API_KEY` overrides `config/api_keys.json`
- `INTERNSHIP_EXCEL_PATH` overrides `config/output_paths.json`

## Run the Pipeline

From the repository root:

```bash
source .venv/bin/activate
python src/pipeline.py
```

Useful flags:

```bash
python src/pipeline.py --no-csv
python src/pipeline.py --fail-fast
python src/pipeline.py --debug
```

What happens on each run:
1. Pulls jobs for each configured query group.
2. Normalizes and combines results by sheet group.
3. Saves CSV snapshots to `data/`.
4. Appends/replaces target Excel sheets with dedupe + sorting.

## Testing

Run tests from repository root:

```bash
pytest -q
```

## How Dedupe Works

`src/output.py` deduplicates using a normalized key built from:
- `Title`
- `Company`
- `Location`
- `URL`

It trims whitespace, lowercases values, and keeps the first occurrence.

## Next Improvements

The following would provide the next biggest gains:

1. Move `SEARCH_GROUPS` into a config file (JSON/YAML) so category changes do not require code edits.
2. Add end-to-end integration tests with mocked API payload fixtures for full pipeline behavior.
3. Add automatic alerting (email/Slack) when all queries fail or output writes fail.
4. Add scheduling docs and scripts for launchd/cron with environment-safe paths.
