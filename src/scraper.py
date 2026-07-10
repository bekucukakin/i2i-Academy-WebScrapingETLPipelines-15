import time
import logging
from urllib.parse import urljoin
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup

from src import config

logger = logging.getLogger(__name__)

RATING_WORDS = {"One", "Two", "Three", "Four", "Five"}


def is_scraping_allowed(url: str) -> bool:
    parser = RobotFileParser()
    parser.set_url(urljoin(url, "/robots.txt"))
    try:
        parser.read()
        return parser.can_fetch(config.USER_AGENT, url)
    except Exception as error:
        logger.warning("robots.txt could not be checked: %s", error)
        return False


def fetch_html(url: str) -> str:
    headers = {"User-Agent": config.USER_AGENT}
    last_error = None
    for attempt in range(1, config.MAX_RETRIES + 1):
        try:
            response = requests.get(url, headers=headers, timeout=config.REQUEST_TIMEOUT_SECONDS)
            response.raise_for_status()
            return response.text
        except requests.RequestException as error:
            last_error = error
            logger.warning("request failed (attempt %s/%s) for %s: %s", attempt, config.MAX_RETRIES, url, error)
            time.sleep(config.REQUEST_DELAY_SECONDS * attempt)
    raise RuntimeError(f"could not fetch {url}: {last_error}")


def parse_listing_card(card, current_url: str) -> dict:
    link_tag = card.select_one("h3 a")
    price_tag = card.select_one("p.price_color")
    availability_tag = card.select_one("p.instock.availability")
    rating_tag = card.select_one("p.star-rating")

    rating_word = None
    if rating_tag:
        rating_classes = rating_tag.get("class", [])
        rating_word = next((c for c in rating_classes if c in RATING_WORDS), None)

    return {
        "product_name": link_tag.get("title", "").strip() if link_tag else None,
        "price_raw": price_tag.get_text(strip=True) if price_tag else None,
        "availability_raw": availability_tag.get_text(strip=True) if availability_tag else None,
        "rating_raw": rating_word,
        "product_url": urljoin(current_url, link_tag["href"]) if link_tag else None,
    }


def get_next_listing_url(soup: BeautifulSoup, current_url: str) -> str | None:
    next_tag = soup.select_one("li.next a")
    if next_tag and next_tag.get("href"):
        return urljoin(current_url, next_tag["href"])
    return None


def parse_detail_page(html: str) -> dict:
    soup = BeautifulSoup(html, "html.parser")

    product_info = {}
    for row in soup.select("table.table-striped tr"):
        header = row.find("th")
        value = row.find("td")
        if header and value:
            product_info[header.get_text(strip=True)] = value.get_text(strip=True)

    breadcrumb_links = soup.select("ul.breadcrumb li a")
    category = breadcrumb_links[-1].get_text(strip=True) if breadcrumb_links else None

    description_heading = soup.select_one("#product_description")
    description_tag = description_heading.find_next_sibling("p") if description_heading else None
    description = description_tag.get_text(strip=True) if description_tag else None

    return {
        "upc": product_info.get("UPC"),
        "detail_availability_raw": product_info.get("Availability"),
        "category": category,
        "description": description,
    }


def scrape_catalogue() -> list[dict]:
    start_url = config.CATALOGUE_URL

    if not is_scraping_allowed(start_url):
        raise PermissionError(f"robots.txt disallows scraping {start_url}")

    listing_records = []
    current_url = start_url
    page_number = 1

    while current_url and page_number <= config.MAX_LISTING_PAGES:
        logger.info("fetching listing page %s: %s", page_number, current_url)
        html = fetch_html(current_url)
        soup = BeautifulSoup(html, "html.parser")

        for card in soup.select("article.product_pod"):
            listing_records.append(parse_listing_card(card, current_url))

        current_url = get_next_listing_url(soup, current_url)
        page_number += 1
        time.sleep(config.REQUEST_DELAY_SECONDS)

    logger.info("collected %s listing rows, fetching detail pages now", len(listing_records))

    full_records = []
    for record in listing_records:
        if not record["product_url"]:
            continue
        detail_html = fetch_html(record["product_url"])
        detail_fields = parse_detail_page(detail_html)
        full_records.append({**record, **detail_fields})
        time.sleep(config.REQUEST_DELAY_SECONDS)

    return full_records
