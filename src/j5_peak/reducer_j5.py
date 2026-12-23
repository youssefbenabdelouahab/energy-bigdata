#!/usr/bin/env python3
import sys

current_site = None
max_val = None
peak_ts = None

for line in sys.stdin:
    line = line.strip()
    if not line:
        continue

    site, rest = line.split("\t", 1)
    val_str, timestamp = rest.split(",", 1)
    val = float(val_str)

    if current_site == site:
        if val > max_val:
            max_val = val
            peak_ts = timestamp
    else:
        if current_site is not None:
            print(f"{current_site},{max_val:.6f},{peak_ts}")
        current_site = site
        max_val = val
        peak_ts = timestamp

if current_site is not None:
    print(f"{current_site},{max_val:.6f},{peak_ts}")
