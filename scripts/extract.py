import requests
from pathlib import Path
import logging

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"

BASE_URL = (
    "https://docs.google.com/spreadsheets/d/e/"
    "2PACX-1vSawI56WBC64foMT9pKCiY594fBZk9Lyj8_bxfgmq-"
    "8ck_jw1Z49qDeMatCWqBxehEVoM6U1zdYx73V/pub"
)

SOURCES = {
    "products.csv": f"{BASE_URL}?gid=0&single=true&output=csv",
    "stores.csv": f"{BASE_URL}?gid=714623615&single=true&output=csv",
    "sales.csv": f"{BASE_URL}?gid=760830694&single=true&output=csv"
}

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


def download_file(filename, url):
    logging.info(f"Téléchargement de {filename}")

    response = requests.get(url, timeout=30)
    response.raise_for_status()

    file_path = RAW_DIR / filename
    file_path.write_bytes(response.content)

    logging.info(f"Fichier enregistré : {file_path}")

    return file_path


def extract_data():
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    for filename, url in SOURCES.items():
        download_file(filename, url)

    logging.info("Extraction terminée avec succès.")


if __name__ == "__main__":
    extract_data()