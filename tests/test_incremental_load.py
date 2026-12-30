
import sqlite3
import sys
from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(BASE_DIR / "scripts"))

from transform import transform_data
from load import load_products, load_stores, load_sales


def count_sales(conn):
    return conn.execute(
        "SELECT COUNT(*) FROM ventes"
    ).fetchone()[0]


def test_incremental_load():
    products, stores, sales = transform_data()

    # Base temporaire, uniquement en mémoire
    conn = sqlite3.connect(":memory:")

    try:
        conn.execute("PRAGMA foreign_keys = ON")

        schema = (BASE_DIR / "sql" / "schema.sql").read_text(
            encoding="utf-8"
        )

        conn.executescript(schema)

        # TEST 1 : chargement initial
        with conn:
            load_products(conn, products)
            load_stores(conn, stores)
            load_sales(conn, sales)

        initial_count = len(sales)

        assert count_sales(conn) == initial_count

        print(
            f"\nTEST 1 OK : {initial_count} ventes initiales"
        )

        # Création de deux nouvelles ventes fictives
        new_sales = sales.iloc[:2].copy()

        last_date = pd.to_datetime(sales["date"]).max()

        new_sales["date"] = [
            (last_date + pd.Timedelta(days=1)).strftime("%Y-%m-%d"),
            (last_date + pd.Timedelta(days=2)).strftime("%Y-%m-%d")
        ]

        updated_sales = pd.concat(
            [sales, new_sales],
            ignore_index=True
        )

        # TEST 2 : anciennes ventes + nouvelles ventes
        with conn:
            load_sales(conn, updated_sales)

        assert count_sales(conn) == initial_count + 2

        print(
            f"\nTEST 2 OK : {count_sales(conn)} ventes, "
            "dont 2 nouvelles"
        )

        # TEST 3 : réimport des mêmes données
        with conn:
            load_sales(conn, updated_sales)

        assert count_sales(conn) == initial_count + 2

        print(
            f"\nTEST 3 OK : {count_sales(conn)} ventes, "
            "aucun doublon"
        )

        print("\nTous les tests incrémentaux sont réussis.")

    finally:
        conn.close()


if __name__ == "__main__":
    test_incremental_load()
