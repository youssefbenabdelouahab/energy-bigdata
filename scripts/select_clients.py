import csv

METRICS = "data/metadata/selection_metrics.csv"
STATS = "data/metadata/client_statistics.csv"

OUTPUT = "data/metadata/selected_clients.csv"

# Selection requirements
MIN_INTERVALS = 105120
MIN_ACTIVITY = 90.0

# Read corrected activity metrics
with open(METRICS, newline="", encoding="utf-8") as f:
    metrics = {
        row["client"]: row
        for row in csv.DictReader(f)
    }

# Read consumption statistics
with open(STATS, newline="", encoding="utf-8") as f:
    stats = {
        row["client"]: row
        for row in csv.DictReader(f)
    }

# Identify eligible clients
eligible = []

for client, metric in metrics.items():
    if (
        int(metric["span_intervals"]) >= MIN_INTERVALS
        and float(metric["activity_rate_percent"]) >= MIN_ACTIVITY
    ):
        item = dict(stats[client])
        item["activity_rate_percent"] = metric["activity_rate_percent"]
        item["span_intervals"] = metric["span_intervals"]
        eligible.append(item)

# Sort by total energy
eligible.sort(
    key=lambda x: float(x["total_energy_kwh"])
)

# Divide the eligible population into three groups
n = len(eligible)
first = n // 3
second = 2 * n // 3

groups = {
    "LOW": eligible[:first],
    "MEDIUM": eligible[first:second],
    "HIGH": eligible[second:],
}

# Select evenly distributed positions within each group
quotas = {
    "LOW": 7,
    "MEDIUM": 7,
    "HIGH": 6,
}

selected = []

for group_name, group in groups.items():
    quota = quotas[group_name]

    for i in range(quota):
        index = int((i + 0.5) * len(group) / quota)
        client = dict(group[index])
        client["consumption_group"] = group_name
        selected.append(client)

# Save selection
fields = [
    "client",
    "consumption_group",
    "first_nonzero",
    "last_nonzero",
    "span_intervals",
    "activity_rate_percent",
    "nonzero_intervals",
    "median_nonzero_kw",
    "p99_nonzero_kw",
    "max_power_kw",
    "total_energy_kwh",
]

with open(OUTPUT, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(selected)

print("Eligible population:", len(eligible))
print("Selected clients:", len(selected))
print("\nSELECTION BY GROUP:")

for group_name in quotas:
    members = [
        c for c in selected
        if c["consumption_group"] == group_name
    ]

    print("\n", group_name, ":", len(members))

    for c in members:
        print(
            c["client"],
            "| Energy:", c["total_energy_kwh"], "kWh",
            "| Activity:", c["activity_rate_percent"] + "%"
        )

print("\nOutput:", OUTPUT)
