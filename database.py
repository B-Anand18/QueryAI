import sqlite3
from typing import Optional

class Database:
    def __init__(self, db_path: str = "countries.db"):
        self.db_path = db_path
        self._init_db()
    
    def _init_db(self):
        """Initialize database with countries table"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS countries (
                    country TEXT PRIMARY KEY,
                    capital TEXT NOT NULL
                )
            """)
            # Add some initial data
            initial_data = [
                ("France", "Paris"),
                ("Germany", "Berlin"),
                ("Japan", "Tokyo"),
                ("Brazil", "Brasília")
            ]
            conn.executemany("INSERT OR IGNORE INTO countries VALUES (?, ?)", initial_data)
    
    def get_capital(self, country: str) -> Optional[str]:
        """Get capital for a country"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("SELECT capital FROM countries WHERE LOWER(country) = LOWER(?)", (country,))
            result = cursor.fetchone()
            return result[0] if result else None
    
    def save_country_capital(self, country: str, capital: str):
        """Save new country-capital pair"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("INSERT OR REPLACE INTO countries VALUES (?, ?)", (country, capital))