import csv
import math
from datetime import datetime, timedelta
from collections import Counter

INPUT = "data/processed/selected_consumption.csv"
OUTPUT = "data/processed/consumption_long.csv"

valid_rows = 0
rejected_rows = 0
daily_counts = Counter()

with open(INPUT, newline="", encoding="utf-8") as source, \
     open(OUTPUT, "w", newline="", encoding="utf-8") as destination:

    reader = csv.reader(source)
    writer = csv.writer(destination)

    header = next(reader)
    clients = header[1:]

    writer.writerow(["timestamp", "client", "energy_kwh"])

    for line_number, row in enumerate(reader, start=2):
        try:
            if len(row) != len(header):
                raise ValueError("Incorrect number of columns")

            original_time = datetime.strptime(
                row[0].strip(), "%Y-%m-%d %H:%M:%S"
            )
            timestamp = original_time - timedelta(minutes=15)

            measurements = []

            for value in row[1:]:
                power_kw = float(value.replace(",", "."))

                if not math.isfinite(power_kw) or power_kw < 0:
                    raise ValueError("Invalid measurement")

                energy_kwh = power_kw * 0.25
                measurements.append(energy_kwh)

            formatted_time = timestamp.strftime("%Y-%m-%d %H:%M:%S")

            for client, energy in zip(clients, measurements):
                writer.writerow([formatted_time, client, energy])

            daily_counts[timestamp.date()] += 1
            valid_rows += 1

        except (ValueError, TypeError, OverflowError):
            rejected_rows += 1

print("Preparation completed.")
print("Valid input records:", valid_rows)
print("Rejected input records:", rejected_rows)
print("Selected clients:", len(clients))
print("Output records:", valid_rows * len(clients))
print("Output file:", OUTPUT)

abnormal_days = {
    str(day): count
    for day, count in daily_counts.items()
    if count != 96
}

print("Days with other than 96 intervals:", len(abnormal_days))

for day, count in list(abnormal_days.items())[:20]:
    print(day, ":", count, "intervals")
