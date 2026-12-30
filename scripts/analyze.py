import logging
import sqlite3
from pathlib import Path

from init_db import init_db


BASE_DIRE = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIRE / "data" / "processed" / "sales.db"
ANALYSIS_PATH = BASE_DIRE / "sql" / "analysis.sql"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


def analyze_data():
    logging.info("Début de l'analyse des ventes")

    conn = sqlite3.connect(DB_PATH)
    try:
        conn.execute("PRAGMA foreign_keys = ON")

        sql_script = ANALYSIS_PATH.read_text(
            encoding="utf-8"
        )

        conn.executescript(
            "BEGIN TRANSACTION;\n"
            + sql_script
            + "\nCOMMIT;"
        )

        logging.info(
            "Résultats des analyses enregistrés avec succès"
        )

    except Exception:
        conn.rollback()
        logging.exception("Échec des analyses SQL")
        raise

    finally:
        conn.close()


def display_results():
    conn = sqlite3.connect(DB_PATH)

    try:
        print("\n=== CHIFFRE D'AFFAIRES TOTAL ===")

        result = conn.execute("""
            SELECT chiffre_affaires
            FROM analyse_ca_total
        """).fetchone()

        print(f"Chiffre d'affaires total : {result[0]:.2f}")

        print("\n=== VENTES PAR PRODUIT ===")

        rows = conn.execute("""
            SELECT nom, quantite_totale, chiffre_affaires
            FROM analyse_ventes_produit
            ORDER BY chiffre_affaires DESC
        """).fetchall()

        for nom, quantite, ca in rows:
            print(
                f"{nom} | Quantité : {quantite} | CA : {ca:.2f}"
            )

        print("\n=== VENTES PAR ZONE GÉOGRAPHIQUE ===")

        rows = conn.execute("""
            SELECT ville, quantite_totale, chiffre_affaires
            FROM analyse_ventes_region
            ORDER BY chiffre_affaires DESC
        """).fetchall()

        for ville, quantite, ca in rows:
            print(
                f"{ville} | Quantité : {quantite} | CA : {ca:.2f}"
            )

    finally:
        conn.close()


if __name__ == "__main__":
    init_db()
    analyze_data()
    display_results()
