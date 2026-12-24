
#!/usr/bin/env bash

set -Eeuo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

EVID="$ROOT/docs/evidence/youssef/sprint3"

INPUT="/projects/energy/clean/consumption_long.csv"
OUTPUT_BASE="/projects/energy/output/runs"

JAR="$ROOT/target/energy-consumption-analysis-1.0-SNAPSHOT.jar"
JAVA_SRC="$ROOT/src/main/java/com/energybigdata"

LOCAL_INPUT="$ROOT/data/processed/consumption_long.csv"

YEARS=(2011 2012 2013 2014)

RUN_ID="$(date -u +%Y%m%d_%H%M%S)"
HDFS_RUN="$OUTPUT_BASE/$RUN_ID"
LOG_DIR="$EVID/runs/$RUN_ID"
EXPORT_DIR="$ROOT/results/$RUN_ID"

trap 'echo "ERROR: Pipeline stopped at line $LINENO" >&2' ERR

# Check required commands
for command in hadoop hdfs yarn mvn jar python3; do
    if ! command -v "$command" >/dev/null 2>&1; then
        echo "ERROR: Missing command: $command"
        exit 1
    fi
done

# Check Java source files
for file in \
    "$JAVA_SRC/J1DailyConsumption.java" \
    "$JAVA_SRC/J2HourlyConsumption.java" \
    "$JAVA_SRC/J3Top10Annual.java" \
    "$JAVA_SRC/J4MonthlyConsumption.java" \
    "$JAVA_SRC/J5MaxPeak.java"
do
    if [[ ! -f "$file" ]]; then
        echo "ERROR: Missing source file: $file"
        exit 1
    fi
done

# Check local reference dataset
if [[ ! -f "$LOCAL_INPUT" ]]; then
    echo "ERROR: Local reference dataset not found."
    exit 1
fi

# Check HDFS input
if ! hdfs dfs -test -f "$INPUT"; then
    echo "ERROR: HDFS input file not found."
    exit 1
fi

# Prevent overwriting previous runs
if hdfs dfs -test -e "$HDFS_RUN"; then
    echo "ERROR: HDFS run directory already exists."
    exit 1
fi

if [[ -e "$LOG_DIR" || -e "$EXPORT_DIR" ]]; then
    echo "ERROR: Local run directory already exists."
    exit 1
fi

mkdir -p "$LOG_DIR"

echo "========================================="
echo "ENERGY BIG DATA - MAPREDUCE PIPELINE"
echo "Run ID: $RUN_ID"
echo "J3 years: ${YEARS[*]}"
echo "Input: $INPUT"
echo "Output: $HDFS_RUN"
echo "Logs: $LOG_DIR"
echo "========================================="

# Build all five MapReduce jobs
echo "Building all five MapReduce jobs..."

mvn clean package -DskipTests \
    2>&1 | tee "$LOG_DIR/build_maven.log"

if [[ ! -f "$JAR" ]]; then
    echo "ERROR: JAR was not generated."
    exit 1
fi

# Check YARN
echo "Checking YARN..."

yarn node -list 2>&1 | tee "$LOG_DIR/yarn_nodes.log"

# Create run output directory
hdfs dfs -mkdir -p "$HDFS_RUN"

# Reusable job execution function
run_job() {
    local name="$1"
    local main_class="$2"
    local success_path="$3"

    shift 3

    local logfile="$LOG_DIR/${name}.log"
    local start_time
    local end_time

    echo ""
    echo "STARTING $name"

    start_time="$(date +%s)"

    hadoop jar "$JAR" "$main_class" "$@" \
        2>&1 | tee "$logfile"

    if ! hdfs dfs -test -e "$success_path/_SUCCESS"; then
        echo "ERROR: $name success marker missing."
        exit 1
    fi

    end_time="$(date +%s)"

    {
        echo "Job: $name"
        echo "Status: SUCCESS"
        echo "Duration: $((end_time - start_time)) seconds"
        echo "Output: $success_path"
    } | tee -a "$logfile"

    echo "$name: SUCCESS" >> "$LOG_DIR/run_summary.txt"
}

# J1 - Daily consumption (once)
run_job \
    "J1" \
    "com.energybigdata.J1DailyConsumption" \
    "$HDFS_RUN/j1_daily" \
    "$INPUT" "$HDFS_RUN/j1_daily"

# J2 - Hourly consumption (once)
run_job \
    "J2" \
    "com.energybigdata.J2HourlyConsumption" \
    "$HDFS_RUN/j2_hourly" \
    "$INPUT" "$HDFS_RUN/j2_hourly"

# J3 - Annual Top 10 (four years)
for year in "${YEARS[@]}"; do

    run_job \
        "J3_${year}" \
        "com.energybigdata.J3Top10Annual" \
        "$HDFS_RUN/j3_top10_${year}" \
        "$HDFS_RUN/j1_daily" \
        "$HDFS_RUN/j3_annual_tmp_${year}" \
        "$HDFS_RUN/j3_top10_${year}" \
        "$year"

done

# J4 - Monthly consumption (once)
run_job \
    "J4" \
    "com.energybigdata.J4MonthlyConsumption" \
    "$HDFS_RUN/j4_monthly" \
    "$INPUT" "$HDFS_RUN/j4_monthly"

# J5 - Maximum peak per site (once)
run_job \
    "J5" \
    "com.energybigdata.J5MaxPeak" \
    "$HDFS_RUN/j5_peak_java" \
    "$INPUT" "$HDFS_RUN/j5_peak_java"

# Export all results to CSV
echo ""
echo "Exporting results for all years..."

python3 "$ROOT/scripts/export_results.py" \
    "$HDFS_RUN" "$EXPORT_DIR" \
    2>&1 | tee "$LOG_DIR/export_results.log"

# Independently validate all five jobs and all four J3 years
echo ""
echo "Validating all jobs and annual rankings..."

python3 "$ROOT/scripts/validate_results.py" \
    --input "$LOCAL_INPUT" \
    --results "$EXPORT_DIR" \
    2>&1 | tee "$LOG_DIR/validation_results.log"

echo ""
echo "ALL VALIDATION TESTS PASSED"

# Save HDFS output listing
hdfs dfs -ls -R "$HDFS_RUN" \
    | tee "$LOG_DIR/hdfs_outputs.txt"

echo ""
echo "========================================="
echo "ALL MAPREDUCE JOBS COMPLETED SUCCESSFULLY"
echo "Run ID: $RUN_ID"
echo "J3 years: ${YEARS[*]}"
echo "HDFS output: $HDFS_RUN"
echo "CSV results: $EXPORT_DIR"
echo "Logs: $LOG_DIR"
echo "========================================="
            