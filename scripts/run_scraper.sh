#!/bin/bash
# src/scripts/run_scraper.sh
# Usage: ./src/scripts/run_scraper.sh machine1

# Get the machine config name from argument (default to machine1)
MACHINE_CONFIG=${1:-machine1}

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_ROOT="$( cd "$SCRIPT_DIR/../.." && pwd )"

# Load machine-specific environment variables
if [ -f "$SCRIPT_DIR/distributed/${MACHINE_CONFIG}.env" ]; then
    source "$SCRIPT_DIR/distributed/${MACHINE_CONFIG}.env"
    echo "📋 Loaded config: ${MACHINE_CONFIG}.env"
else
    echo "❌ Config file not found: $SCRIPT_DIR/distributed/${MACHINE_CONFIG}.env"
    exit 1
fi

# Change to project root
cd "$PROJECT_ROOT"

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
    echo "🐍 Virtual environment activated"
fi

# Log start
echo "🚀 Starting scraping batch for ${MACHINE_ID} at $(date)"
echo "📂 Processing files ${START_FILE} to ${END_FILE}"

# Run the batch scraper with machine-specific settings
python src/scripts/batch_scraper.py \
    --start ${START_FILE} \
    --end ${END_FILE} \
    --workers ${WORKERS} \
    --source-dir filtered_sources \
    --output-dir output

# Log completion
echo "✅ Scraping batch completed for ${MACHINE_ID} at $(date)" >> scraper.log