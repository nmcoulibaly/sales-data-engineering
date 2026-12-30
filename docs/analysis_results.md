# Note d'analyse des ventes

## Résultats obtenus

L'analyse des 30 lignes de vente fournies par le client a permis d'identifier les résultats suivants :

- **Chiffre d'affaires total :** 5 268,78 €, pour un volume total de 122 unités vendues.
- **Ventes par produit :** le produit D génère le chiffre d'affaires le plus important avec 1 679,79 €, soit environ 31,9 % du chiffre d'affaires total. Le produit E est le plus vendu en volume avec 35 unités.
- **Ventes par zone géographique :** Lyon génère le chiffre d'affaires le plus élevé avec 1 059,79 €, tandis que Marseille enregistre le plus grand volume de ventes avec 27 unités. Lille présente le chiffre d'affaires le plus faible avec 249,93 €.

## Cohérence des résultats

La somme des chiffres d'affaires par produit et par zone géographique correspond exactement au chiffre d'affaires global. Les volumes agrégés sont également cohérents, avec un total de 122 unités vendues.

## Hypothèses et limites

- En l'absence d'une information sur les régions administratives, l'analyse géographique est réalisée à l'échelle des villes.
- Le chiffre d'affaires est calculé à partir des prix disponibles dans le référentiel des produits, les prix historiques au moment des ventes n'étant pas fournis.
- Les résultats portent uniquement sur la période et les données mises à disposition par le client. Ils ne permettent pas de tirer des conclusions sur les performances à long terme.

Les résultats des analyses sont stockés dans SQLite et actualisés à chaque exécution du pipeline.

