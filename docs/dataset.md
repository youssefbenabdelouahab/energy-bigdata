# Dataset Documentation

## 1. Dataset Information

- **Name:** ElectricityLoadDiagrams20112014
- **Source:** UCI Machine Learning Repository
- **Author:** Artur Trindade
- **Publication year:** 2015
- **DOI:** https://doi.org/10.24432/C58C86
- **License:** CC BY 4.0

## 2. Raw Dataset Structure

The original dataset is stored in `data/raw/LD2011_2014.txt`.

| Property | Value |
|---|---|
| File format | TXT (semicolon-separated) |
| File size | Approximately 678 MB |
| Total lines | 140,257 |
| Measurement records | 140,256 |
| Total columns | 371 |
| Timestamp columns | 1 |
| Client columns | 370 |
| Measurement frequency | Every 15 minutes |
| Measurement unit | kW |

## 3. Dataset Structure

The first column represents the timestamp.

The remaining 370 columns represent anonymous electricity consumption clients, identified by labels such as:

- MT_001
- MT_002
- MT_003
- ...
- MT_370

Each row represents a measurement interval.

## 4. Data Format

- Field separator: semicolon (`;`)
- Decimal separator: comma (`,`)
- Timestamp format: `YYYY-MM-DD HH:MM:SS`

Example:

`2011-01-01 00:15:00`

## 5. Energy Calculation

The original dataset contains power measurements in kilowatts (kW).

Since measurements are recorded every 15 minutes, energy consumption is calculated as:

**Energy (kWh) = Power (kW) × 0.25**

## 6. Initial Inspection

The following commands were executed:

```bash
ls -lh LD2011_2014.txt
head -n 5 LD2011_2014.txt
wc -l LD2011_2014.txt
head -n 1 LD2011_2014.txt | awk -F';' '{print NF}'
```

Results:

- The raw dataset was successfully downloaded and extracted.
- The file contains 140,257 lines, including the header.
- The file contains 371 columns.
- The dataset contains 370 client measurement series.

## 7. Data Preparation

The original dataset will remain unchanged in `data/raw/`.

Further processing will include:

1. Validating timestamps and measurement fields.
2. Converting decimal commas into numeric values.
3. Identifying clients with sufficient active measurement coverage.
4. Selecting the clients according to documented criteria.
5. Converting 15-minute power readings into energy consumption in kWh.
6. Preparing processed files for HDFS and MapReduce.

## 8. Important Considerations

Zero measurements must not automatically be treated as missing values. Some clients may have started contributing data after the beginning of the dataset.

Client selection criteria will therefore be established before selecting the final analysis population.

## 9. Structural Validation Results

The raw dataset was checked using Linux command-line tools.

| Validation | Result |
|---|---|
| First measurement timestamp | 2011-01-01 00:15:00 |
| Last measurement timestamp | 2015-01-01 00:00:00 |
| Incorrect column counts | 0 |
| Empty measurement fields | 0 |
| Expected columns per record | 371 |

All 140,256 measurement records passed the structural validation.

The dataset is ready for the profiling and preprocessing stage.

Note: A zero measurement is not automatically considered missing data.

## 10. Data Profiling and Quality Assessment

A Python profiling script, `scripts/profile_dataset.py`, was developed to analyze all 370 clients.

The profiling process calculated:
- Number of zero and nonzero measurements.
- First and last nonzero timestamps.
- Activity rate.
- Total energy consumption.
- Maximum recorded power.
- Number of invalid and negative measurements.

### Profiling Results

| Metric | Result |
|---|---:|
| Clients analyzed | 370 |
| Measurement records processed | 140,256 |
| Invalid values | 0 |
| Negative measurements | 0 |

No invalid or negative measurements were detected.

Zero measurements were preserved because they may represent genuine zero consumption or periods before a client became active.

The results were saved in:

`data/metadata/client_profile.csv`

## 11. Additional Client Statistical Analysis

The script `scripts/analyze_clients.py` generated additional statistics for all 370 clients.

The calculated indicators include:
- Median power consumption (kW).
- 99th percentile power consumption (kW).
- Maximum nonzero power (kW).
- Total energy consumption (kWh).

The results were saved in:

`data/metadata/client_statistics.csv`

Unusually high measurements were investigated rather than automatically removed, since they may represent genuine consumption peaks.

## 12. Client Selection Criteria

A subset of 20 clients was selected for the Big Data processing stage.

The eligibility criteria were:

1. At least 105,120 observation intervals, equivalent to three periods of 365 days with 15-minute measurements.
2. An activity rate of at least 90% within the observed active span.

The activity rate was calculated as:

Activity rate (%) = (Nonzero intervals / Active span intervals) × 100

The active span was calculated using record positions, including the first and last nonzero observations.

The script `scripts/calculate_selection_metrics.py` generated the selection metrics.

Results:

- Eligible clients: 313
- Original clients: 370

The metrics were saved in:

`data/metadata/selection_metrics.csv`

## 13. Stratified Selection of 20 Clients

The 313 eligible clients were sorted by total energy consumption and divided into three groups:

- LOW: lower consumption group.
- MEDIUM: middle consumption group.
- HIGH: higher consumption group.

A deterministic selection method was applied to distribute the 20 selected clients across these groups.

### Selected Clients

**LOW (7 clients):**

MT_366, MT_150, MT_020, MT_010, MT_083, MT_270, MT_306.

**MEDIUM (7 clients):**

MT_291, MT_230, MT_068, MT_300, MT_303, MT_265, MT_346.

**HIGH (6 clients):**

MT_295, MT_240, MT_299, MT_102, MT_314, MT_241.

### Selection Summary

| Group | Selected clients |
|---|---:|
| LOW | 7 |
| MEDIUM | 7 |
| HIGH | 6 |
| **Total** | **20** |

The selected client information was saved in:

`data/metadata/selected_clients.csv`

### Selection Validation

An independent validation script checked the selected clients.

| Validation | Result |
|---|---:|
| Total selected clients | 20 |
| Unique clients | 20 |
| Duplicate clients | 0 |
| LOW group | 7 |
| MEDIUM group | 7 |
| HIGH group | 6 |
| Clients violating eligibility criteria | 0 |

**Selection validation: PASS.**

## 14. Extraction of the Selected Dataset

The script `scripts/extract_selected_clients.py` extracted the 20 selected client columns from the original dataset.

The processed dataset was generated at:

`data/processed/selected_consumption.csv`

The extraction process:
- Retained the timestamp column.
- Extracted the 20 selected client columns.
- Converted decimal commas into decimal points.
- Preserved zero measurements.
- Left the original raw dataset unchanged.

### Processed Dataset Information

| Property | Result |
|---|---:|
| File size | Approximately 44 MB |
| Total lines | 140,257 |
| Measurement records | 140,256 |
| Total columns | 21 |
| Timestamp column | 1 |
| Selected client columns | 20 |

## 15. Final Processed Dataset Validation

A Python validation script checked the processed dataset.

The validation covered:
- Exact match between the output header and selected client IDs.
- Expected number of measurement records.
- Number of columns per record.
- Invalid or non-finite numerical values.
- Negative measurements.

### Final Validation Results

| Validation | Result |
|---|---:|
| Header matches selected clients | PASS |
| Measurement records | 140,256 |
| Expected measurement records | 140,256 |
| Incorrect column counts | 0 |
| Invalid or non-finite values | 0 |
| Negative measurements | 0 |

**Overall validation: PASS.**

The processed dataset is structurally and numerically valid and is ready for the HDFS storage and MapReduce stages.

## 16. Methodological Limitations

The 20 selected clients form a deterministic stratified analytical sample based on total energy consumption.

They are not a random statistically representative sample of all 370 clients.

Consequently, conclusions from the selected subset should be interpreted as results concerning these 20 clients rather than estimates representative of the entire dataset population.

## 17. HDFS Storage and Upload

After successful preprocessing and validation, the selected dataset
was uploaded to Hadoop Distributed File System (HDFS).

### Hadoop Services Verification

The following Hadoop services were confirmed running using `jps`:

- NameNode
- DataNode
- SecondaryNameNode
- ResourceManager
- NodeManager

### HDFS Directory Structure

The project directories were verified:

\`\`\`text
/projects/energy/
├── raw/
├── clean/
└── output/
\`\`\`

### Dataset Upload

The processed dataset was uploaded using:

\`\`\`bash
hdfs dfs -put data/processed/selected_consumption.csv /projects/energy/clean/
\`\`\`

HDFS destination:

`/projects/energy/clean/selected_consumption.csv`

### HDFS Upload Verification

The uploaded file was verified using HDFS commands.

| Property | Result |
|---|---:|
| File name | selected_consumption.csv |
| File size | 43.9 MB |
| Total lines | 140,257 |
| Measurement records | 140,256 |
| Total columns | 21 |
| Header | Correct |
| First records | Successfully read |

**HDFS upload status: SUCCESS.**

The processed dataset is now available in HDFS for subsequent MapReduce jobs.
