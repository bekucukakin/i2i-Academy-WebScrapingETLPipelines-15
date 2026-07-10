# i2i Academy — Web Scraping & ETL Pipelines

A Python ETL pipeline that scrapes book data from [books.toscrape.com](https://books.toscrape.com), cleans it with pandas, and loads it into a PostgreSQL database running in Docker.

## Overview

The pipeline is divided into three stages:

1. **Extract** — `src/scraper.py` collects book listings such as name, price, availability and rating from the catalogue pages. It then visits each book's detail page to collect its UPC, category, description and stock count.
2. **Transform** — `src/transformer.py` loads the raw records into a pandas DataFrame, converts prices and stock counts to numeric values, maps star-rating class names to numbers, handles missing values and adds a UTC execution timestamp.
3. **Load** — `src/database.py` writes the cleaned records into PostgreSQL using `ON CONFLICT ... DO UPDATE`. Each book is matched by its UPC, so existing rows are updated instead of duplicated.

books.toscrape.com was chosen because it is a public website created for web scraping practice and does not define any restrictions through a robots.txt file.

## Project structure

```text
├── src/
│   ├── __init__.py
│   ├── config.py
│   ├── scraper.py
│   ├── transformer.py
│   ├── database.py
│   └── main.py
├── sql/
│   └── schema.sql
├── tests/
│   ├── __init__.py
│   └── test_transformer.py
├── .env.example
├── .gitignore
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Requirements

- Python 3.10 or newer
- Docker
- Docker Compose

## Setup

1. Create and activate a virtual environment:

   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

2. Install the dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Create the local environment file and update the values if needed:

   ```bash
   cp .env.example .env
   ```

4. Start PostgreSQL:

   ```bash
   docker compose up -d
   ```

## Running the pipeline

```bash
python -m src.main
```

Each execution prints a summary showing how many rows were scraped, transformed, inserted, updated and skipped.

## Inspecting the database

Connect to the running PostgreSQL container:

```bash
docker exec -it etl_postgres psql -U etl_user -d book_catalog_etl
```

Example queries:

```sql
SELECT COUNT(*) FROM books;

SELECT
    upc,
    product_name,
    price,
    availability,
    stock_count,
    rating,
    category
FROM books
LIMIT 5;

\d books
\q
```

## Running the tests

```bash
pytest -v
```

## Idempotency

Each record is upserted using the book's UPC as the unique key. Running the pipeline multiple times does not create duplicate rows because matching records are updated.

## Resetting the database

```bash
docker compose down -v
docker compose up -d
```

The `-v` option removes the existing PostgreSQL data volume, so use it only when a clean database reset is needed.
