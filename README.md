# Energy Big Data (Hadoop / MapReduce)

Projet d'analyse de la consommation énergétique à grande échelle (Sujet 9 : Énergie) avec **Hadoop**, **HDFS**, **MapReduce (Python Streaming)** et une interface **CLI Python**.

## Structure du projet
- `data/test/sample_test.csv` : jeu de données de validation (avec cas valides et erreurs injectées).
- `data/sample_results/` : résultats simulés (J1–J5) pour tests hors-ligne.
- `data/results/` : résultats réels extraits depuis HDFS (ex. `j5_peak.csv`).
- `docs/backlog.md` : Product Backlog Agile (Sprint 0 → Sprint 3).
- `docs/result_formats.md` : contrat d'interface des sorties MapReduce (J1 → J5).
- `src/j5_peak/` : Mapper et Reducer du Job J5 (Pic maximal par site et horodatage).
- `app.py` : interface CLI interactive (lecture des résultats réels avec fallback sur `sample_results/` et recherche par site).

## Prérequis & Démarrage rapide de Hadoop
- Ubuntu (VirtualBox) avec Hadoop (mode pseudo-distribué) et HDFS configurés
- Python 3 et Git

```bash
start-dfs.sh
start-yarn.sh
jps
```

## Exécution du Job J5 (Hadoop Streaming)
```bash
STREAMING_JAR=$(find $HADOOP_HOME -name "hadoop-streaming-*.jar" | head -n 1)
hadoop jar $STREAMING_JAR -files src/j5_peak/mapper_j5.py,src/j5_peak/reducer_j5.py -mapper "python3 mapper_j5.py" -reducer "python3 reducer_j5.py" -input /projects/energy/clean/consumption_long.csv -output /projects/energy/output/j5
```

## Lancer l'interface CLI
```bash
python3 app.py
```

## Équipe
- **Youssef** : Data cleaning, HDFS load, Jobs J1 & J3.
- **Rida** : YARN run, Jobs J2 & J4.
- **Aya** : Product Owner (Backlog), tests & formats de sortie, Job J5, CLI (`app.py`).
