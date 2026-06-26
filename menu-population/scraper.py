"""
scraper.py — scrapes a restaurant menu page and returns structured data.

Targets the indiancity.co.uk page structure, which organises each menu
section as a ``div.row_center_content`` containing an h2 heading and one
or more ``div.restaurant-menu-item`` blocks.

Returns a dict with the shape:
    {
        "categories": [{"categoryid": str, "categoryname": str}, ...],
        "items": [
            {
                "categoryid": str,   # matches a category's categoryid
                "title": str,
                "description": str,
                "price": float,
            },
            ...
        ]
    }
"""

import logging
import re
import unicodedata
from urllib.request import urlopen

from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

# Matches "Side £N.NN / Main £N.NN" (shared section price)
_SIDE_MAIN_PATTERN = re.compile(r"Side\s*[\£\W]([\d.]+).*?Main\s*[\£\W]([\d.]+)", re.IGNORECASE)
# Matches "£N.NN per person" (£ may arrive as a mojibake replacement char)
_PER_PERSON_PATTERN = re.compile(r"[\£\W]([\d.]+)\s+per\s+person", re.IGNORECASE)
# Matches a plain "£N.NN" (or mojibake variant at start of string)
_PLAIN_PRICE_PATTERN = re.compile(r"[\£\W]([\d.]+)")


def _parse_price(raw: str) -> list[tuple[str, float]]:
    """
    Parse a raw price string into one or two (suffix, price) tuples.

    Returns a list so callers can handle single-price and split-price items
    with the same logic.

    Examples
    --------
    "£7.50"                        -> [("", 7.50)]
    "£12.95 per person"            -> [("", 12.95)]
    "Side £7.95 / Main £12.95"     -> [(" (side)", 7.95), (" (main)", 12.95)]
    """
    # Normalise unicode so £ (U+00A3) is handled regardless of encoding issues
    normalised = unicodedata.normalize("NFKD", raw)

    side_main = _SIDE_MAIN_PATTERN.search(normalised)
    if side_main:
        return [
            (" (side)", float(side_main.group(1))),
            (" (main)", float(side_main.group(2))),
        ]

    per_person = _PER_PERSON_PATTERN.search(normalised)
    if per_person:
        return [("", float(per_person.group(1)))]

    plain = _PLAIN_PRICE_PATTERN.search(normalised)
    if plain:
        return [("", float(plain.group(1)))]

    raise ValueError(f"Could not parse price from: {raw!r}")


# Captures an optional trailing parenthetical, e.g. " (Meat or Vegetarian)"
_PAREN_OR_PATTERN = re.compile(r"\(([^)]+\bor\b[^)]+)\)$")


def _split_or_title(title: str) -> list[str]:
    """
    Split a title that contains " or " into two separate titles.

    Handles two forms:
    - Inline:       "Chicken or Lamb Tikka"  -> ["Chicken Tikka", "Lamb Tikka"]
    - Parenthetical: "Samosa (Meat or Vegetarian)"
                                             -> ["Samosa (Meat)", "Samosa (Vegetarian)"]

    If there is no " or ", returns [title] unchanged.
    """
    if " or " not in title:
        return [title]

    # Check for parenthetical form first, e.g. "Samosa (Meat or Vegetarian)"
    paren_match = _PAREN_OR_PATTERN.search(title)
    if paren_match:
        base = title[: paren_match.start()].rstrip()
        options = [opt.strip() for opt in paren_match.group(1).split(" or ")]
        return [f"{base} ({opt})" for opt in options]

    # Inline form: "Chicken or Lamb Tikka Masala"
    words = title.split(" ")
    or_index = words.index("or")

    # First variant: drop "or <second-option>"
    first_words = words[:or_index] + words[or_index + 2 :]
    # Second variant: drop "<first-option> or"
    second_words = words[: or_index - 1] + words[or_index + 1 :]

    return [" ".join(first_words), " ".join(second_words)]


def _slug(text: str) -> str:
    """Generate a URL-safe id slug from a heading string."""
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def scrape_menu(url: str) -> dict:
    """
    Fetch *url* and return structured menu data.

    The page is expected to have the indiancity.co.uk structure:
    each menu section lives in a ``div.row_center_content`` that contains
    an h2 heading plus ``div.restaurant-menu-item`` blocks.

    Parameters
    ----------
    url : str
        URL of the menu page to scrape.

    Returns
    -------
    dict with keys ``categories`` and ``items`` (see module docstring).

    Raises
    ------
    ValueError
        If no menu sections are found on the page.
    """
    logger.info("Fetching menu from %s", url)
    html = urlopen(url)
    soup = BeautifulSoup(html, "html.parser")

    # Each row_center_content block that contains an h2 is a menu section
    section_rows = [
        row
        for row in soup.find_all("div", class_="row_center_content")
        if row.find("h2")
    ]

    if not section_rows:
        raise ValueError("No menu sections (h2 headings) found on the page")

    logger.info("Found %d menu sections", len(section_rows))

    categories = []
    items = []

    for row in section_rows:
        # A section may contain multiple h2 headings (e.g. "Rice & Naan Breads"
        # splits into "Rice" and "Nan Breads" sub-sections). We handle each h2
        # and associate following items with it until the next h2.
        #
        # Strategy: collect all h2 tags and restaurant-menu-item divs in document
        # order, then assign items to the most recently seen h2.

        top_h2 = row.find("h2")
        section_name = top_h2.get_text(strip=True)
        section_id = _slug(section_name)
        logger.debug("Section: id=%s name=%s", section_id, section_name)
        categories.append({"categoryid": section_id, "categoryname": section_name})

        # Detect a shared section-level price in a <strong> tag, e.g.
        # "Side £7.95 / Main £12.95" — used as fallback for items with no
        # individual div.menu-price.
        section_price_variants = None
        strong_tag = row.find("strong")
        if strong_tag:
            shared_raw = strong_tag.get_text(strip=True)
            try:
                parsed = _parse_price(shared_raw)
                if len(parsed) > 1:
                    section_price_variants = parsed
                    logger.debug("  shared section price: %s", shared_raw)
            except ValueError:
                pass

        menu_items = row.find_all("div", class_="restaurant-menu-item")
        logger.debug("  %d items in section", len(menu_items))

        for item_div in menu_items:
            title_tag = item_div.find("div", class_="menu-title")
            if not title_tag:
                continue
            # Title text may be split across multiple spans (e.g. label "(v)")
            raw_title = title_tag.find("span").get_text(strip=True) if title_tag.find("span") else title_tag.get_text(strip=True)

            desc_tag = item_div.find("div", class_="menu-desc")
            description = desc_tag.get_text(strip=True) if desc_tag else ""

            price_tag = item_div.find("div", class_="menu-price")
            if not price_tag:
                if section_price_variants:
                    # Use the shared section price (Side / Main)
                    raw_price = None
                else:
                    logger.warning("No price found for item %r — skipping", raw_title)
                    continue
            else:
                raw_price = price_tag.get_text(strip=True)

            if raw_price is None:
                price_variants = section_price_variants
            else:
                try:
                    price_variants = _parse_price(raw_price)
                except ValueError:
                    logger.warning(
                        "Could not parse price %r for item %r — skipping",
                        raw_price,
                        raw_title,
                    )
                    continue

            titles = _split_or_title(raw_title)

            for title in titles:
                for suffix, price in price_variants:
                    items.append(
                        {
                            "categoryid": section_id,
                            "title": title + suffix,
                            "description": description,
                            "price": price,
                        }
                    )

    logger.info("Scraped %d categories and %d items", len(categories), len(items))
    return {"categories": categories, "items": items}
