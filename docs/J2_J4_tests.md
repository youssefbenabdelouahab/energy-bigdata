
# Sprint 2 — Validation des jobs J2 et J4

## 1. Informations générales

- Projet : Energy Big Data
- Responsable : Ridha Abataoui
- Sprint : 2
- Rôle Scrum : Product Owner et Developer
- Date des tests : 24 décembre 2026
- Branche : feature/ridha-sprint2-j2-j4

## 2. Objectifs

- J2 : calculer la consommation totale et moyenne par heure.
- J4 : calculer la consommation mensuelle totale par site.
- Valider les résultats sur un petit dataset de test.
- Vérifier les compteurs Hadoop.
- Fournir les résultats attendus de J5 à Aya.
- Vérifier la cohérence énergétique entre J2 et J4.

## 3. Environnement technique

- Ubuntu 22.04.5 LTS
- Java 11
- Hadoop 3.4.2
- Maven 3.6.3
- Dépendances Hadoop Maven : 3.4.3
- Mode d'exécution : MapReduce local

La compilation Maven et les deux exécutions locales ont
réussi. Les tests distribués sur YARN seront réalisés
pendant le Sprint 3.

## 4. Dataset de test

Fichier : data/test/sample_test.csv

Format : timestamp,site,consumption_kwh

Le dataset contient :

| Type de ligne | Nombre |
|---|---:|
| En-tête | 1 |
| Mesures valides | 16 |
| Lignes mal formées | 3 |
| Mesures invalides | 3 |
| Total | 23 |

La classe EnergyRecord assure une validation commune
aux jobs J2 et J4.

Elle reconnaît également l'en-tête du dataset réel :
timestamp,client,energy_kwh.

Les valeurs sont déjà exprimées en kWh. Aucune
conversion supplémentaire n'est nécessaire.

## 5. Validation du job J2

### 5.1. Fonctionnement

Le Mapper extrait l'heure de la mesure et produit :

- Clé : HH
- Valeur : (energy_kwh, 1)

Le Combiner additionne les sommes et les compteurs
partiels sans calculer de moyenne.

Le Reducer calcule :

- Total = somme des consommations
- Moyenne = total / nombre de mesures

### 5.2. Calculs manuels

Heure 00 :

- MT_366 : 1 + 3 + 2 + 6 + 2 = 14 kWh
- MT_150 : 2.5 + 1.5 + 5 + 4 + 4 = 17 kWh
- MT_020 : 0.5 + 0.5 = 1 kWh
- Total : 14 + 17 + 1 = 32 kWh
- Nombre de mesures : 12
- Moyenne : 32 / 12 = 2.666667 kWh

Heure 01 :

- Total : 4 + 1 = 5 kWh
- Nombre de mesures : 2
- Moyenne : 5 / 2 = 2.500000 kWh

Heure 02 :

- Total : 0 + 3 = 3 kWh
- Nombre de mesures : 2
- Moyenne : 3 / 2 = 1.500000 kWh

### 5.3. Résultats attendus et obtenus

| Heure | Total attendu | Total obtenu | Moyenne | Count |
|---|---:|---:|---:|---:|
| 00 | 32 | 32 | 2.666667 | 12 |
| 01 | 5 | 5 | 2.500000 | 2 |
| 02 | 3 | 3 | 1.500000 | 2 |

La comparaison avec diff ne montre aucune différence.

Statut : PASS.

## 6. Validation du job J4

### 6.1. Fonctionnement

Le Mapper extrait le site et le mois.

- Clé : site,YYYY-MM
- Valeur : energy_kwh

Le Reducer additionne toutes les consommations
appartenant au même site et au même mois.

### 6.2. Calculs manuels

- MT_020,2014-01 : 0.5 + 0.5 + 3 = 4 kWh
- MT_150,2014-01 : 2.5 + 1.5 + 5 + 1 + 0 = 10 kWh
- MT_150,2014-02 : 4 + 4 = 8 kWh
- MT_366,2014-01 : 1 + 3 + 2 + 4 = 10 kWh
- MT_366,2014-02 : 6 + 2 = 8 kWh

### 6.3. Résultats attendus et obtenus

| Site | Mois | Attendu | Obtenu | Statut |
|---|---|---:|---:|---|
| MT_020 | 2014-01 | 4 | 4 | PASS |
| MT_150 | 2014-01 | 10 | 10 | PASS |
| MT_150 | 2014-02 | 8 | 8 | PASS |
| MT_366 | 2014-01 | 10 | 10 | PASS |
| MT_366 | 2014-02 | 8 | 8 | PASS |

La comparaison avec diff ne montre aucune différence.

Statut : PASS.

## 7. Compteurs Hadoop

| Compteur | J2 | J4 |
|---|---:|---:|
| Map input records | 23 | 23 |
| Map output records | 16 | 16 |
| HEADER_ROWS | 1 | 1 |
| MALFORMED_ROWS | 3 | 3 |
| INVALID_MEASUREMENTS | 3 | 3 |
| VALID_MEASUREMENTS | 16 | 16 |
| Reduce output records | 3 | 5 |
| Exit code | 0 | 0 |

Les lignes invalides sont correctement rejetées.

Les dates incorrectes et nombres de colonnes incorrects
sont classés comme MALFORMED_ROWS.

Les énergies manquantes, non numériques ou négatives
sont classées comme INVALID_MEASUREMENTS.

La valeur zéro est acceptée.

Cette classification doit être harmonisée avec
les autres jobs de l'équipe.

## 8. Cohérence énergétique entre J2 et J4

Total J2 : 32 + 5 + 3 = 40 kWh

Total J4 : 4 + 10 + 8 + 10 + 8 = 40 kWh

Résultats observés :

- J2 : 40.000000 kWh
- J4 : 40.000000 kWh
- Différence : 0.000000 kWh

Statut : PASS.

Ce contrôle confirme la conservation du total
énergétique sur le dataset de test. Il ne valide
pas encore les résultats du dataset complet.

## 9. Résultats attendus de J5

Calcul manuel des maximums par site :

| Site | Maximum (kWh) | Horodatage |
|---|---:|---|
| MT_020 | 3 | 2014-01-01 02:30:00 |
| MT_150 | 5 | 2014-01-01 00:30:00 |
| MT_366 | 6 | 2014-02-01 00:00:00 |

Fichier de référence :

data/test/expected/j5_expected.csv

Ces résultats sont destinés à Aya pour la validation
de son job J5. Aucune exécution de J5 n'est attestée
par les présents tests.

## 10. Preuves et fichiers

### Code source

- EnergyRecord.java
- J2HourlyConsumption.java
- J4MonthlyConsumption.java

### Résultats attendus

- data/test/expected/j2_expected.csv
- data/test/expected/j4_expected.csv
- data/test/expected/j5_expected.csv

### Résultats réels et logs

Dossier : docs/evidence/rida/sprint2/

- j2_actual.csv
- j4_actual.csv
- j2_local_execution.log
- j4_local_execution.log
- Captures du code source
- Captures des exécutions
- Captures des compteurs
- Captures des comparaisons

## 11. Anomalies et coordination

L'ancien exemple data/sample_results/j2_hourly.csv
ne correspond pas au dataset de test actuel.

Le total de cet exemple est de 28.5 kWh, contre
40 kWh dans les résultats validés.

Les nouveaux résultats attendus sont enregistrés
séparément sans modifier les fichiers d'Aya.

L'équipe doit confirmer le format de l'en-tête CSV,
la classification commune des erreurs et la mise
à jour des anciens exemples J2.

## 12. Conclusion

Les jobs J2 et J4 ont été implémentés et compilés.

Les résultats obtenus correspondent exactement
aux calculs manuels.

La validation locale de J2 et J4 est réussie,
ainsi que leur contrôle de cohérence énergétique.

Les prochaines étapes sont la revue du code,
l'intégration des contributions de l'équipe,
l'exécution sur YARN et la validation des
résultats sur le dataset complet.
