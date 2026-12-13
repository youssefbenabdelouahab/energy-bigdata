#!/bin/bash
set -euo pipefail

PROJECT="/projects/energy"

RAW="data/raw/LD2011_2014.txt"
CLEAN="data/processed/consumption_long.csv"

if [[ ! -f "$RAW" || ! -f "$CLEAN" ]]; then
    echo "ERROR: Required input file is missing."
    exit 1
fi

echo "Creating HDFS directories..."

hdfs dfs -mkdir -p "$PROJECT/raw"
hdfs dfs -mkdir -p "$PROJECT/clean"
hdfs dfs -mkdir -p "$PROJECT/output"

echo "Uploading original dataset..."
hdfs dfs -put -f "$RAW" "$PROJECT/raw/"

echo "Uploading prepared dataset..."
hdfs dfs -put -f "$CLEAN" "$PROJECT/clean/"

echo ""
echo "HDFS upload completed successfully."
hdfs dfs -ls "$PROJECT/raw"
hdfs dfs -ls "$PROJECT/clean"
