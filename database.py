import sqlite3
from sqlite3 import Connection
from config import DATABASE_PATH, SCHEMA_PATH

def get_connection() -> Connection:
    """Create and return a SQLite database connection."""
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection

def create_tables() -> None:
    """Create database tables using the SQL schema file."""
    with open(SCHEMA_PATH, "r", encoding="utf-8") as file:
        schema = file.read()
    with get_connection() as connection:
        connection.executescript(schema)
        connection.commit()
