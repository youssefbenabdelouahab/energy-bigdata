
import csv
import os
from collections import defaultdict

INPUT_FILE = "data/raw/LD2011_2014.txt"
OUTPUT_FILE = "data/metadata/client_profile.csv"

stats = defaultdict(lambda: {
    "nonzero": 0,
    "zero": 0,
    "first_nonzero": None,
    "last_nonzero": None,
    "total_kwh": 0.0,
    "max_power_kw": 0.0,
    "negative": 0,
})

total_rows = 0
invalid_values = 0

print("Starting dataset profiling...")

with open(INPUT_FILE, "r", newline="", encoding="utf-8") as file:
    reader = csv.reader(file, delimiter=";", quotechar='"')

    header = next(reader)
    clients = header[1:]

    for row in reader:
        total_rows += 1
        timestamp = row[0]

        for index, client in enumerate(clients, start=1):
            try:
                power = float(row[index].replace(",", "."))
            except (ValueError, IndexError):
                invalid_values += 1
                continue

            client_stats = stats[client]

            if power == 0:
                client_stats["zero"] += 1
            else:
                client_stats["nonzero"] += 1

                if client_stats["first_nonzero"] is None:
                    client_stats["first_nonzero"] = timestamp

                client_stats["last_nonzero"] = timestamp

            if power < 0:
                client_stats["negative"] += 1

            client_stats["total_kwh"] += power * 0.25

            if power > client_stats["max_power_kw"]:
                client_stats["max_power_kw"] = power

        if total_rows % 20000 == 0:
            print(f"Processed {total_rows} records...")

os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)

with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as file:
    fields = [
        "client",
        "zero_intervals",
        "nonzero_intervals",
        "first_nonzero",
        "last_nonzero",
        "active_span_intervals",
        "activity_rate_percent",
        "total_energy_kwh",
        "max_power_kw",
        "negative_intervals",
    ]

    writer = csv.DictWriter(file, fieldnames=fields)
    writer.writeheader()

    for client in clients:
        s = stats[client]

        if s["first_nonzero"] and s["last_nonzero"]:
            from datetime import datetime

            first = datetime.strptime(
                s["first_nonzero"], '%Y-%m-%d %H:%M:%S'
            )
            last = datetime.strptime(
                s["last_nonzero"], '%Y-%m-%d %H:%M:%S'
            )

            span = int((last - first).total_seconds() / 900) + 1
            rate = (s["nonzero"] / span * 100) if span else 0
        else:
            span = 0
            rate = 0

        writer.writerow({
            "client": client,
            "zero_intervals": s["zero"],
            "nonzero_intervals": s["nonzero"],
            "first_nonzero": s["first_nonzero"],
            "last_nonzero": s["last_nonzero"],
            "active_span_intervals": span,
            "activity_rate_percent": round(rate, 2),
            "total_energy_kwh": round(s["total_kwh"], 3),
            "max_power_kw": round(s["max_power_kw"], 3),
            "negative_intervals": s["negative"],
        })

print("\nProfiling completed.")
print(f"Measurement records: {total_rows}")
print(f"Clients analyzed: {len(clients)}")
print(f"Invalid values: {invalid_values}")
print(f"Output: {OUTPUT_FILE}")
