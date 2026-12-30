PRAGMA foreign_key = ON;

-- Table des produits
CREATE TABLE IF NOT EXISTS produits (
    id_produit TEXT PRIMARY KEY NOT NULL,
    nom TEXT NOT NULL CHECK (TRIM(nom) <> ''),
    prix REAL NOT NULL CHECK (prix >= 0),
    stock INTEGER NOT NULL CHECK(stock >= 0)
);

-- Table des magasins
CREATE TABLE IF NOT EXISTS magasins(
    id_magasin INTEGER PRIMARY KEY,
    ville TEXT NOT NULL CHECK (TRIM(ville) <> ''),
    nombre_salaries INTEGER NOT NULL CHECK (nombre_salaries >= 0)
);

-- Table des ventes
CREATE TABLE IF NOT EXISTS ventes(
    id_vente INTEGER PRIMARY KEY,
    date TEXT NOT NULL,
    quantite INTEGER NOT NULL CHECK (quantite > 0),
    id_produit TEXT NOT NULL,
    id_magasin INTEGER NOT NULL,

    FOREIGN KEY (id_produit)
        REFERENCES produits(id_produit),

    FOREIGN KEY (id_magasin) 
        REFERENCES magasins(id_magasin),

    UNIQUE(date, id_produit, id_magasin)
);
-- Tables de résultats des analyses

CREATE TABLE IF NOT EXISTS analyse_ca_total (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    chiffre_affaires REAL NOT NULL,
    date_calcul TEXT NOT NULL 
);

CREATE TABLE IF NOT EXISTS analyse_ventes_produit (
    id_produit TEXT PRIMARY KEY,
    nom TEXT NOT NULL,
    quantite_totale INTEGER NOT NULL,
    Chiffre_affaires REAL NOT NULL,
    date_calcul TEXT NOT NULL,
    FOREIGN KEY (id_produit)
        REFERENCES produits(id_produit)
);

CREATE TABLE IF NOT EXISTS analyse_ventes_region (
    ville TEXT PRIMARY KEY,
    quantite_totale INTEGER NOT NULL,
    chiffre_affaires REAL NOT NULL,
    date_calcul TEXT NOT NULL
);