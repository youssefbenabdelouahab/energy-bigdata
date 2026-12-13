import csv

RAW = "data/raw/LD2011_2014.txt"
PROFILE = "data/metadata/client_profile.csv"
OUTPUT = "data/metadata/selection_metrics.csv"

# Read client names from the existing profile
with open(PROFILE, newline="", encoding="utf-8") as f:
    profiles = list(csv.DictReader(f))

clients = [row["client"] for row in profiles]

stats = {
    client: {
        "first_index": None,
        "last_index": None,
        "nonzero": 0,
    }
    for client in clients
}

# Scan original dataset and track actual record positions
with open(RAW, newline="", encoding="utf-8") as f:
    reader = csv.reader(f, delimiter=";")
    header = [x.strip('"') for x in next(reader)]

    indexes = {
        client: header.index(client)
        for client in clients
    }

    for row_index, row in enumerate(reader):
        for client, column in indexes.items():
            value = float(row[column].replace(",", "."))

            if value != 0:
                item = stats[client]

                if item["first_index"] is None:
                    item["first_index"] = row_index

                item["last_index"] = row_index
                item["nonzero"] += 1

fields = [
    "client",
    "first_index",
    "last_index",
    "span_intervals",
    "nonzero_intervals",
    "activity_rate_percent",
    "first_nonzero",
    "last_nonzero",
]

# Preserve timestamps from the existing profile
profile_by_client = {
    row["client"]: row for row in profiles
}

with open(OUTPUT, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()

    for client in clients:
        item = stats[client]
        profile = profile_by_client[client]

        if item["first_index"] is None:
            continue

        span = item["last_index"] - item["first_index"] + 1
        activity = item["nonzero"] / span * 100

        writer.writerow({
            "client": client,
            "first_index": item["first_index"],
            "last_index": item["last_index"],
            "span_intervals": span,
            "nonzero_intervals": item["nonzero"],
            "activity_rate_percent": round(activity, 4),
            "first_nonzero": profile["first_nonzero"],
            "last_nonzero": profile["last_nonzero"],
        })

print("Corrected selection metrics generated.")
print("Output:", OUTPUT)
print("Clients analyzed:", len(clients))
