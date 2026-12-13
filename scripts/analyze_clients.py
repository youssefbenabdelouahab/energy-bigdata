import csv
import math

RAW = "data/raw/LD2011_2014.txt"
PROFILE = "data/metadata/client_profile.csv"
OUTPUT = "data/metadata/client_statistics.csv"

def percentile(data, p):
    ordered = sorted(data)
    pos = (len(ordered) - 1) * p
    lower = math.floor(pos)
    upper = math.ceil(pos)

    if lower == upper:
        return ordered[lower]

    return ordered[lower] + (
        ordered[upper] - ordered[lower]
    ) * (pos - lower)

# Read existing profile
with open(PROFILE, newline="", encoding="utf-8") as f:
    profiles = {
        row["client"]: row
        for row in csv.DictReader(f)
    }

# Initialize statistics
values = {}
for client in profiles:
    values[client] = []

# Read original dataset
with open(RAW, newline="", encoding="utf-8") as f:
    reader = csv.reader(f, delimiter=";")
    header = [x.strip('"') for x in next(reader)]

    indexes = {
        client: header.index(client)
        for client in profiles
    }

    for row in reader:
        for client, index in indexes.items():
            value = float(row[index].replace(",", "."))
            if value > 0:
                values[client].append(value)

# Generate statistics
fields = [
    "client",
    "first_nonzero",
    "last_nonzero",
    "nonzero_intervals",
    "activity_rate_percent",
    "median_nonzero_kw",
    "p99_nonzero_kw",
    "max_power_kw",
    "total_energy_kwh",
]

with open(OUTPUT, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()

    for client, data in values.items():
        profile = profiles[client]

        writer.writerow({
            "client": client,
            "first_nonzero": profile["first_nonzero"],
            "last_nonzero": profile["last_nonzero"],
            "nonzero_intervals": len(data),
            "activity_rate_percent": profile["activity_rate_percent"],
            "median_nonzero_kw": round(percentile(data, 0.50), 3) if data else 0,
            "p99_nonzero_kw": round(percentile(data, 0.99), 3) if data else 0,
            "max_power_kw": round(max(data), 3) if data else 0,
            "total_energy_kwh": profile["total_energy_kwh"],
        })

print("Client statistics generated:", OUTPUT)
print("Clients analyzed:", len(values))
