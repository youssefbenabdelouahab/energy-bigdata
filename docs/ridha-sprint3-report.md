
# Sprint 3 — Exécution YARN, automatisation et validation

## 1. Informations générales

- Projet : Energy Big Data
- Responsable : Ridha Abataoui
- Sprint : 3
- Date : 24 décembre 2026
- Rôle Scrum : Product Owner et Developer
- Branche : feature/ridha-sprint3-yarn

## 2. Objectifs du Sprint 3

- Exécuter J2 et J4 sur le dataset complet avec YARN.
- Vérifier les résultats et les compteurs Hadoop.
- Automatiser l'exécution des cinq jobs MapReduce.
- Exporter les résultats HDFS vers des fichiers CSV.
- Développer un mécanisme de validation indépendante.
- Collecter les preuves techniques nécessaires.
- Préparer l'intégration avec le travail de Youssef et Aya.

## 3. Préparation de l'environnement

### 3.1. Problème d'espace disque

Avant les traitements du Sprint 3, la machine virtuelle
disposait de seulement 1,5 Gio d'espace libre.

La partition racine était utilisée à 94 %.

La capacité du disque virtuel a été augmentée dans
VirtualBox. La partition /dev/sda3 a ensuite été
agrandie avec growpart et resize2fs.

| Indicateur | Avant | Après |
|---|---:|---:|
| Capacité Ubuntu | 24 Gio | 40 Gio |
| Espace disponible | 1,5 Gio | 17 Gio |
| Taux d'occupation | 94 % | 56 % |

Aucun formatage HDFS ni rechargement du dataset
n'a été nécessaire.

### 3.2. Services Hadoop

Les services suivants ont été démarrés et vérifiés :

- NameNode
- DataNode
- SecondaryNameNode
- ResourceManager
- NodeManager
- JobHistoryServer

HDFS fonctionne avec un DataNode actif.
YARN dispose d'un NodeManager en état RUNNING.
Le Safe Mode HDFS est désactivé.

Aucun bloc HDFS manquant ou corrompu n'a été signalé.

### 3.3. Configuration

- Java : 11
- Hadoop : 3.4.2
- Maven : 3.6.3
- fs.defaultFS : hdfs://localhost:9000
- mapreduce.framework.name : yarn

## 4. Intégrité du dataset

Chemin HDFS :

/projects/energy/clean/consumption_long.csv

Le fichier contient les consommations électriques
de 20 sites, de 2011 à 2014.

- Taille : 124 015 259 octets
- Mesures : 2 805 120
- Lignes avec en-tête : 2 805 121

L'empreinte SHA-256 calculée après l'agrandissement
du disque correspond à celle enregistrée au Sprint 1 :

8d8b6d4ee7ac2e8ddb7ced8a6cf4c03f45c2c169e74a6238f6a67875ec15ffdc

L'intégrité du contenu HDFS a donc été confirmée.

## 5. Exécution de J2 sur YARN

### 5.1. Informations d'exécution

- Job : J2 - Hourly Energy Consumption
- Application ID : application_1798117775857_0001
- Job ID : job_1798117775857_0001
- Début côté client : 13:17:14 UTC
- Fin côté client : 13:17:44 UTC
- Durée côté client : 30 secondes
- Durée officielle YARN : 23,918 secondes
- État final YARN : SUCCEEDED
- Progression : 100 %
- Durée officielle YARN : 24,310 secondes
- État YARN : FINISHED
- État final : SUCCEEDED
- Code de retour Hadoop : 0

### 5.2. Compteurs

| Compteur | Valeur |
|---|---:|
| Map input records | 2805121 |
| Map output records | 2805120 |
| Combine input records | 2805120 |
| Combine output records | 48 |
| Reduce input groups | 24 |
| Reduce output records | 24 |
| HEADER_ROWS | 1 |
| VALID_MEASUREMENTS | 2805120 |
| Failed Shuffles | 0 |
| Reduce shuffle bytes | 1014 |

Toutes les mesures ont été traitées.
Aucun enregistrement de données n'a été rejeté.

Le Combiner a réduit le nombre d'enregistrements
intermédiaires de 2 805 120 à 48.

### 5.3. Résultats

Sortie HDFS :

/projects/energy/output/j2_hourly/

Le fichier _SUCCESS est présent et la sortie contient
24 groupes horaires.

Chaque heure contient exactement 116 880 mesures.

- Total énergétique : 238679951.881459 kWh
- Heure la plus énergivore : 18h
- Consommation à 18h : 12412217.015918 kWh
- Heure la moins énergivore : 01h
- Consommation à 01h : 6713324.435863 kWh

Les valeurs représentent des consommations cumulées
sur les quatre années et les 20 sites.

### 5.4. Incident d'enregistrement du log

Le log client initial n'a pas été enregistré à cause
d'une différence entre les chemins rida et ridha.

Le job a toutefois réussi.

Les statuts et compteurs ont été récupérés ensuite
depuis YARN et JobHistoryServer.

Les preuves originales disponibles et les informations
récupérées sont distinguées dans le dossier des preuves.

L'agrégation des logs YARN était désactivée.

## 6. Exécution de J4 sur YARN

### 6.1. Informations d'exécution

- Job : J4 - Monthly Energy Consumption per Site
- Application ID : application_1798117775857_0002
- Job ID : job_1798117775857_0002
- Début côté client : 13:57:39 UTC
- Fin côté client : 13:58:08 UTC
- Durée côté client : 29 secondes
- Résultat du job : SUCCESS
- Code de retour Hadoop : 0
- Code d'enregistrement du log : 0

### 6.2. Compteurs

| Compteur | Valeur |
|---|---:|
| Map input records | 2805121 |
| Map output records | 2805120 |
| Reduce input groups | 960 |
| Reduce output records | 960 |
| HEADER_ROWS | 1 |
| VALID_MEASUREMENTS | 2805120 |
| Failed Shuffles | 0 |
| Reduce shuffle bytes | 70128006 |

J4 ne possède pas de Combiner.

Toutes les mesures ont été traitées.

### 6.3. Résultats

Sortie HDFS :

/projects/energy/output/j4_monthly/

Le fichier _SUCCESS est présent.

Le nombre de résultats correspond au nombre attendu
de couples site-mois :

20 sites x 48 mois = 960 résultats.

Total énergétique :

238679951.881467 kWh

## 7. Cohérence énergétique J2 et J4

| Job | Consommation totale (kWh) |
|---|---:|
| J2 | 238679951.881459 |
| J4 | 238679951.881467 |

Différence absolue : 0.000008 kWh

Tolérance retenue : 0.001 kWh

Résultat : PASS.

Cette différence est négligeable et compatible avec
les arrondis numériques et l'ordre des additions.

La comparaison avec J1 sera effectuée après
l'intégration des contributions de Youssef.

## 8. Développement du pipeline automatisé

### 8.1. Script run_jobs.sh

Le script automatise l'ordre d'exécution suivant :

J1 -> J2 -> J3 -> J4 -> J5

J3 utilise les résultats de J1 et exécute deux
traitements MapReduce successifs.

Fonctionnalités :

- Vérification des dépendances.
- Vérification des fichiers sources.
- Vérification des données HDFS et locales.
- Sélection de l'année pour J3.
- Compilation Maven des jobs J1 à J4.
- Compilation séparée du job J5.
- Création d'un répertoire HDFS unique par exécution.
- Vérification des fichiers _SUCCESS.
- Enregistrement des logs.
- Arrêt du pipeline en cas d'échec.
- Appel des scripts d'export et de validation.

### 8.2. Script export_results.py

Ce script normalise les sorties Hadoop vers des CSV.

Il gère les tabulations utilisées par certains jobs,
l'ordre des champs et le format numérique de J5.

Les cinq formats ont réussi les tests unitaires
de normalisation.

Les résultats réels de J2 et J4 sont disponibles dans :

- data/results/j2_hourly.csv
- data/results/j4_monthly.csv

Les copies ont été comparées avec cmp.

Résultats : J2 EXPORT PASS et J4 EXPORT PASS.

L'export complet des cinq jobs reste à tester
après intégration des branches.

### 8.3. Script validate_results.py

Ce script recalcule les résultats attendus depuis
le dataset local avec Python et Decimal.

Il contrôle :

- Les clés de regroupement.
- Les valeurs numériques.
- Les moyennes et compteurs.
- Les lignes manquantes et les doublons.
- Les résultats annuels de J3.
- Les maximums de J5 et leurs horodatages.
- La cohérence énergétique entre J1, J2 et J4.

Une tolérance numérique est appliquée pour tenir
compte des arrondis.

## 9. Tests de validation

### 9.1. Validation indépendante sur données réelles

| Indicateur | Résultat |
|---|---:|
| Mesures valides | 2805120 |
| Mesures invalides | 0 |
| Résultats attendus J2 | 24 |
| Résultats obtenus J2 | 24 |
| Erreurs J2 | 0 |
| Résultats attendus J4 | 960 |
| Résultats obtenus J4 | 960 |
| Erreurs J4 | 0 |

J2 : PASS
J4 : PASS
Consistency J2/J4 : PASS
FINAL VALIDATION : PASS
Code de retour : 0

### 9.2. Test négatif

Une copie temporaire du résultat J2 a été modifiée
volontairement, sans toucher aux fichiers réels.

Le total de l'heure 00 a été remplacé par
9999999.000000 kWh.

Le validateur a détecté l'erreur.

- J2 : FAIL
- J4 : PASS
- Validation finale : FAIL
- Code de retour : 1

Ce résultat confirme que le validateur détecte
effectivement une valeur incorrecte.

### 9.3. Tests du pipeline

- Syntaxe Bash : PASS.
- Arguments manquants : code de retour 2.
- Sources Java manquantes : code de retour 1.
- Échec simulé de J2 : arrêt du pipeline observé.

Le script test_run_jobs.sh utilise des commandes
simulées dans un dossier temporaire.

Il ne soumet aucun véritable job Hadoop.

Résultat du test d'arrêt :

- J1 : succès simulé.
- J2 : échec simulé.
- J3 : non exécuté.
- J4 : non exécuté.
- J5 : non exécuté.
- Code de retour du pipeline : 1.
- STOP BEHAVIOR TEST : PASS.

La preuve est conservée dans pipeline_stop_test.txt.

Le pipeline s'arrête correctement après l'échec
d'un job, sans exécuter les traitements suivants.

## 10. Suivi des responsabilités du Product Owner

Les critères d'acceptation techniques retenus sont :

- Compilation des jobs.
- Exécution YARN réussie.
- Présence des fichiers _SUCCESS.
- Nombre de résultats conforme.
- Compteurs Hadoop cohérents.
- Validation indépendante réussie.
- Arrêt automatique en cas d'erreur.
- Résultats CSV exploitables par l'application finale.

### État individuel du backlog

| Tâche | État |
|---|---|
| Exécution YARN J2 | Done |
| Exécution YARN J4 | Done |
| Validation indépendante J2/J4 | Done |
| Export des résultats J2/J4 | Done |
| Développement du pipeline | Done |
| Test intégré des cinq jobs | To do |
| Cohérence J1/J2/J4 | To do |
| Collecte des preuves J1/J3/J5 | To do |
| Interface finale | Décision en attente |

Les réunions Scrum, revues et rétrospectives doivent
être documentées à partir des activités réellement
effectuées par l'équipe.

## 11. Coordination et intégration

Une différence a été identifiée entre la documentation
de l'application CLI et le code actuellement accessible.

Le code disponible utilise data/sample_results,
alors que la documentation prévoit data/results.

Le chef d'équipe a indiqué que la décision concernant
l'interface finale, terminal ou web, sera prise à la fin.

Aucune modification de l'application d'Aya
n'a donc été effectuée par Ridha.

Les résultats CSV sont préparés indépendamment
du choix de l'interface.

Les contributions J1, J3 et J5 doivent être intégrées
dans une branche commune avant le test complet.

## 12. Preuves techniques

Dossier principal :

docs/evidence/rida/sprint3/

Documents de preuve :

- j2_yarn_status.txt
- j2_job_status.txt
- j2_run_summary.txt
- j2_yarn_actual.csv
- j4_yarn_execution.log
- j4_yarn_status.txt
- j4_job_status.txt
- j4_yarn_actual.csv
- j2_j4_yarn_consistency.txt
- validation_j2_j4_full.txt
- validation_negative_test.txt
- pipeline_stop_test.txt

Les captures d'écran complètent les preuves textuelles.

## 13. Conclusion

Les jobs J2 et J4 ont été exécutés avec succès
sur YARN, sur le dataset complet de 2 805 120 mesures.

Les résultats ont été vérifiés par un calcul indépendant
en Python. Aucune erreur n'a été détectée.

Les scripts d'automatisation, d'exportation et de
validation ont été développés.

Les prochaines étapes sont l'intégration des cinq jobs,
leur exécution complète, la validation globale,
la collecte des preuves restantes et la décision
collective concernant l'application finale.
