# Energy Big Data — Sprint 0 and Sprint 1 Report

## 1. Sprint 0 — Project Framing

### Dataset
- Dataset: ElectricityLoadDiagrams20112014
- Repository: UCI Machine Learning Repository
- Author: Artur Trindade (2015)
- DOI: https://doi.org/10.24432/C58C86
- License: CC BY 4.0
- Location: Portugal
- Period: 2011–2014
- Original measurements: 370 clients
- Frequency: 15 minutes
- Original format: semicolon-separated wide CSV
- Original measurement unit: kW
- Decimal separator: comma

### Client selection
Twenty clients were selected using a deterministic,
stratified selection method.

The selection contains:
- 7 LOW consumption clients
- 7 MEDIUM consumption clients
- 6 HIGH consumption clients

The selection was based on client activity and total
consumption. The selected client IDs are stored in:

`data/metadata/selected_clients.csv`

### Documentation
The dataset structure, metadata, selection criteria,
preprocessing assumptions, and source information are
documented in `docs/dataset.md`.

### Hadoop installation
Apache Hadoop 3.4.3 was installed and configured.

The environment uses:
- Java OpenJDK 11
- HDFS
- YARN
- Localhost SSH access

Installation and configuration details are documented
in `docs/installation.md`.

## 2. Sprint 1 — Data Preparation and HDFS

### Preparation script

The script `scripts/prepare.py` transforms the selected
wide-format CSV into a long-format CSV.

Input:
`data/processed/selected_consumption.csv`

Output:
`data/processed/consumption_long.csv`

Output columns:
- timestamp
- client
- energy_kwh

### Transformations
1. Read the selected clients from the wide-format file.
2. Validate the number of columns in each input row.
3. Parse timestamps using the expected date format.
4. Convert decimal commas to decimal points.
5. Reject invalid, negative, or non-finite measurements.
6. Convert power from kW to energy in kWh:

   energy_kwh = power_kw * 0.25

7. Shift each timestamp backward by 15 minutes,
   as required by the project specification.
8. Write one output record per client and timestamp.

### Preparation results

| Metric | Result |
|---|---:|
| Input measurement records | 140,256 |
| Selected clients | 20 |
| Valid input records | 140,256 |
| Rejected input records | 0 |
| Output data records | 2,805,120 |
| Output columns | 3 |
| Total output lines including header | 2,805,121 |

The output file is approximately 119 MB locally.

### Timestamp and DST inspection

The original timestamps begin at
2011-01-01 00:15:00.

The prepared timestamps begin at
2011-01-01 00:00:00 after the 15-minute shift.

The final prepared timestamp is
2014-12-31 23:45:00.

March and October clock-change dates were inspected
for 2011, 2012, 2013, and 2014.

The selected data contains 96 timestamps per day
in the daily-count check. Zero measurements were
observed during some March and October 01:00–01:45
intervals. These zero values were preserved.

Zero values were not automatically classified as
missing data or as definitive DST indicators.

The 15-minute timestamp shift follows the project
specification. The source timestamp convention should
be treated as an explicit preprocessing assumption.


## 3. HDFS Structure

The following HDFS directories were created:

```text
/projects/energy/
├── raw/
├── clean/
└── output/
```

Uploaded files:

| HDFS path | Size in bytes |
|---|---:|
| raw/LD2011_2014.txt | 710998915 |
| clean/selected_consumption.csv | 45993870 |
| clean/consumption_long.csv | 124015259 |

## 4. HDFS Loading Script

The script `scripts/load_hdfs.sh` creates the HDFS directories, uploads the original and prepared datasets, and lists the uploaded files. Its Bash syntax check and execution completed successfully.

## 5. Sprint 0 and Sprint 1 Deliverables

| Deliverable | Status |
|---|---|
| Dataset study and 20-client selection | Completed |
| Data dictionary and source/license | Documented |
| Hadoop installation | Completed |
| Python preparation script | Implemented and executed |
| Wide-to-long transformation | Completed |
| Decimal and kW-to-kWh conversion | Completed |
| Invalid-row validation | Completed |
| 15-minute timestamp shift | Implemented |
| March/October clock-change inspection | Performed |
| HDFS directory structure | Created |
| HDFS loading script and uploads | Completed |

## 6. Conclusion

Sprint 0 and Sprint 1 deliverables have been implemented. The selected dataset was prepared, validated, and uploaded to HDFS. This report covers Sprint 0 and Sprint 1 only.
