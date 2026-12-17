# Formats des fichiers de sortie (Result File Formats)

Ce document définit le contrat d'interface (format de sortie) pour chaque job MapReduce du projet **Energy Big Data** (J1 à J5). Tous les jobs lisent le fichier nettoyé `timestamp,site,consumption_kwh` (sauf J3 qui lit la sortie de J1).

| Job | Description | Clé (Key) | Valeur (Value) | Format CSV / Texte (séparateur `,`) | Propriétaire |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **J1** | Consommation journalière par site | `site,date` | `total_kwh,avg_kwh,count` | `MT_366,2014-01-01,10.000000,2.500000,4` | Youssef |
| **J2** | Profil et pics horaires | `hour` (00 à 23) | `total_kwh,avg_kwh,count` | `00,8.000000,2.000000,4` | Rida |
| **J3** | Top 10 des sites consommateurs (lit J1) | `rank` (1 à 10) | `site,total_kwh` | `1,MT_366,18.000000` | Youssef |
| **J4** | Tendance mensuelle par site | `site,month` (YYYY-MM) | `total_kwh` | `MT_366,2014-01,10.000000` | Rida |
| **J5** | Pic maximal par site et horodatage | `site` | `max_kwh,peak_timestamp` | `MT_366,6.000000,2014-02-01 00:00:00` | Aya |

## Règles communes
- Séparateur de colonnes : virgule (`,`) ou tabulation Hadoop suivie des valeurs séparées par virgule.
- Format des nombres : point décimal (`.`), arrondi à 6 décimales (`%.6f`) ou 2 décimales pour l'affichage CLI.
- Format des dates : `YYYY-MM-DD` (jour), `YYYY-MM` (mois), `HH` (heure), `YYYY-MM-DD HH:MM:SS` (horodatage complet).
- Compteurs Hadoop obligatoires : `HEADER_ROWS`, `MALFORMED_ROWS`, `INVALID_MEASUREMENTS`.
