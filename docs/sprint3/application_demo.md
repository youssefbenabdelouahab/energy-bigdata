# Guide de Démonstration — Application CLI (Sprint 3)

## 1. Prérequis
- Python 3 installé
- Hadoop / HDFS configuré
- Fichiers de résultats générés dans `data/results/`

## 2. Preuve d'exécution YARN — Job J5 (Java MapReduce)
- **Application ID** : `application_1798053139837_0001`
- **Application Name** : `J5 Max Peak Per Site`
- **Type** : `MAPREDUCE`
- **State / Final-State** : `FINISHED` / `SUCCEEDED` (`100%`)
- **Resource Allocation** : `221200 MB-seconds`, `133 vcore-seconds`
- **Map input records** : `2 805 121` (2 805 120 lignes + 1 header)
- **Reduce output records** : `20` (un pic maximal par site)
- **Fichier résultat local** : `data/results/j5_peak_java.csv`

## 3. Lancement de l'application CLI
```bash
cd ~/energy-bigdata
python3 app.py
```

## 4. Choix du menu et fichiers sources
1. **Top 10 sites (J3)** : lit `data/results/j3_top10.csv`
2. **Profil horaire (J2)** : lit `data/results/j2_hourly.csv`
3. **Tendance mensuelle (J4)** : lit `data/results/j4_monthly.csv`
4. **Pic maximal par site (J5)** : lit `data/results/j5_peak_java.csv`
5. **Recherche par site** : affiche le résumé d'un site (ex. `MT_366`)

## 5. Tests et gestion des erreurs
- Si un fichier dans `data/results/` est absent ou vide, l'application affiche un message clair sans planter.
- Les lignes malformées sont ignorées proprement lors de la lecture.
