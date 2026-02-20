## IUCG Internship Scraper

Automates the collection of consulting and data-focused internships for the IUCG team. The script pulls new roles from the JSearch API, cleans and deduplicates the data, and updates a shared Excel workbook in the synced OneDrive SharePoint folder so members always have the latest opportunities.

### What it does
1. Runs custom JSearch queries for consulting and data internships.
2. Normalizes results (title, company, location, links, etc.).
3. Appends to separate Excel sheets (“Consulting” and “Data & Analytics”) while removing duplicates and sorting by date.

### Run manually
```bash
source .venv/bin/activate
python src/pipeline_pt1.py