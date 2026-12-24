
#!/usr/bin/env bash

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

TMP_DIR="$(mktemp -d /tmp/energy-pipeline-test.XXXXXX)"

trap 'rm -rf -- "$TMP_DIR"' EXIT

PROJECT="$TMP_DIR/project"
MOCK_BIN="$TMP_DIR/bin"
CALLS="$TMP_DIR/calls.txt"
TEST_LOG="$TMP_DIR/pipeline.log"

mkdir -p \
    "$PROJECT/scripts" \
    "$PROJECT/target" \
    "$PROJECT/data/processed" \
    "$PROJECT/src/main/java/com/energybigdata" \
    "$PROJECT/src/j5_peak_java" \
    "$MOCK_BIN"

# Use the real automation script in a temporary project.

cp "$ROOT/scripts/run_jobs.sh" \
    "$PROJECT/scripts/run_jobs.sh"

# Simulated source files and dataset.

for name in \
    J1DailyConsumption \
    J2HourlyConsumption \
    J3Top10Annual \
    J4MonthlyConsumption
do
    touch "$PROJECT/src/main/java/com/energybigdata/$name.java"
done

touch "$PROJECT/src/j5_peak_java/MaxPeakJob.java"
touch "$PROJECT/data/processed/consumption_long.csv"

touch "$PROJECT/scripts/export_results.py"
touch "$PROJECT/scripts/validate_results.py"

touch "$CALLS"

# Create simulated Hadoop and build commands.

cat > "$MOCK_BIN/mock_command" <<'EOF'
#!/usr/bin/env bash

case "$(basename "$0")" in

    hadoop)
        if [[ "${1:-}" == "classpath" ]]; then
            echo "/mock/hadoop.jar"
            exit 0
        fi

        if [[ "${1:-}" == "jar" ]]; then

            main_class="${3:-}"

            echo "$main_class" >> "$MOCK_CALLS"

            case "$main_class" in

                com.energybigdata.J1DailyConsumption)
                    echo "SIMULATED: J1 SUCCESS"
                    exit 0
                    ;;

                com.energybigdata.J2HourlyConsumption)
                    echo "SIMULATED: J2 FAILURE"
                    exit 9
                    ;;

                *)
                    echo "ERROR: Unexpected job execution"
                    exit 99
                    ;;

            esac
        fi
        ;;

    hdfs)
        if [[ "$*" == *"_SUCCESS"* ]]; then
            exit 0
        fi

        if [[ "$*" == *"-test -e"* ]]; then
            exit 1
        fi

        exit 0
        ;;

    mvn|javac|jar|yarn)
        echo "SIMULATED: $(basename "$0")"
        exit 0
        ;;

    python3)
        echo "ERROR: Export or validation should not run"
        exit 99
        ;;

esac

exit 0
EOF

chmod +x "$MOCK_BIN/mock_command"

for cmd in hadoop hdfs mvn javac jar yarn python3
do
    ln -s mock_command "$MOCK_BIN/$cmd"
done

# Run the pipeline with simulated commands only.

status=0

PATH="$MOCK_BIN:$PATH" \
MOCK_CALLS="$CALLS" \
bash "$PROJECT/scripts/run_jobs.sh" 2014 \
    > "$TEST_LOG" 2>&1 || status=$?

cat "$TEST_LOG"

echo ""
echo "Pipeline exit code: $status"

echo "Executed jobs:"
cat "$CALLS"

# Exactly J1 and J2 must have been called.

printf '%s\n' \
    "com.energybigdata.J1DailyConsumption" \
    "com.energybigdata.J2HourlyConsumption" \
    | diff -u - "$CALLS"

# The pipeline must stop at J2.

if [[ "$status" -ne 1 ]]; then
    echo "STOP BEHAVIOR TEST: FAIL"
    exit 1
fi

if ! grep -Fq \
    "ERROR: J2 failed. Pipeline stopped." \
    "$TEST_LOG"
then
    echo "STOP BEHAVIOR TEST: FAIL"
    exit 1
fi

echo ""
echo "J3: NOT EXECUTED"
echo "J4: NOT EXECUTED"
echo "J5: NOT EXECUTED"
echo "STOP BEHAVIOR TEST: PASS"
