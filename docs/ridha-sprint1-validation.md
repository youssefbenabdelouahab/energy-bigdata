# Sprint 1 — HDFS Integration and Data Validation

**Contributor:** Ridha Abataoui  
**Date:** 14 December 2026

## 1. Objective

Validate the HDFS ingestion script, verify dataset integrity
and document the project architecture.

## 2. Execution environment

| Component | Version |
|---|---|
| Ubuntu | 22.04.5 LTS |
| Virtualization | VirtualBox |
| Hadoop | 3.4.2 |
| OpenJDK | 11.0.33.1 |
| Maven | 3.6.3 |
| Python | 3.10.12 |
| HDFS replication | 1 |

## 3. HDFS loading script

The existing loading script was tested without modification.

```bash
bash -n scripts/load_hdfs.sh
bash scripts/load_hdfs.sh
```

The script successfully created the required HDFS
directories and uploaded both datasets.

| Dataset | Size in bytes |
|---|---:|
| LD2011_2014.txt | 710998915 |
| consumption_long.csv | 124015259 |

## 4. Dataset validation

| Metric | Result |
|---|---:|
| Local CSV lines | 2,805,121 |
| HDFS CSV lines | 2,805,121 |
| Data records excluding header | 2,805,120 |
| Unique clients | 20 |
| Invalid records detected | 0 |
| First timestamp | 2011-01-01 00:00:00 |
| Last timestamp | 2014-12-31 23:45:00 |

The validated CSV schema is:

```text
timestamp,client,energy_kwh
```

## 5. Data integrity

SHA-256 checksums were calculated for both the local
and HDFS versions of consumption_long.csv.

Both returned the same digest:

```text
8d8b6d4ee7ac2e8ddb7ced8a6cf4c03f45c2c169e74a6238f6a67875ec15ffdc
```

The matching checksums confirm that the transfer
preserved the cleaned dataset.

## 6. HDFS architecture

| Directory | Purpose |
|---|---|
| /projects/energy/raw | Original dataset |
| /projects/energy/clean | Prepared dataset |
| /projects/energy/output | Future MapReduce results |
| /projects/energy/platform-test | WordCount validation |

## 7. Global architecture

![Hadoop architecture](architecture.png)

The architecture combines Python preprocessing,
HDFS distributed storage, YARN resource management
and Java MapReduce processing.

The energy analysis jobs and application represent
the planned processing stages for subsequent sprints.

## 8. Evidence

All validation outputs and screenshots are stored in:

[evidence/rida/sprint1/](evidence/rida/sprint1/)

## 9. Limitations

- Approximately 1.3 GB of disk space remained after ingestion.
- Storage expansion is recommended before large processing jobs.
- The prepared dataset covers 2011–2014, while the initial
  project plan focused on 2014. The analysis period requires
  team confirmation before Sprint 2.
- Custom MapReduce runtime compatibility remains to be tested.

## 10. Conclusion

The Sprint 1 ingestion and row-count acceptance criteria
were satisfied. Both datasets were uploaded successfully,
and the cleaned dataset passed the performed structural,
content and integrity checks.
