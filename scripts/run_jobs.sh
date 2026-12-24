
#!/usr/bin/env bash

set -Eeuo pipefail

# Project paths
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

EVID="$ROOT/docs/evidence/rida/sprint3"

INPUT="/projects/energy/clean/consumption_long.csv"
OUTPUT_BASE="/projects/energy/output/runs"

JAR="$ROOT/target/energy-consumption-analysis-1.0-SNAPSHOT.jar"

JAVA_SRC="$ROOT/src/main/java/com/energybigdata"
J5_SRC="$ROOT/src/j5_peak_java/MaxPeakJob.java"

# Validate arguments
if [[ $# -ne 1 ]]; then
    echo "Usage: $0 <year>"
    echo "Example: $0 2014"
    exit 2
fi

YEAR="$1"

if [[ ! "$YEAR" =~ ^201[1-4]$ ]]; then
    echo "ERROR: Year must be between 2011 and 2014."
    exit 2
fi

RUN_ID="$(date -u +%Y%m%d_%H%M%S)"

HDFS_RUN="$OUTPUT_BASE/$RUN_ID"
LOG_DIR="$EVID/runs/$RUN_ID"

# Stop on error
trap 'echo "ERROR: Pipeline stopped at line $LINENO" >&2' ERR

# Check required programs
for command in hadoop hdfs yarn mvn javac jar python3
do
    if ! command -v "$command" >/dev/null 2>&1; then
        echo "ERROR: Missing command: $command"
        exit 1
    fi
done

# Check required Java source files
for file in \
    "$JAVA_SRC/J1DailyConsumption.java" \
    "$JAVA_SRC/J2HourlyConsumption.java" \
    "$JAVA_SRC/J3Top10Annual.java" \
    "$JAVA_SRC/J4MonthlyConsumption.java" \
    "$J5_SRC"
do
    if [[ ! -f "$file" ]]; then
        echo "ERROR: Missing source file: $file"
        echo "Integrate the required team contributions first."
        exit 1
    fi
done

# Check local reference dataset for validation.

LOCAL_INPUT="$ROOT/data/processed/consumption_long.csv"

if [[ ! -f "$LOCAL_INPUT" ]]; then
    echo "ERROR: Local reference dataset not found."
    exit 1
fi

# Verify HDFS input
if ! hdfs dfs -test -f "$INPUT"; then
    echo "ERROR: HDFS input file not found."
    exit 1
fi

# Prevent overwriting an existing run
if hdfs dfs -test -e "$HDFS_RUN"; then
    echo "ERROR: HDFS run directory already exists."
    exit 1
fi

if [[ -e "$LOG_DIR" ]]; then
    echo "ERROR: Local log directory already exists."
    exit 1
fi

mkdir -p "$LOG_DIR"

echo "========================================="
echo "ENERGY BIG DATA - MAPREDUCE PIPELINE"
echo "Run ID: $RUN_ID"
echo "Selected year: $YEAR"
echo "Input: $INPUT"
echo "Output: $HDFS_RUN"
echo "Logs: $LOG_DIR"
echo "========================================="

# Build Maven project
echo "Building J1, J2, J3 and J4..."

mvn -o package -DskipTests \
    2>&1 | tee "$LOG_DIR/build_maven.log"

# Compile J5 separately
echo "Building J5..."

J5_BUILD="$(mktemp -d "$ROOT/target/j5-build.XXXXXX")"

javac -cp "$(hadoop classpath --glob)" \
    -d "$J5_BUILD" \
    "$J5_SRC"

J5_JAR="$J5_BUILD/j5_peak.jar"

jar cf "$J5_JAR" -C "$J5_BUILD" .

# Check YARN
yarn node -list \
    2>&1 | tee "$LOG_DIR/yarn_nodes.log"

# Create output directory
hdfs dfs -mkdir -p "$HDFS_RUN"

# Reusable job execution function
run_job() {

    local name="$1"
    local job_jar="$2"
    local main_class="$3"
    local success_path="$4"

    shift 4

    local logfile="$LOG_DIR/${name}.log"
    local start_time
    local end_time

    echo ""
    echo "STARTING $name"

    start_time="$(date +%s)"

    if hadoop jar "$job_jar" "$main_class" "$@" \
        2>&1 | tee "$logfile"
    then
        echo "$name execution completed."
    else
        echo "ERROR: $name failed. Pipeline stopped." >&2
        exit 1
    fi

    if ! hdfs dfs -test -e "$success_path/_SUCCESS"; then
        echo "ERROR: $name success marker missing." >&2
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

# J1 - Daily energy consumption
run_job \
    "J1" "$JAR" \
    "com.energybigdata.J1DailyConsumption" \
    "$HDFS_RUN/j1_daily" \
    "$INPUT" "$HDFS_RUN/j1_daily"

# J2 - Hourly energy consumption
run_job \
    "J2" "$JAR" \
    "com.energybigdata.J2HourlyConsumption" \
    "$HDFS_RUN/j2_hourly" \
    "$INPUT" "$HDFS_RUN/j2_hourly"

# J3 - Annual Top 10
# Stage 1: Annual totals
# Stage 2: Ranking
run_job \
    "J3" "$JAR" \
    "com.energybigdata.J3Top10Annual" \
    "$HDFS_RUN/j3_top10" \
    "$HDFS_RUN/j1_daily" \
    "$HDFS_RUN/j3_annual_tmp" \
    "$HDFS_RUN/j3_top10" \
    "$YEAR"

# J4 - Monthly energy consumption
run_job \
    "J4" "$JAR" \
    "com.energybigdata.J4MonthlyConsumption" \
    "$HDFS_RUN/j4_monthly" \
    "$INPUT" "$HDFS_RUN/j4_monthly"

# J5 - Maximum peak per site
run_job \
    "J5" "$J5_JAR" \
    "MaxPeakJob" \
    "$HDFS_RUN/j5_peak_java" \
    "$INPUT" "$HDFS_RUN/j5_peak_java"
# Export all job outputs to normalized CSV files.

EXPORT_DIR="$ROOT/data/results/runs/$RUN_ID"

python3 "$ROOT/scripts/export_results.py" \
    "$HDFS_RUN" "$EXPORT_DIR" \
    2>&1 | tee "$LOG_DIR/export_results.log"
# Independently validate every MapReduce result.

echo "Validating all five jobs..."

python3 "$ROOT/scripts/validate_results.py" \
    --input "$ROOT/data/processed/consumption_long.csv" \
    --results "$EXPORT_DIR" \
    --year "$YEAR" \
    2>&1 | tee "$LOG_DIR/validation_results.log"

echo "ALL VALIDATION TESTS PASSED"
# Final HDFS verification
hdfs dfs -ls -R "$HDFS_RUN" \
    | tee "$LOG_DIR/hdfs_outputs.txt"

echo "========================================="
echo "ALL FIVE JOBS COMPLETED SUCCESSFULLY"
echo "Run ID: $RUN_ID"
echo "Output: $HDFS_RUN"
echo "Logs: $LOG_DIR"
echo "========================================="
