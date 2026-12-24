from flask import Flask, render_template, request, abort
import csv
import os

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUNS_DIR = os.path.join(BASE_DIR, "results")


def get_results_dir():
    if not os.path.isdir(RUNS_DIR):
        abort(404, description="Results directory does not exist.")

    runs = sorted(
        [
            name for name in os.listdir(RUNS_DIR)
            if os.path.isdir(os.path.join(RUNS_DIR, name))
            and os.path.isfile(os.path.join(RUNS_DIR, name, "j1_daily.csv"))
        ],
        reverse=True
    )

    if not runs:
        abort(404, description="No exported results found.")

    return os.path.join(RUNS_DIR, runs[0])


def read_csv(filename, expected_columns):
    filepath = os.path.join(get_results_dir(), filename)

    if not os.path.isfile(filepath):
        abort(404, description=f"Result file not found: {filename}")

    rows = []

    with open(filepath, "r", newline="") as file:
        reader = csv.reader(file)

        for row in reader:
            if len(row) == expected_columns:
                rows.append(row)

    return rows


@app.route("/")
def home():
    jobs = [
        {"id": "J1", "name": "Daily Consumption",
         "description": "Analyze daily energy consumption for each client.",
         "icon": "📅", "url": "/j1"},

        {"id": "J2", "name": "Hourly Consumption",
         "description": "Analyze energy consumption across the 24 hours.",
         "icon": "🕒", "url": "/j2"},

        {"id": "J3", "name": "Annual Top 10",
         "description": "Identify the ten clients with the highest annual consumption.",
         "icon": "🏆", "url": "/j3"},

        {"id": "J4", "name": "Monthly Consumption",
         "description": "Analyze monthly energy consumption for each client.",
         "icon": "📊", "url": "/j4"},

        {"id": "J5", "name": "Maximum Peak",
         "description": "Find the maximum recorded consumption for each client.",
         "icon": "⚡", "url": "/j5"}
    ]

    return render_template("index.html", jobs=jobs)



@app.route("/j1")
def j1():
    raw_rows = read_csv("j1_daily.csv", 5)

    clients = sorted({row[0] for row in raw_rows})
    selected_client = request.args.get("client", "")

    rows = []

    for row in raw_rows:
        client, date, total, average, count = row

        if selected_client and selected_client != client:
            continue

        rows.append({
            "client": client,
            "date": date,
            "total": float(total),
            "average": float(average),
            "count": int(count)
        })

    rows.sort(key=lambda item: (item["date"], item["client"]))

    total_consumption = sum(row["total"] for row in rows)
    average_consumption = (
        total_consumption / len(rows) if rows else 0
    )

    # Convert dictionaries into lists for results.html
    results = [
        [
            row["client"],
            row["date"],
            f'{row["total"]:,.6f}',
            f'{row["average"]:,.6f}',
            row["count"]
        ]
        for row in rows
    ]

    return render_template(
        "results.html",
        job_id="J1",
        title="Daily Consumption",
        description="Daily energy consumption for each client.",
        columns=[
            "Client",
            "Date",
            "Total (kWh)",
            "Average (kWh)",
            "Measurements"
        ],
        rows=results,
        clients=clients,
        selected_client=selected_client,
        metrics=[
            ("Records", len(results)),
            ("Total consumption (kWh)", f"{total_consumption:,.6f}"),
            ("Average daily consumption (kWh)", f"{average_consumption:,.6f}")
        ]
    )


@app.route("/j2")
def j2():
    rows = read_csv("j2_hourly.csv", 4)

    results = [
        [row[0], f"{float(row[1]):,.6f}",
         f"{float(row[2]):,.6f}", row[3]]
        for row in rows
    ]

    return render_template(
        "results.html",
        job_id="J2",
        title="Hourly Consumption",
        description="Energy consumption across the 24 hours.",
        columns=["Hour", "Total (kWh)", "Average (kWh)", "Measurements"],
        rows=results,
        metrics=[("Hours analyzed", len(results))]
    )


@app.route("/j3")
def j3():
    year = request.args.get("year", "2014")

    if year not in {"2011", "2012", "2013", "2014"}:
        year = "2014"

    rows = read_csv(f"j3_top10_{year}.csv", 3)

    results = [
        [row[0], row[1], f"{float(row[2]):,.6f}"]
        for row in rows
    ]

    results.sort(key=lambda row: int(row[0]))

    return render_template(
        "results.html",
        job_id="J3",
        title=f"Annual Top 10 - {year}",
        description=f"Ten clients with the highest annual consumption in {year}.",
        columns=["Rank", "Client", "Annual consumption (kWh)"],
        rows=results,
        metrics=[("Year selected", year), ("Clients ranked", len(results))],
        selected_year=year
    )


@app.route("/j4")
def j4():
    raw_rows = read_csv("j4_monthly.csv", 3)

    clients = sorted({row[0] for row in raw_rows})
    selected_client = request.args.get("client", "")

    results = []

    for row in raw_rows:
        client, month, total = row

        if selected_client and selected_client != client:
            continue

        results.append([client, month, f"{float(total):,.6f}"])

    results.sort(key=lambda row: (row[1], row[0]))

    return render_template(
        "results.html",
        job_id="J4",
        title="Monthly Consumption",
        description="Monthly energy consumption for each client.",
        columns=["Client", "Month", "Total (kWh)"],
        rows=results,
        metrics=[("Records displayed", len(results))],
        clients=clients,
        selected_client=selected_client
    )


@app.route("/j5")
def j5():
    rows = read_csv("j5_peak_java.csv", 3)

    results = [
        [row[0], f"{float(row[1]):,.6f}", row[2]]
        for row in rows
    ]

    results.sort(
        key=lambda row: float(row[1].replace(",", "")),
        reverse=True
    )

    return render_template(
        "results.html",
        job_id="J5",
        title="Maximum Consumption Peak",
        description="Maximum recorded energy consumption and its timestamp for each client.",
        columns=["Client", "Maximum peak (kWh)", "Peak timestamp"],
        rows=results,
        metrics=[("Clients analyzed", len(results))]
    )


if __name__ == "__main__":
    app.run(debug=True)
