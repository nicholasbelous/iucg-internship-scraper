#!/bin/bash
PROJECT_DIR="/Users/nick/nick_vscode/iucg-internship-scraper"
VENV_DIR="$PROJECT_DIR/.venv"
END_DATE="2025-05-01"   # change to the cutoff you want

if [[ $(date +%Y-%m-%d) > "$END_DATE" ]]; then
    echo "Disabling cron entry after $END_DATE." >> "$PROJECT_DIR/logs/pipeline.log"
    crontab -l | grep -v "run_pipeline.sh" | crontab -
    exit 0
fi

if [[ $(date +%Y-%m-%d) > "$END_DATE" ]]; then
    echo "Pipeline disabled after $END_DATE; exiting." >> "$PROJECT_DIR/logs/pipeline.log"
    exit 0
fi


cd "$PROJECT_DIR"
source "$VENV_DIR/bin/activate"
python src/pipeline_pt1.py >> "$PROJECT_DIR/logs/pipeline.log" 2>&1