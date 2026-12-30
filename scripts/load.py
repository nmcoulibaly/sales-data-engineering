import logging
import sqlite3
from pathlib import Path


from init_db import init_db
from transform import transform_data


BASE_DIRE = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIRE / "data" / "processed" / "sales.db"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s- %(levelname)s - %(message)s"
)


def load_products(conn, products):
    logging.info("Chargement des produits")

    query = """
        INSERT INTO produits (
            id_produit, nom, prix, stock
        )
        VALUES (?, ?, ?, ?)
        ON CONFLICT(id_produit) DO UPDATE SET
            nom = excluded.nom,
            prix = excluded.prix,
            stock = excluded.stock

    """
    rows = [
        (str(pid), str(nom), float(prix), int(stock))
        for pid, nom, prix, stock in products[
            ["id_produit", "nom", "prix", "stock"]
        ].itertuples(index=False, name=None)
    ]

    conn.executemany(query, rows)

    logging.info(f"Produits traités : {len(rows)}")


def load_stores(conn, stores):
    logging.info("Chargement des magasins")
    query = """
    INSERT INTO magasins (
            id_magasin, ville, nombre_salaries
        )
        VALUES (?, ?, ?)
        ON CONFLICT(id_magasin) DO UPDATE SET
            ville = excluded.ville,
            nombre_salaries = excluded.nombre_salaries

    """

    rows = [
        (int(mid), str(ville), int(salaries))
        for mid, ville, salaries in stores[
            ["id_magasin", "ville", "nombre_salaries"]
        ].itertuples(index=False, name=None)
    ]

    conn.executemany(query, rows)

    logging.info(f"Magasins traités: {len(rows)}")


def load_sales(conn, sales):
    logging.info("Chargement incrémental des ventes")

    query = """
        INSERT INTO ventes (
            date, id_produit, id_magasin, quantite
        )
        VALUES (?, ?, ?, ?)
        ON CONFLICT(date, id_produit, id_magasin)
        DO NOTHING
    """
    rows = [
        (str(date), str(pid), int(mid), int(quantite))
        for date, pid, mid, quantite in sales[
            ["date", "id_produit", "id_magasin", "quantite"]
        ].itertuples(index=False, name=None)
    ]

    cursor = conn.executemany(query, rows)

    inserted = cursor.rowcount
    ignored = len(rows) - inserted

    logging.info(f"Nouvelles ventes insérées: {inserted}")
    logging.info(f"Ventes déjà présents: {ignored}")


def load_data(products, stores, sales):
    logging.info("Début du chargement dans SQLite")

    conn = sqlite3.connect(DB_PATH)

    try:
        conn.execute("PRAGMA foreign_keys = ON")

        with conn:
            load_products(conn, products)
            load_stores(conn, stores)
            load_sales(conn, sales)
        logging.info("Chargement terminé avec succès")

    except Exception:
        logging.exception("Echec du chargement : transaction annulée")
        raise

    finally:
        conn.close()

if __name__ == "__main__":
    init_db()
    products, stores, sales = transform_data()
    load_data(products, stores, sales)