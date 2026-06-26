"""
main.py — CLI entry point for the menu scraper/importer.

Usage
-----
    python main.py --url https://example.com/our-menu/

The URL can also be supplied via the MENU_URL environment variable:

    MENU_URL=https://example.com/our-menu/ python main.py

Database credentials are read exclusively from environment variables:
    DATABASE_USER, DATABASE_PASSWORD, DATABASE_HOST, DATABASE_NAME

Exit codes
----------
    0 — success
    1 — failure (error logged to stderr)
"""

import argparse
import logging
import os
import sys

import db
import scraper


def _configure_logging() -> None:
    level_name = os.getenv("LOG_LEVEL", "INFO").upper()
    level = getattr(logging, level_name, logging.INFO)
    logging.basicConfig(
        level=level,
        format="%(asctime)s %(levelname)-8s %(name)s — %(message)s",
        datefmt="%Y-%m-%dT%H:%M:%S",
        stream=sys.stdout,
    )


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Scrape a restaurant menu page and import it into MariaDB."
    )
    parser.add_argument(
        "--url",
        default=os.getenv("MENU_URL"),
        help="URL of the menu page to scrape (or set MENU_URL env var).",
    )
    return parser.parse_args()


def main() -> None:
    _configure_logging()
    logger = logging.getLogger(__name__)

    args = _parse_args()
    if not args.url:
        logger.error(
            "No URL provided. Pass --url <url> or set the MENU_URL environment variable."
        )
        sys.exit(1)

    try:
        conn_params = db.build_conn_params()
    except EnvironmentError as e:
        logger.error("%s", e)
        sys.exit(1)

    try:
        menu_data = scraper.scrape_menu(args.url)
    except Exception as e:
        logger.error("Scraping failed: %s", e)
        sys.exit(1)

    try:
        conn = db.get_connection(conn_params)
        cursor = conn.cursor()

        db.ensure_tables(cursor)
        conn.commit()

        db.reset_tables(cursor)
        conn.commit()

        for category in menu_data["categories"]:
            cat_id = db.insert_category(
                cursor,
                category["categoryid"],
                category["categoryname"],
            )
            # Map the scraped categoryid string -> DB integer id for item inserts
            category["_db_id"] = cat_id

        conn.commit()

        # Build a lookup: scraped categoryid string -> DB integer id
        cat_id_map = {
            cat["categoryid"]: cat["_db_id"] for cat in menu_data["categories"]
        }

        for item in menu_data["items"]:
            db.insert_item(
                cursor,
                cat_id_map[item["categoryid"]],
                item["title"],
                item["description"],
                item["price"],
            )

        conn.commit()
        cursor.close()
        conn.close()

    except Exception as e:
        logger.error("Database import failed: %s", e)
        sys.exit(1)

    category_count = len(menu_data["categories"])
    item_count = len(menu_data["items"])
    logger.info(
        "Import complete — %d categories, %d items inserted.",
        category_count,
        item_count,
    )


if __name__ == "__main__":
    main()
