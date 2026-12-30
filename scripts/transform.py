import logging
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

def load_raw_data():
    logging.info("Lecture des fichiers CSV")

    products = pd.read_csv(
        RAW_DIR / "products.csv",
        encoding="utf-8"
    )

    stores = pd.read_csv(
        RAW_DIR / "stores.csv",
        encoding="utf-8"
    )

    sales = pd.read_csv(
        RAW_DIR / "sales.csv",
        encoding="utf-8"
    )

    logging.info(f"Produits : {len(products)} lignes" )
    logging.info(f"Magasins: {len(stores)} lignes")
    logging.info(f"Ventes: {len(sales)} lignes")

    return products, stores, sales


def normalize_columns(products, stores, sales):
    logging.info("Normalisation des noms de colonnes")
  
    products = products.rename(columns={
        "Nom": "nom",
        "ID Référence produit": "id_produit",
        "Prix": "prix",
        "Stock": "stock"

        },
        errors="raise"
    )

    stores =  stores.rename(
        columns={
            "ID Magasin": "id_magasin",
            "Ville": "ville",
            "Nombre de salariés": "nombre_salaries"

        },
        errors="raise")

    sales = sales.rename(
        columns={
            "Date": "date",
            "ID Référence produit": "id_produit",
            "Quantité": "quantite",
            "ID Magasin": "id_magasin"
        }, 
        errors="raise"
    )

    return products, stores, sales


def clean_text_columns(products, stores, sales):

    logging.info("Nettoyage des colonnes textuelles")

    products["nom"] = (
        products["nom"].astype("string").str.strip()
    )

    products["id_produit"] = (
        products["id_produit"].astype("string").str.strip()
    )

    stores["ville"] = (
        stores["ville"].astype("string").str.strip()
    )

    sales["id_produit"] = (
        sales["id_produit"].astype("string").str.strip()
    )

    return products, stores, sales


def convert_data_types(products, stores, sales):

    logging.info("Conversion des types de données")

    # Produits
    products["prix"] = pd.to_numeric(
        products["prix"],
        errors="coerce"
    ).astype("float64")

    products["stock"] = pd.to_numeric(
        products["stock"],
        errors="coerce"
    ).astype("Int64")

    # Magasins
    stores["id_magasin"] = pd.to_numeric(
        stores["id_magasin"],
        errors="coerce"
    ).astype("Int64")

    stores["nombre_salaries"] = pd.to_numeric(
        stores["nombre_salaries"],
        errors="coerce"
    ).astype("Int64")

    # Ventes
    sales["id_magasin"] = pd.to_numeric(
        sales["id_magasin"],
        errors="coerce"
    ).astype("Int64")

    sales["quantite"] = pd.to_numeric(
        sales["quantite"],
        errors="coerce"
    ).astype("Int64")

    sales["date"] = pd.to_datetime(
        sales["date"],
        format="%Y-%m-%d",
        errors="coerce"
    )

    return products, stores, sales


def validate_data(products, stores, sales):
    logging.info("Validation de la qualité des données")
    datasets = {
        "products": products,
        "stores": stores,
        "sales": sales
    }
    # 1- Vérification des valeurs manquantes
    for name, df in datasets.items():
        missing = df.isna().sum()

        if missing.any():
            raise ValueError(
                f"Valeurs manquantes ou invalides dans {name}:"
                f"{missing[missing > 0].to_dict()}"
            )

    # 2- Vérification des chaînes vides
    text_columns = [
        ("produits", products, ["nom", "id_produit"]),
        ("magasins", stores, ["ville"]),
        ("ventes", sales, ["id_produit"])
    ]

    for name, df, columns in text_columns:
        for column in columns:
            if df[column].eq("").any():
                raise ValueError(
                    f"Valeur vide dans {name}.{column}"
                )

    # 3- Vérification des doublons
    for name, df in datasets.items():
        if df.duplicated().any():
            raise ValueError(
                f"Doublons détectés dans {name}"
            )

    # 4- Unicité des clés primaires
    if not products["id_produit"].is_unique:
        raise ValueError(
            "Identifiants produits non uniques"
        )
    if not stores["id_magasin"].is_unique:
        raise ValueError(
            "Identifiants magasins non uniques"
        )

    # 5- Unicité de la clé métier des ventes
    sales_key = [
        "date",
        "id_produit",
        "id_magasin"
    ]

    if sales.duplicated(subset=sales_key).any():
        raise ValueError(
            "Clés métier des ventes non uniques"
        )

    # 6- Vérifications des valeurs numériques

    if (
        products["prix"].lt(0) | products["prix"].isin([float("inf"), float("-inf")])
    ).any():
        raise ValueError("Prix invalide")

    if products["stock"].lt(0).any():
        raise ValueError("Stock négatif")
    
    if stores["nombre_salaries"].lt(0).any():
        raise ValueError("Nombre de salariés négatif")

    if sales["quantite"].le(0).any():
        raise ValueError("Quantité de vente invalide")


    # 7- Intégrité référentielle

    if not sales["id_produit"].isin(
        products["id_produit"]
    ).all():
        raise ValueError(
            "Des ventes références des produits inconnus"
        )
    if not sales["id_magasin"].isin(
        stores["id_magasin"]
    ).all():
        raise ValueError(
            "Des ventes références des magasins inconnus"
        )

    logging.info(
        "Tous les contrôles de qualité sont validés"
    )


def transform_data():

    logging.info("Début de la transformation")

    products, stores, sales = load_raw_data()

    products, stores, sales = normalize_columns(
        products, stores, sales
    )

    products, stores, sales = clean_text_columns(
        products, stores, sales
    )

    products, stores, sales = convert_data_types(
        products, stores, sales
    )

    validate_data(products, stores, sales)

    sales["date"] = sales["date"].dt.strftime("%Y-%m-%d")

    logging.info("Transformation terminée avec succès")

    return products, stores, sales


if __name__ == "__main__":

    products, stores, sales = transform_data()

    print("\nTypes des produits :")
    print(products.dtypes)

    print("\nTypes des magasins :")
    print(stores.dtypes)

    print("\nTypes des ventes :")
    print(sales.dtypes)

    print("\nAperçu des ventes :")
    print(sales.head())