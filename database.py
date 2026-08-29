import sqlite3
import logging
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime
from config import (
    DB_NAME, 
    DEFAULT_USER_OTP_REWARD, 
    DEFAULT_JOINING_BONUS, 
    DEFAULT_COUNTRIES, 
    DEFAULT_SERVICES,
    MAX_RANGES_PER_COUNTRY
)

logger = logging.getLogger("DatabaseEngine")

class Database:
    """
    =============================================================================
    MASTER SQLITE DATABASE MANAGEMENT ENGINE
    Handles Users, Transactions, One-Time Force Join Status, Custom Country Rates,
    Service Toggles, Admin Configurations, and Range/Prefix Registries.
    =============================================================================
    """

    def __init__(self, db_path: str = DB_NAME):
        self.db_path = db_path
        self.init_db()

    def get_connection(self) -> sqlite3.Connection:
        """Creates a thread-safe SQLite connection with dictionary-like row factory."""
        conn = sqlite3.connect(self.db_path, timeout=30.0, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        return conn

    def init_db(self) -> None:
        """Initializes database schema and default dynamic tables."""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()

                # ---------------------------------------------------------------
                # 👤 USER PROFILES TABLE
                # ---------------------------------------------------------------
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS users (
                        user_id INTEGER PRIMARY KEY,
                        username TEXT,
                        first_name TEXT,
                        balance REAL DEFAULT 0.0,
                        todays_earning REAL DEFAULT 0.0,
                        total_earning REAL DEFAULT 0.0,
                        has_joined_channels INTEGER DEFAULT 0,
                        joined_date TEXT,
                        last_active TEXT,
                        is_banned INTEGER DEFAULT 0
                    )
                """)

                # ---------------------------------------------------------------
                # 🌍 COUNTRY & RATE MANAGEMENT TABLE
                # ---------------------------------------------------------------
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS country_rates (
                        country_code TEXT PRIMARY KEY,
                        country_name TEXT,
                        flag TEXT,
                        reward_rate REAL,
                        is_active INTEGER DEFAULT 1
                    )
                """)

                # ---------------------------------------------------------------
                # 📶 SERVICE TOGGLES TABLE
                # ---------------------------------------------------------------
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS services (
                        service_key TEXT PRIMARY KEY,
                        service_name TEXT,
                        icon TEXT,
                        is_active INTEGER DEFAULT 1
                    )
                """)

                # ---------------------------------------------------------------
                # 🎯 COUNTRY RANGES & PREFIXES TABLE
                # ---------------------------------------------------------------
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS country_ranges (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        country_code TEXT,
                        range_prefix TEXT,
                        added_date TEXT,
                        FOREIGN KEY (country_code) REFERENCES country_rates (country_code)
                    )
                """)

                # ---------------------------------------------------------------
                # ⚙️ ADMIN GLOBAL SETTINGS TABLE
                # ---------------------------------------------------------------
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS admin_settings (
                        setting_key TEXT PRIMARY KEY,
                        setting_value TEXT
                    )
                """)

                # ---------------------------------------------------------------
                # 📜 OTP & TRANSACTIONS LOG TABLE
                # ---------------------------------------------------------------
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS transactions (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_id INTEGER,
                        service_name TEXT,
                        country_code TEXT,
                        phone_number TEXT,
                        otp_code TEXT,
                        reward_amount REAL,
                        timestamp TEXT,
                        FOREIGN KEY (user_id) REFERENCES users (user_id)
                    )
                """)

                conn.commit()
                self._seed_default_data(cursor)
                conn.commit()
                logger.info("✅ Database schema initialized successfully.")
        except Exception as e:
            logger.error(f"❌ Database initialization failed: {e}")

    def _seed_default_data(self, cursor: sqlite3.Cursor) -> None:
        """Seeds default countries and services if tables are empty."""
        cursor.execute("SELECT COUNT(*) FROM country_rates")
        if cursor.fetchone()[0] == 0:
            for country in DEFAULT_COUNTRIES:
                cursor.execute("""
                    INSERT OR IGNORE INTO country_rates (country_code, country_name, flag, reward_rate, is_active)
                    VALUES (?, ?, ?, ?, ?)
                """, (country["code"], country["name"], country["flag"], country["reward"], 1))

        cursor.execute("SELECT COUNT(*) FROM services")
        if cursor.fetchone()[0] == 0:
            for service in DEFAULT_SERVICES:
                cursor.execute("""
                    INSERT OR IGNORE INTO services (service_key, service_name, icon, is_active)
                    VALUES (?, ?, ?, ?)
                """, (service["key"], service["name"], service["icon"], 1))

    # =========================================================================
    # 👤 USER MANAGEMENT ENGINE
    # =========================================================================
    def register_or_get_user(self, user_id: int, username: str, first_name: str) -> Dict[str, Any]:
        """Registers a new user or retrieves existing user data."""
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
            user = cursor.fetchone()

            if not user:
                cursor.execute("""
                    INSERT INTO users (user_id, username, first_name, balance, joined_date, last_active)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (user_id, username or "", first_name or "", DEFAULT_JOINING_BONUS, now, now))
                conn.commit()
                cursor.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
                user = cursor.fetchone()
            else:
                cursor.execute("UPDATE users SET last_active = ?, username = ?, first_name = ? WHERE user_id = ?", 
                               (now, username or "", first_name or "", user_id))
                conn.commit()

            return dict(user)

    def set_force_join_complete(self, user_id: int) -> None:
        """Marks that user has permanently completed mandatory channel join (One-time only)."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE users SET has_joined_channels = 1 WHERE user_id = ?", (user_id,))
            conn.commit()

    def has_joined_force_channels(self, user_id: int) -> bool:
        """Checks if user has already passed force join verification."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT has_joined_channels FROM users WHERE user_id = ?", (user_id,))
            row = cursor.fetchone()
            return bool(row[0]) if row else False

    def update_user_balance(self, user_id: int, amount: float, operation: str = "ADD") -> float:
        """Adds or cuts balance directly for a user (Admin & Reward System)."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT balance, todays_earning, total_earning FROM users WHERE user_id = ?", (user_id,))
            row = cursor.fetchone()
            if not row:
                return 0.0

            current_bal = row["balance"]
            todays_earn = row["todays_earning"]
            total_earn = row["total_earning"]

            if operation.upper() == "ADD":
                new_bal = current_bal + amount
                todays_earn += amount
                total_earn += amount
            elif operation.upper() == "CUT":
                new_bal = max(0.0, current_bal - amount)
            else:
                new_bal = amount

            cursor.execute("""
                UPDATE users 
                SET balance = ?, todays_earning = ?, total_earning = ? 
                WHERE user_id = ?
            """, (new_bal, todays_earn, total_earn, user_id))
            conn.commit()
            return new_bal

    def get_all_user_ids(self) -> List[int]:
        """Returns a list of all registered Telegram user IDs for mass broadcasting."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT user_id FROM users WHERE is_banned = 0")
            return [row["user_id"] for row in cursor.fetchall()]

    # =========================================================================
    # 🌍 COUNTRY, SERVICE & RANGE MANAGEMENT
    # =========================================================================
    def get_active_countries(self) -> List[Dict[str, Any]]:
        """Retrieves all active countries with custom reward rates."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM country_rates WHERE is_active = 1")
            return [dict(row) for row in cursor.fetchall()]

    def set_country_rate(self, country_code: str, rate: float) -> None:
        """Updates specific reward rate for a country."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE country_rates SET reward_rate = ? WHERE country_code = ?", (rate, country_code))
            conn.commit()

    def add_country_range(self, country_code: str, range_prefix: str) -> bool:
        """Adds a range/prefix for a specific country."""
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM country_ranges WHERE country_code = ?", (country_code,))
            if cursor.fetchone()[0] >= MAX_RANGES_PER_COUNTRY:
                return False

            cursor.execute("""
                INSERT INTO country_ranges (country_code, range_prefix, added_date)
                VALUES (?, ?, ?)
            """, (country_code, range_prefix, now))
            conn.commit()
            return True

    def remove_country_range(self, range_id: int) -> None:
        """Deletes a range/prefix by ID."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM country_ranges WHERE id = ?", (range_id,))
            conn.commit()

    def get_country_ranges(self, country_code: str) -> List[Dict[str, Any]]:
        """Retrieves all registered range prefixes for a country."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM country_ranges WHERE country_code = ?", (country_code,))
            return [dict(row) for row in cursor.fetchall()]

    # =========================================================================
    # ⚙️ DYNAMIC ADMIN SETTINGS & TOGGLES
    # =========================================================================
    def set_setting(self, key: str, value: str) -> None:
        """Sets an admin configuration key-value pair."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO admin_settings (setting_key, setting_value)
                VALUES (?, ?)
                ON CONFLICT(setting_key) DO UPDATE SET setting_value = excluded.setting_value
            """, (key, str(value)))
            conn.commit()

    def get_setting(self, key: str, default: str = "") -> str:
        """Gets an admin configuration setting."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT setting_value FROM admin_settings WHERE setting_key = ?", (key,))
            row = cursor.fetchone()
            return row["setting_value"] if row else default

    # =========================================================================
    # 📜 TRANSACTION LOGGING
    # =========================================================================
    def log_transaction(self, user_id: int, service: str, country: str, phone: str, otp: str, reward: float) -> None:
        """Logs completed OTP verification transaction."""
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO transactions (user_id, service_name, country_code, phone_number, otp_code, reward_amount, timestamp)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (user_id, service, country, phone, otp, reward, now))
            conn.commit()

# Initialize global database singleton instance
db = Database()
        
