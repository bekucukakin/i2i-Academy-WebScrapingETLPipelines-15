import logging
from pathlib import Path

import psycopg2

from src import config

logger = logging.getLogger(__name__)

SCHEMA_PATH = Path(__file__).resolve().parent.parent / "sql" / "schema.sql"

UPSERT_SQL = """
INSERT INTO books (
    upc, product_name, price, availability, stock_count, rating, category, description, product_url, scraped_at
) VALUES (
    %(upc)s, %(product_name)s, %(price)s, %(availability)s, %(stock_count)s, %(rating)s, %(category)s, %(description)s, %(product_url)s, %(scraped_at)s
)
ON CONFLICT (upc)
DO UPDATE SET
    product_name = EXCLUDED.product_name,
    price = EXCLUDED.price,
    availability = EXCLUDED.availability,
    stock_count = EXCLUDED.stock_count,
    rating = EXCLUDED.rating,
    category = EXCLUDED.category,
    description = EXCLUDED.description,
    product_url = EXCLUDED.product_url,
    scraped_at = EXCLUDED.scraped_at
RETURNING (xmax = 0) AS inserted;
"""


def get_connection():
    return psycopg2.connect(
        dbname=config.POSTGRES_DB,
        user=config.POSTGRES_USER,
        password=config.POSTGRES_PASSWORD,
        host=config.POSTGRES_HOST,
        port=config.POSTGRES_PORT,
    )


def ensure_schema(connection) -> None:
    schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")
    with connection.cursor() as cursor:
        cursor.execute(schema_sql)
    connection.commit()


def upsert_books(connection, records: list[dict]) -> dict:
    inserted = 0
    updated = 0

    with connection.cursor() as cursor:
        for record in records:
            # xmax is a PostgreSQL system column; it stays 0 on a freshly inserted row
            cursor.execute(UPSERT_SQL, record)
            was_inserted = cursor.fetchone()[0]
            if was_inserted:
                inserted += 1
            else:
                updated += 1

    connection.commit()
    return {"inserted": inserted, "updated": updated}
