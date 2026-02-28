#!/usr/bin/env bash

# navigate to the root directory
cd "$(dirname "$0")/.." || exit

# Run the python script to fetch the dags
echo "Fetching DAG visualizations..."
source .virtualenv/bin/activate
python scripts/fetch_dags.py "${1:-.}"
echo "Done!"
