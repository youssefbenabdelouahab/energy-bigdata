
import argparse
import csv

from collections import defaultdict
from datetime import datetime
from decimal import Decimal, InvalidOperation
from itertools import combinations
from pathlib import Path


ZERO = Decimal("0")

ENERGY_TOLERANCE = Decimal("0.001")
AVERAGE_TOLERANCE = Decimal("0.000001")

CONFIG = {
    "J1": ("j1_daily.csv", 2, ["energy", "average", "count"]),
    "J2": ("j2_hourly.csv", 1, ["energy", "average", "count"]),
    "J3": ("j3_top10.csv", 1, ["text", "energy"]),
    "J4": ("j4_monthly.csv", 2, ["energy"]),
    "J5": ("j5_peak_java.csv", 1, ["average", "timestamp"]),
}


def new_stat():
    return [ZERO, 0]


def update_stat(stats, key, energy):
    stats[key][0] += energy
    stats[key][1] += 1


def calculate_expected(input_file, year):

    daily = defaultdict(new_stat)
    hourly = defaultdict(new_stat)
    monthly = defaultdict(lambda: ZERO)
    annual = defaultdict(lambda: ZERO)
    peaks = {}

    valid = 0
    invalid = 0
    headers = 0

    with open(input_file, encoding="utf-8") as f:

        for line in f:

            line = line.strip()

            if line in (
                "timestamp,site,consumption_kwh",
                "timestamp,client,energy_kwh"
            ):
                headers += 1
                continue

            fields = line.split(",")

            if len(fields) != 3:
                invalid += 1
                continue

            timestamp, site, value = [
                field.strip()
                for field in fields
            ]

            try:
                dt = datetime.fromisoformat(timestamp)
                energy = Decimal(value)

                if timestamp != dt.isoformat(
                    sep=" ",
                    timespec="seconds"
                ):
                    raise ValueError("Invalid timestamp")

                if not site or not energy.is_finite():
                    raise ValueError("Invalid measurement")

                if energy < ZERO:
                    raise ValueError("Negative energy")

            except (ValueError, InvalidOperation):
                invalid += 1
                continue

            valid += 1

            day = timestamp[:10]
            month = timestamp[:7]
            hour = timestamp[11:13]

            update_stat(daily, (site, day), energy)
            update_stat(hourly, (hour,), energy)

            monthly[(site, month)] += energy

            if dt.year == year:
                annual[site] += energy

            # Accept any real timestamp tied for maximum.
            if site not in peaks or energy > peaks[site][0]:
                peaks[site] = (energy, {timestamp})

            elif energy == peaks[site][0]:
                peaks[site][1].add(timestamp)

    ranking = sorted(
        annual.items(),
        key=lambda item: (-item[1], item[0])
    )[:10]

    expected = {
        "J1": {
            key: (total, total / count, count)
            for key, (total, count) in daily.items()
        },

        "J2": {
            key: (total, total / count, count)
            for key, (total, count) in hourly.items()
        },

        "J3": {
            (str(rank),): (site, total)
            for rank, (site, total)
            in enumerate(ranking, start=1)
        },

        "J4": {
            key: (total,)
            for key, total in monthly.items()
        },

        "J5": {
            (site,): (energy, timestamps)
            for site, (energy, timestamps)
            in peaks.items()
        }
    }

    print("Input headers:", headers)
    print("Valid measurements:", valid)
    print("Invalid records:", invalid)

    return expected


def read_actual(path, key_size, value_size):

    records = {}

    with path.open(
        encoding="utf-8",
        newline=""
    ) as f:

        for number, row in enumerate(csv.reader(f), 1):

            if len(row) != key_size + value_size:
                raise ValueError(
                    f"Invalid columns at row {number}"
                )

            key = tuple(row[:key_size])
            values = tuple(row[key_size:])

            if key in records:
                raise ValueError(
                    f"Duplicate key: {key}"
                )

            records[key] = values

    return records


def compare_value(actual, expected, kind):

    if kind in ("energy", "average"):

        value = Decimal(actual)

        if not value.is_finite() or value < ZERO:
            return False

        tolerance = (
            ENERGY_TOLERANCE
            if kind == "energy"
            else AVERAGE_TOLERANCE
        )

        return abs(value - expected) <= tolerance

    if kind == "count":
        return int(actual) == expected

    if kind == "timestamp":
        return actual in expected

    return actual == expected


def validate_job(job, folder, expected):

    filename, key_size, types = CONFIG[job]

    path = folder / filename

    actual = read_actual(
        path,
        key_size,
        len(types)
    )

    missing = expected.keys() - actual.keys()
    extra = actual.keys() - expected.keys()

    errors = len(missing) + len(extra)

    if missing:
        print("Missing keys:", list(missing)[:5])

    if extra:
        print("Unexpected keys:", list(extra)[:5])

    for key in expected.keys() & actual.keys():

        for got, wanted, kind in zip(
            actual[key],
            expected[key],
            types
        ):

            if not compare_value(got, wanted, kind):

                if errors < 5:
                    print(
                        f"Mismatch {key}: "
                        f"expected={wanted}, actual={got}"
                    )

                errors += 1

    print(f"{job}: Expected rows = {len(expected)}")
    print(f"{job}: Actual rows   = {len(actual)}")
    print(f"{job}: Errors        = {errors}")

    passed = errors == 0

    print(f"{job}: {'PASS' if passed else 'FAIL'}")

    return passed, actual


def check_consistency(results):

    totals = {}

    for job in ("J1", "J2", "J4"):

        if job in results:
            totals[job] = sum(
                Decimal(values[0])
                for values in results[job].values()
            )

    passed = True

    for left, right in combinations(totals, 2):

        difference = abs(
            totals[left] - totals[right]
        )

        # Account for accumulation of six-decimal rounding.
        rounding_bound = (
            len(results[left]) + len(results[right])
        ) * Decimal("0.0000005")

        tolerance = max(
            ENERGY_TOLERANCE,
            rounding_bound + Decimal("0.00001")
        )

        match = difference <= tolerance

        print(
            f"{left} vs {right}: "
            f"difference={difference} kWh, "
            f"tolerance={tolerance} kWh"
        )

        print(
            f"Consistency {left}/{right}: "
            f"{'PASS' if match else 'FAIL'}"
        )

        passed = passed and match

    return passed


def main():

    parser = argparse.ArgumentParser(
        description="Validate Energy Big Data results"
    )

    parser.add_argument("--input", required=True)
    parser.add_argument("--results", required=True)

    parser.add_argument(
        "--year",
        type=int,
        choices=range(2011, 2015),
        required=True
    )

    parser.add_argument(
        "--jobs",
        nargs="+",
        choices=CONFIG.keys(),
        default=list(CONFIG.keys())
    )

    args = parser.parse_args()

    print("Calculating independent expected results...")

    expected = calculate_expected(
        args.input,
        args.year
    )

    folder = Path(args.results)

    results = {}
    passed = True

    for job in args.jobs:

        print(f"\n--- {job} ---")

        try:
            result, records = validate_job(
                job,
                folder,
                expected[job]
            )

            if result:
                results[job] = records

            passed = passed and result

        except (
            OSError,
            ValueError,
            InvalidOperation
        ) as error:

            print(f"{job}: FAIL - {error}")
            passed = False

    print("\n--- Cross-job consistency ---")

    consistent = check_consistency(results)

    passed = passed and consistent

    print(
        "\nFINAL VALIDATION:",
        "PASS" if passed else "FAIL"
    )

    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
