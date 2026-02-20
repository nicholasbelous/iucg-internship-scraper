#!/bin/bash

# Full path to your project directory
PROJECT_DIR="/Users/nick/nick_vscode/iucg-internship-scraper"
VENV_DIR="$PROJECT_DIR/.venv"

cd "$PROJECT_DIR"

# Activate the virtual environment & run the pipeline
source "$VENV_DIR/bin/activate"
python src/pipeline_pt1.py >> "$PROJECT_DIR/logs/pipeline.log" 2>&1