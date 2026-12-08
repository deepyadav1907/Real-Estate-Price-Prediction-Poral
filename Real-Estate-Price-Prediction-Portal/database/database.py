import sqlite3
import os

def get_connection():
    """
    Creates and returns a connection to the SQLite database.
    """

    # Project root directory
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    # Database path
    db_path = os.path.join(base_dir, "database", "real_estate.db")

    print("=" * 60)
    print("DATABASE FILE USED:")
    print(db_path)
    print("=" * 60)

    # Connect to SQLite
    connection = sqlite3.connect(db_path)

    # Return rows like dictionaries
    connection.row_factory = sqlite3.Row

    return connection