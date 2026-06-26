"""
db.py — MariaDB helper functions for the menu importer.

All SQL uses parameterised queries (%s placeholders) — no string formatting
into SQL statements.
"""

import logging
import os

import mariadb

logger = logging.getLogger(__name__)


def build_conn_params() -> dict:
    """
    Build a MariaDB connection-parameter dict from environment variables.

    Raises
    ------
    EnvironmentError
        If any required environment variable is missing.
    """
    required = {
        "user": "DATABASE_USER",
        "password": "DATABASE_PASSWORD",
        "host": "DATABASE_HOST",
        "database": "DATABASE_NAME",
    }
    params = {}
    missing = []
    for param_key, env_var in required.items():
        value = os.getenv(env_var)
        if not value:
            missing.append(env_var)
        else:
            params[param_key] = value

    if missing:
        raise EnvironmentError(
            f"Missing required environment variable(s): {', '.join(missing)}"
        )

    return params


def get_connection(conn_params: dict) -> mariadb.Connection:
    """Open and return a MariaDB connection."""
    try:
        conn = mariadb.connect(**conn_params)
        logger.debug("Database connection established")
        return conn
    except mariadb.Error as e:
        raise RuntimeError(f"Failed to connect to MariaDB: {e}") from e


def reset_tables(cursor: mariadb.Cursor) -> None:
    """
    Clear all menu data ready for a fresh import.

    Uses TRUNCATE (not DROP/CREATE) so the schema is preserved.
    Foreign-key checks are disabled briefly to allow truncating the
    parent ``categories`` table while ``menu`` references it.
    """
    logger.info("Resetting menu and categories tables")
    try:
        cursor.execute("SET FOREIGN_KEY_CHECKS = 0")
        cursor.execute("TRUNCATE TABLE menu")
        cursor.execute("TRUNCATE TABLE categories")
        cursor.execute("SET FOREIGN_KEY_CHECKS = 1")
        logger.debug("Tables truncated")
    except mariadb.Error as e:
        cursor.execute("SET FOREIGN_KEY_CHECKS = 1")
        raise RuntimeError(f"Failed to reset tables: {e}") from e


def ensure_tables(cursor: mariadb.Cursor) -> None:
    """
    Create the ``categories`` and ``menu`` tables if they do not already exist.

    Safe to call on every run — uses CREATE TABLE IF NOT EXISTS.
    """
    logger.info("Ensuring database tables exist")
    try:
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS categories (
                id          INT          NOT NULL AUTO_INCREMENT,
                categoryid  VARCHAR(255),
                categoryname VARCHAR(255),
                PRIMARY KEY (id)
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS menu (
                id              INT           NOT NULL AUTO_INCREMENT,
                category        INT,
                itemtitle       VARCHAR(255),
                itemdescription VARCHAR(255),
                price           DOUBLE(6,2),
                PRIMARY KEY (id),
                FOREIGN KEY (category) REFERENCES categories(id)
            )
            """
        )
        logger.debug("Tables ready")
    except mariadb.Error as e:
        raise RuntimeError(f"Failed to ensure tables exist: {e}") from e


def insert_category(cursor: mariadb.Cursor, categoryid: str, categoryname: str) -> int:
    """
    Insert a category row and return its auto-increment ``id``.

    Parameters
    ----------
    cursor : mariadb.Cursor
    categoryid : str
        The HTML element id used as a stable external key.
    categoryname : str
        Human-readable category name.

    Returns
    -------
    int
        The ``id`` of the newly inserted row.
    """
    try:
        cursor.execute(
            "INSERT INTO categories (categoryid, categoryname) VALUES (?, ?)",
            (categoryid, categoryname),
        )
        return cursor.lastrowid
    except mariadb.Error as e:
        raise RuntimeError(
            f"Failed to insert category {categoryid!r}: {e}"
        ) from e


def insert_item(
    cursor: mariadb.Cursor,
    category_id: int,
    title: str,
    description: str,
    price: float,
) -> None:
    """
    Insert a single menu item row.

    Parameters
    ----------
    cursor : mariadb.Cursor
    category_id : int
        Foreign key referencing ``categories.id``.
    title : str
    description : str
    price : float
    """
    try:
        cursor.execute(
            "INSERT INTO menu (category, itemtitle, itemdescription, price)"
            " VALUES (?, ?, ?, ?)",
            (category_id, title, description, price),
        )
    except mariadb.Error as e:
        raise RuntimeError(f"Failed to insert item {title!r}: {e}") from e
