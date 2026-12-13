import csv
import os

RAW = "data/raw/LD2011_2014.txt"
SELECTION = "data/metadata/selected_clients.csv"
OUTPUT = "data/processed/selected_consumption.csv"

# Read selected client IDs
with open(SELECTION, newline="", encoding="utf-8") as f:
    selected = [
        row["client"]
        for row in csv.DictReader(f)
    ]

# Read raw dataset and identify columns
with open(RAW, newline="", encoding="utf-8") as source:
    reader = csv.reader(source, delimiter=";")

    raw_header = next(reader)
    raw_header = [column.strip('"') for column in raw_header]

    indexes = {
        client: raw_header.index(client)
        for client in selected
    }

    timestamp_index = 0

    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)

    with open(OUTPUT, "w", newline="", encoding="utf-8") as destination:
        writer = csv.writer(destination)

        output_header = ["timestamp"] + selected
        writer.writerow(output_header)

        count = 0

        for row in reader:
            timestamp = row[timestamp_index].strip('"')

            measurements = [
                row[indexes[client]].replace(",", ".")
                for client in selected
            ]

            writer.writerow([timestamp] + measurements)
            count += 1

            if count % 20000 == 0:
                print("Processed:", count, "records")

print("\nExtraction completed.")
print("Selected clients:", len(selected))
print("Measurement records:", count)
print("Total columns:", len(selected) + 1)
print("Output:", OUTPUT)
