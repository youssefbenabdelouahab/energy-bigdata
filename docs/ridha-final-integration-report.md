# Energy Big Data - Rapport d'intégration finale

## 1. Informations générales

- Responsable de l'intégration : Ridha
- Équipe : Youssef, Aya et Ridha
- Date : 24 décembre 2026
- Branche : feature/ridha-final-integration
- Run ID : 20261224_160102
- Année sélectionnée : 2014

## 2. Travaux réalisés

- Intégration des contributions des trois membres.
- Fusion Git sans conflit.
- Adaptation du pipeline à la nouvelle structure de J5.
- Compilation des cinq jobs dans un JAR Maven commun.
- Adaptation et validation du test d'arrêt automatique.
- Exécution des cinq traitements MapReduce sur YARN.
- Export automatique des résultats CSV.
- Validation indépendante des résultats avec Python.

## 3. Dataset et environnement

- Hadoop 3.4.2 sur Ubuntu VirtualBox.
- HDFS et YARN opérationnels.
- Format du dataset : Long Format.
- Période : 2011-2014.
- Nombre de sites : 20.
- Taille du dataset : 118,3 Mo.
- Mesures valides : 2 805 120.
- Lignes invalides : 0.
- Empreintes SHA-256 locale et HDFS identiques.

## 4. Résultats des traitements

| Job | Résultats | Durée | Validation |
| --- | ---: | ---: | --- |
| J1 - Journalière | 29220 | 33 s | PASS |
| J2 - Horaire | 24 | 27 s | PASS |
| J3 - Top 10 annuel | 10 | 42 s | PASS |
| J4 - Mensuelle | 960 | 29 s | PASS |
| J5 - Pic maximal | 20 | 28 s | PASS |
| Total | 30234 | 159 s | PASS |

Les six applications YARN ont terminé avec succès.
J3 comprend deux jobs MapReduce successifs.

La durée cumulée des cinq traitements est de
2 minutes et 39 secondes, hors compilation,
export et validation.

## 5. Validation globale

- Résultats attendus : 30234.
- Résultats obtenus : 30234.
- Erreurs de validation : 0.
- Compilation Maven : PASS.
- Export CSV : PASS.
- Test d'arrêt automatique : PASS.
- Validation indépendante : PASS.

## 6. Cohérence énergétique

| Comparaison | Écart (kWh) | Tolérance | Statut |
| --- | ---: | ---: | --- |
| J1 / J2 | 0.000050 | 0.014632 | PASS |
| J1 / J4 | 0.000058 | 0.015100 | PASS |
| J2 / J4 | 0.000008 | 0.001000 | PASS |

## 7. Livrables

- scripts/run_jobs.sh
- scripts/test_run_jobs.sh
- scripts/export_results.py
- scripts/validate_results.py

Résultats :
data/results/runs/20261224_160102/

Logs :
docs/evidence/rida/sprint3/runs/20261224_160102/

Captures :
docs/evidence/rida/final-integration/

## 8. Preuves

### Exécution réussie

![Succès](evidence/rida/final-integration/all_jobs_success.png)

### Validation globale

![Validation](evidence/rida/final-integration/all_jobs_validation.png)

### Durées d'exécution

![Durées](evidence/rida/final-integration/all_jobs_execution_time.png)

### Résultats HDFS

![HDFS](evidence/rida/final-integration/all_jobs_hdfs_output.png)

### Export CSV

![Export](evidence/rida/final-integration/all_jobs_csv_export.png)

### Nombre de résultats

![Résultats](evidence/rida/final-integration/all_jobs_result_counts.png)

### Cohérence énergétique

![Cohérence](evidence/rida/final-integration/J1_J2_J4_consistency.png)

### Applications YARN

![YARN](evidence/rida/final-integration/all_jobs_yarn_ui.png)

## 9. Conclusion

L'intégration technique des cinq traitements MapReduce
a été réalisée avec succès.

Le pipeline traite automatiquement le dataset complet,
génère les résultats CSV et valide leur exactitude.

Les 30234 résultats ont été validés sans aucune erreur.

La partie traitement Big Data est terminée et validée.
La revue Git, l'application finale et la démonstration
collective restent à finaliser.
