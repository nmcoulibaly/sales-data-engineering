# Sales Data Engineering — Pipeline ETL

## Présentation du projet

Ce projet consiste à concevoir et à mettre en œuvre un pipeline ETL permettant de collecter, transformer, stocker et analyser les données de vente d'une entreprise disposant de plusieurs magasins en France.

Il a été réalisé dans le cadre du brief technique d'admission à la formation Data Engineer de Wild Code School.

## Objectifs

- Automatiser la collecte des données depuis trois fichiers CSV accessibles en ligne.
- Nettoyer, normaliser et contrôler la qualité des données.
- Stocker les données dans une base relationnelle SQLite.
- Mettre en place un chargement incrémental sans duplication des ventes.
- Calculer et stocker les indicateurs métier.
- Garantir la persistance des données et la reproductibilité du pipeline grâce à Docker.

## Technologies utilisées

| Technologie | Utilisation |
|---|---|
| Python 3.12 | Développement du pipeline ETL |
| Pandas | Transformation et validation des données |
| Requests | Collecte des fichiers CSV via HTTP |
| SQLite3 | Stockage relationnel et analyses SQL |
| Docker | Conteneurisation des services |
| Docker Compose | Orchestration des conteneurs |
| Jupyter Notebook | Exploration initiale des données |
| Draw.io | Modélisation et documentation de l'architecture |

## Architecture technique

L'architecture repose sur deux services Docker :

- **etl** : exécute les scripts Python responsables de l'extraction, de la transformation, du chargement et des analyses.
- **database** : fournit un environnement SQLite3 permettant de consulter les données stockées.

Les deux services utilisent un volume Docker nommé `sales_data`, garantissant la persistance du fichier `sales.db` indépendamment du cycle de vie des conteneurs.

SQLite étant une base de données embarquée, aucun port de base de données n'est exposé.

Le service ETL démarre après la validation du healthcheck du service database.

Les diagrammes d'architecture et de modélisation sont disponibles dans le dossier `docs`.

## Modélisation des données

La base SQLite contient six tables.

### Tables métier

- `produits` : référentiel des produits.
- `magasins` : référentiel des magasins.
- `ventes` : données transactionnelles importées.

### Tables d'analyse

- `analyse_ca_total` : chiffre d'affaires global.
- `analyse_ventes_produit` : quantités vendues et chiffre d'affaires par produit.
- `analyse_ventes_region` : quantités vendues et chiffre d'affaires par zone géographique.

L'intégrité des données repose sur des clés primaires, des clés étrangères et des contraintes SQL de type NOT NULL, CHECK et UNIQUE.

## Fonctionnement du pipeline

Le script `scripts/main.py` orchestre les différentes étapes du traitement.

| Script | Responsabilité |
|---|---|
| `init_db.py` | Initialisation du schéma SQLite |
| `extract.py` | Téléchargement des fichiers CSV |
| `transform.py` | Nettoyage, normalisation et validation |
| `load.py` | Chargement des données dans SQLite |
| `analyze.py` | Calcul, stockage et affichage des indicateurs |
| `main.py` | Orchestration du pipeline complet |

### Qualité des données

Les contrôles réalisés portent notamment sur :

- Les valeurs manquantes.
- Les chaînes de caractères vides.
- Les doublons.
- Les types de données.
- La validité des dates.
- L'unicité des identifiants.
- L'intégrité référentielle.
- La validité des prix, stocks et quantités.

En cas d'erreur, le pipeline interrompt son exécution et journalise les informations nécessaires au diagnostic.

### Chargement incrémental

En l'absence d'un identifiant de vente fourni par la source, une clé composite constituée de la date, de l'identifiant du produit et de l'identifiant du magasin est utilisée pour identifier une ligne de vente.

Les référentiels produits et magasins sont actualisés par UPSERT.

Les ventes sont chargées selon une stratégie INSERT ON CONFLICT DO NOTHING, permettant d'insérer uniquement les nouvelles lignes.

Le chargement est réalisé dans une transaction SQLite afin de préserver la cohérence des données en cas d'échec.

## Installation et exécution

### Prérequis

- Git
- Docker
- Docker Compose
- Une connexion Internet permettant d'accéder aux fichiers sources

### Exécution avec Docker

Depuis la racine du projet :

```bash
docker compose up --build -d
```

Consulter les logs du pipeline :

```bash
docker compose logs -f etl
```

Vérifier l'état des services :

```bash
docker compose ps -a
```

Le service ETL est un traitement batch. Il s'arrête normalement après une exécution réussie avec un code de sortie 0.

### Relancer le pipeline

```bash
docker compose run --rm etl
```

### Consulter les données

Afficher les tables SQLite :

```bash
docker compose exec database sqlite3 -readonly /data/sales.db ".tables"
```

Consulter le nombre de ventes :

```bash
docker compose exec database sqlite3 -readonly /data/sales.db "SELECT COUNT(*) FROM ventes;"
```

Consulter le chiffre d'affaires total :

```bash
docker compose exec database sqlite3 -readonly /data/sales.db "SELECT * FROM analyse_ca_total;"
```

### Arrêter les services

```bash
docker compose down
```

Attention : l'option `-v` supprime également le volume contenant la base de données.

### Exécution locale sans Docker

Créer un environnement virtuel :

```bash
python -m venv .venv
```

Activation sous Windows PowerShell :

```powershell
.venv\Scripts\Activate.ps1
```

Activation sous Linux ou macOS :

```bash
source .venv/bin/activate
```

Installer les dépendances et lancer le pipeline :

```bash
pip install -r requirements.txt
python scripts/main.py
```

## Résultats de l'analyse

Lors des tests réalisés le 30 décembre 2026, le pipeline a traité les données suivantes :

| Indicateur | Résultat |
|---|---:|
| Produits | 5 |
| Magasins | 7 |
| Lignes de vente | 30 |
| Quantités vendues | 122 |
| Chiffre d'affaires total | 5 268,78 € |

### Principaux résultats métier

- Le produit D génère le chiffre d'affaires le plus important : 1 679,79 €.
- Le produit E est le plus vendu en volume : 35 unités.
- Lyon présente le chiffre d'affaires le plus élevé : 1 059,79 €.
- Marseille enregistre le plus grand volume de ventes : 27 unités.

Les résultats détaillés sont disponibles dans la note d'analyse du dossier `docs`.

## Tests et validation

Les tests réalisés ont permis de vérifier :

| Test | Résultat |
|---|---|
| Extraction des fichiers CSV | Réussi |
| Transformation et validation des données sources | Réussi |
| Chargement initial des ventes | Réussi |
| Réimport sans duplication | Réussi |
| Chargement de nouvelles ventes | Réussi |
| Exécution complète en local | Réussi |
| Exécution complète dans Docker | Réussi |
| Persistance après recréation des conteneurs | Réussi |
| Reproductibilité des résultats métier | Réussi |

### Test du chargement incrémental

Après avoir exécuté le pipeline local pour disposer des fichiers CSV :

```bash
python tests/test_incremental_load.py
```

Ce test utilise une base SQLite temporaire en mémoire afin de ne pas modifier les données réelles.

| Scénario | Ventes insérées | Ventes ignorées | Total en base |
|---|---:|---:|---:|
| Chargement initial | 30 | 0 | 30 |
| Ajout de deux nouvelles ventes | 2 | 30 | 32 |
| Réimport des mêmes données | 0 | 32 | 32 |

## Hypothèses et limites

- La clé composite suppose qu'une seule ligne de vente existe par date, produit et magasin.
- Les corrections de ventes déjà importées ne sont pas prises en charge par la stratégie d'insertion actuelle.
- Les données sources ne contenant pas de région administrative, l'analyse géographique est effectuée à l'échelle des villes.
- Le chiffre d'affaires est calculé à partir des prix courants du référentiel produits, faute de prix historiques.
- Les résultats d'analyse sont recalculés à chaque exécution, sans conservation de leurs versions précédentes.
- Les fichiers CSV téléchargés dans Docker sont temporaires. Seule la base SQLite bénéficie d'un stockage persistant.
- Le pipeline fonctionne en mode batch et est déclenché à la demande.

## Perspectives d'amélioration

- Mise en place d'une planification automatique des traitements.
- Historisation des prix et des résultats d'analyse.
- Enrichissement des données géographiques avec les régions administratives.
- Archivage des fichiers sources.
- Extension des tests automatisés et mise en place d'une intégration continue.

## Auteur

**Ndeye Mbar MBODJI**

Projet de spécialisation en Data Engineering.

[Profil LinkedIn](https://www.linkedin.com/in/ndeye-mbar-mbodji-b377861a0/)