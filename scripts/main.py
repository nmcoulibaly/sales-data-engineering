
import logging
import time

from init_db import init_db
from extract import extract_data
from transform import transform_data
from load import load_data
from analyze import analyze_data, display_results


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


def main():
    start_time = time.perf_counter()

    logging.info("Démarrage du pipeline ETL")

    try:
        # 1- Initialisation de la base
        init_db()

        # 2- Extraction
        extract_data()

        # 3- Transformation
        products, stores, sales = transform_data()

        # 4- Chargement
        load_data(products, stores, sales)

        # 5- Analyse et stockage des résultats
        analyze_data()

        # 6- Affichage des résultats
        display_results()

        duration = time.perf_counter() - start_time

        logging.info(
            f"Pipeline terminé avec succès en {duration:.2f} secondes"
        )

    except Exception:
        logging.exception("Échec du pipeline ETL")
        raise


if __name__ == "__main__":
    main()
