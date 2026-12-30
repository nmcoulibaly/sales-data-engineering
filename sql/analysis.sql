-- 1- Chiffre d'affaires total

DELETE FROM analyse_ca_total;

INSERT INTO analyse_ca_total (
    id,
    chiffre_affaires,
    date_calcul
)
SELECT
    1,
    ROUND(COALESCE(SUM(v.quantite * p.prix), 0), 2),
    CURRENT_TIMESTAMP
FROM ventes v
JOIN produits p
    ON v.id_produit = p.id_produit;

-- 2- Ventes par produit

DELETE FROM analyse_ventes_produit;

INSERT INTO analyse_ventes_produit (
    id_produit,
    nom,
    quantite_totale,
    chiffre_affaires,
    date_calcul
)
SELECT
    p.id_produit,
    p.nom,
    SUM(v.quantite),
    ROUND(SUM(v.quantite * p.prix), 2),
    CURRENT_TIMESTAMP
FROM ventes v
JOIN produits p
    ON v.id_produit = p.id_produit
GROUP BY p.id_produit, p.nom;

-- 3- Ventes par zone géographique (ville)

DELETE FROM analyse_ventes_region;

INSERT INTO analyse_ventes_region (
    ville,
    quantite_totale,
    chiffre_affaires,
    date_calcul
)
SELECT
    m.ville,
    SUM(v.quantite),
    ROUND(SUM(v.quantite * p.prix), 2),
    CURRENT_TIMESTAMP
FROM ventes v
JOIN produits p
    ON v.id_produit = p.id_produit
JOIN magasins m
    ON v.id_magasin = m.id_magasin
GROUP BY m.ville;