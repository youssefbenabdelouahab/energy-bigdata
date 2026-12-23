# Product Backlog — Energy Big Data

## Sprint 0 (Setup & Cadrage)
- **Setup Hadoop / HDFS** (environnement pseudo-distribué) — `Done`
- **Organisation Agile** (création du Product Backlog & répartition des rôles) — `Done`

## Sprint 1 (Données, Test & Contrat d'interface)
- **US1:** Clean data (Youssef) — `Done`
- **US2:** HDFS load (Youssef) — `Done`
- **US3:** Test file (`sample_test.csv`), result formats (`docs/result_formats.md`), sample results & CLI skeleton (`app.py`) (Aya) — `Done`

## Sprint 2 (Jobs MapReduce)
- **US4:** MapReduce Job J1 — Daily consumption (Youssef) — `In Progress`
- **US5:** MapReduce Job J2 — Hourly peaks (Rida) — `In Progress`
- **US6:** MapReduce Job J3 — Top 10 sites (Youssef) — `In Progress`
- **US7:** MapReduce Job J4 — Monthly trend (Rida) — `In Progress`
- **US8:** MapReduce Job J5 — Max peak per site (Aya) — `Done` (HDFS output: `data/results/j5_peak.csv`)
- **US9:** YARN run & validation (Rida) — `In Progress`

## Sprint 3 (Intégration & Finalisation)
- **US10:** CLI v2 (`app.py` connected to `data/results/` + site search) (Aya) — `Done`
- **US11:** Final integration (J1–J5), Report & Demo (All) — `In Progress`
