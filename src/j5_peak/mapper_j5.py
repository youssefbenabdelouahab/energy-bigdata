#!/usr/bin/env python3
import sys
from datetime import datetime

for line in sys.stdin:
    line = line.strip()
    if not line:
        continue

    parts = line.split(",")

    # Header
    if parts[0].lower() == "timestamp":
        sys.stderr.write("reporter:counter:DataQuality,HEADER_ROWS,1\n")
        continue

    # Nombre de colonnes ghalat
    if len(parts) != 3:
        sys.stderr.write("reporter:counter:DataQuality,MALFORMED_ROWS,1\n")
        continue

    timestamp, site, val_str = parts[0].strip(), parts[1].strip(), parts[2].strip()

    # Vérifier date
    try:
        datetime.strptime(timestamp, "%Y-%m-%d %H:%M:%S")
    except ValueError:
        sys.stderr.write("reporter:counter:DataQuality,MALFORMED_ROWS,1\n")
        continue

    # Vérifier consumption_kwh
    if not val_str:
        sys.stderr.write("reporter:counter:DataQuality,INVALID_MEASUREMENTS,1\n")
        continue

    try:
        val = float(val_str)
    except ValueError:
        sys.stderr.write("reporter:counter:DataQuality,INVALID_MEASUREMENTS,1\n")
        continue

    if val < 0:
        sys.stderr.write("reporter:counter:DataQuality,INVALID_MEASUREMENTS,1\n")
        continue

    print(f"{site}\t{val},{timestamp}")
