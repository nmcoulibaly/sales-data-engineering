import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "data" / "processed" / "sales.db"
SCHEMA_PATH = BASE_DIR / "sql" / "schema.sql"

def init_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DB_PATH)

    try:
        connection.execute("PRAGMA foreign_keys = ON")
        schema = SCHEMA_PATH.read_text(encoding="utf-8")

        connection.executescript(schema)
        connection.commit()

        print("Base de données initialisées avec succès.")
        print(f"Emplacement: {DB_PATH}")

    finally:
        connection.close()

if __name__ == "__main__":
    init_db()


