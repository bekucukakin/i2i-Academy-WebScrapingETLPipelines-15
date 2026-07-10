import os
from dotenv import load_dotenv

load_dotenv()

POSTGRES_DB = os.getenv("POSTGRES_DB", "book_catalog_etl")
POSTGRES_USER = os.getenv("POSTGRES_USER", "etl_user")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "change_me")
POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_PORT = os.getenv("POSTGRES_PORT", "5432")

BASE_URL = "https://books.toscrape.com"
CATALOGUE_URL = "https://books.toscrape.com/catalogue/page-1.html"
MAX_LISTING_PAGES = 5

REQUEST_DELAY_SECONDS = 1.0
REQUEST_TIMEOUT_SECONDS = 15
MAX_RETRIES = 3
USER_AGENT = "i2i-academy-etl-homework/1.0 (+educational scraping exercise)"
