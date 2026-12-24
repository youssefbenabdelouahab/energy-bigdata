
import argparse
import csv
import subprocess
import tempfile

from decimal import Decimal
from pathlib import Path


# HDFS directory, CSV filename, number of fields
JOBS = [
    ("j1_daily", "j1_daily.csv", 5),
    ("j2_hourly", "j2_hourly.csv", 4),
    ("j3_top10", "j3_top10.csv", 3),
    ("j4_monthly", "j4_monthly.csv", 3),
    ("j5_peak_java", "j5_peak_java.csv", 3),
]


def read_hdfs_output(path):
    result = subprocess.run(
        ["hdfs", "dfs", "-cat", f"{path}/part-r-*"],
        check=True,
        stdout=subprocess.PIPE,
        text=True
    )

    return result.stdout


def normalize_line(line, job, expected_fields):
    # Remove trailing tabs and normalize separators.
    line = line.strip()

    if not line:
        return None

    line = line.replace("\t", ",")

    fields = [
        field.strip()
        for field in line.split(",")
    ]

    if len(fields) != expected_fields:
        raise ValueError(
            f"{job}: Invalid column count: {line}"
        )

    if any(not field for field in fields):
        raise ValueError(
            f"{job}: Empty field: {line}"
        )

    # Normalize J5 energy to six decimal places.
    if job == "j5_peak_java":
        energy = Decimal(fields[1])

        if not energy.is_finite() or energy < 0:
            raise ValueError(
                f"{job}: Invalid energy: {fields[1]}"
            )

        fields[1] = f"{energy:.6f}"

    return fields


def export_job(hdfs_root, folder, job, filename, columns):

    hdfs_path = f"{hdfs_root}/{job}"

    data = read_hdfs_output(hdfs_path)

    rows = []

    for line in data.splitlines():
        fields = normalize_line(
            line,
            job,
            columns
        )

        if fields is not None:
            rows.append(fields)

    if not rows:
        raise ValueError(
            f"{job}: Empty result"
        )

    output = folder / filename

    with output.open(
        "w",
        encoding="utf-8",
        newline=""
    ) as f:

        writer = csv.writer(
            f,
            lineterminator="\n"
        )

        writer.writerows(rows)

    print(
        f"SUCCESS: {filename} - "
        f"{len(rows)} records"
    )


def main():

    parser = argparse.ArgumentParser(
        description="Export Hadoop results to CSV"
    )

    parser.add_argument("hdfs_root")
    parser.add_argument("output_dir")

    args = parser.parse_args()

    destination = Path(
        args.output_dir
    ).resolve()

    if destination.exists():
        raise FileExistsError(
            f"Output directory exists: {destination}"
        )

    destination.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    # Prepare all results before publishing the directory.
    with tempfile.TemporaryDirectory(
        prefix=".export-",
        dir=destination.parent
    ) as tmp:

        staging = Path(tmp) / "results"
        staging.mkdir()

        for job, filename, columns in JOBS:
            export_job(
                args.hdfs_root,
                staging,
                job,
                filename,
                columns
            )

        staging.rename(destination)

    print("ALL RESULTS EXPORTED SUCCESSFULLY")
    print(f"Output directory: {destination}")


if __name__ == "__main__":
    main()
