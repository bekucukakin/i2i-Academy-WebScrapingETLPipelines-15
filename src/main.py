import logging

from src import database, scraper, transformer

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("pipeline.log"),
    ],
)

logger = logging.getLogger(__name__)


def run() -> None:
    raw_records = scraper.scrape_catalogue()
    scraped_count = len(raw_records)

    df = transformer.build_dataframe(raw_records)
    transformed_count = len(df)

    if df.empty:
        logger.warning("no valid records were available for loading")
        return

    logger.info("column dtypes after transformation:\n%s", df.dtypes)

    records_df = df.astype(object).where(df.notna(), None)
    records = records_df.to_dict(orient="records")

    connection = database.get_connection()
    try:
        database.ensure_schema(connection)
        stats = database.upsert_books(connection, records)
    finally:
        connection.close()

    skipped_count = scraped_count - transformed_count

    logger.info("Scraped rows     : %s", scraped_count)
    logger.info("Transformed rows : %s", transformed_count)
    logger.info("Inserted rows    : %s", stats["inserted"])
    logger.info("Updated rows     : %s", stats["updated"])
    logger.info("Skipped rows     : %s", skipped_count)


if __name__ == "__main__":
    run()
