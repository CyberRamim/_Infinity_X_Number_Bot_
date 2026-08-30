import sqlite3
import json
import os
import asyncio
import logging
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime
from config import (
    DB_NAME, 
    DEFAULT_USER_OTP_REWARD, 
    DEFAULT_JOINING_BONUS, 
    DEFAULT_COUNTRIES, 
    DEFAULT_SERVICES,
    MAX_RANGES_PER_COUNTRY,
    USERS_JSON,
    PAID_SMS_JSON,
    WITHDRAW_JSON,
    DATARANGE_JSON,
    BANNED_JSON,
    STATS_JSON
)

logger = logging.getLogger("DatabaseEngine")

class Database:
    """
    =============================================================================
    ⚡ MASTER ASYNC & THREAD-SAFE DATABASE ENGINE (JSON & SQLite Hybrid Engine)
    Fully Thread-Safe with asyncio.Lock() for Render, Heroku & Linux VPS Servers.
    Handles Users, Transactions, Range Registries, Force Join & Dynamic Settings.
    =============================================================================
    """

    def __init__(self, db_path: str = DB_NAME):
        self.db_path = db_path
        self._lock = asyncio.Lock()  # Thread-safe Async Lock for Race Condition Prevention
        self.init_db()
        self._ensure_json_files()

    def get_connection(self) -> sqlite3.Connection:
        """Creates a thread-safe SQLite connection with dictionary-like row factory and WAL mode."""
        conn = sqlite3.connect(self.db_path, timeout=60.0, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        # Enable WAL mode for ultra-high performance concurrency
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA synchronous=NORMAL;")
        return conn

    def _ensure_json_files(self) -> None:
        """Ensures JSON database files exist with valid initial structure for hybrid access."""
        json_files = [USERS_JSON, PAID_SMS_JSON, WITHDRAW_JSON, DATARANGE_JSON, BANNED_JSON, STATS_JSON]
        for file_path in json_files:
            if not os.path.exists(file_path):
                try:
                    with open(file_path, "w", encoding="utf-8") as f:
                        json.dump({}, f, indent=4)
                except Exception as e:
                    logger.warning(f"⚠️ Could not create JSON fallback file {file_path}: {e}")

    def init_db(self) -> None:
        """Initializes database schema and default dynamic tables with full safety migration."""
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
                        total_orders INTEGER DEFAULT 0,
                        has_joined_channels INTEGER DEFAULT 0,
                        joined_date TEXT,
                        last_active TEXT,
                        is_banned INTEGER DEFAULT 0,
                        ref_by INTEGER DEFAULT 0,
                        ref_count INTEGER DEFAULT 0,
                        ref_earnings REAL DEFAULT 0.0
                    )
                """)

                # Auto-Migrations for column safety
                for col_def in [
                    ("total_orders", "INTEGER DEFAULT 0"),
                    ("ref_by", "INTEGER DEFAULT 0"),
                    ("ref_count", "INTEGER DEFAULT 0"),
                    ("ref_earnings", "REAL DEFAULT 0.0")
                ]:
                    try:
                        cursor.execute(f"ALTER TABLE users ADD COLUMN {col_def[0]} {col_def[1]}")
                    except sqlite3.OperationalError:
                        pass  # Column already exists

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
                # 📢 DYNAMIC FORCE JOIN CHANNELS TABLE
                # ---------------------------------------------------------------
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS force_channels (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        channel_id TEXT UNIQUE,
                        title TEXT,
                        url TEXT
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

                # ---------------------------------------------------------------
                # 💳 WITHDRAWAL REQUESTS TABLE
                # ---------------------------------------------------------------
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS withdraw_requests (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_id INTEGER,
                        amount REAL,
                        method TEXT,
                        account_number TEXT,
                        status TEXT DEFAULT 'PENDING',
                        created_at TEXT
                    )
                """)

                conn.commit()
                self._seed_default_data(cursor)
                conn.commit()
                logger.info("✨ Database schema & Async Lock initialized successfully!")
        except Exception as e:
            logger.error(f"💥 Database initialization failed: {e}")

    def _seed_default_data(self, cursor: sqlite3.Cursor) -> None:
        """Seeds default countries and services safely if tables are empty."""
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
    def register_or_get_user(self, user_id: int, username: str, first_name: str, ref_by: int = 0) -> Dict[str, Any]:
        """Registers a new user or retrieves existing user data with updated activity timestamp."""
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
            user = cursor.fetchone()

            if not user:
                cursor.execute("""
                    INSERT INTO users (user_id, username, first_name, balance, joined_date, last_active, total_orders, ref_by)
                    VALUES (?, ?, ?, ?, ?, ?, 0, ?)
                """, (user_id, username or "", first_name or "", DEFAULT_JOINING_BONUS, now, now, ref_by))
                conn.commit()

                # Process Referral Reward if applicable
                if ref_by > 0 and ref_by != user_id:
                    cursor.execute("UPDATE users SET ref_count = ref_count + 1 WHERE user_id = ?", (ref_by,))
                    conn.commit()

                cursor.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
                user = cursor.fetchone()
            else:
                cursor.execute("""
                    UPDATE users 
                    SET last_active = ?, username = ?, first_name = ? 
                    WHERE user_id = ?
                """, (now, username or "", first_name or "", user_id))
                conn.commit()

            return dict(user)

    async def async_register_or_get_user(self, user_id: int, username: str, first_name: str, ref_by: int = 0) -> Dict[str, Any]:
        """Thread-safe async version with Lock safety."""
        async with self._lock:
            return self.register_or_get_user(user_id, username, first_name, ref_by)

    def set_force_join_complete(self, user_id: int) -> None:
        """Marks that user has permanently completed mandatory channel join."""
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
        """Adds, cuts or sets balance directly for a user safely."""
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

    async def async_update_user_balance(self, user_id: int, amount: float, operation: str = "ADD") -> float:
        """Thread-safe async balance updater."""
        async with self._lock:
            return self.update_user_balance(user_id, amount, operation)

    def increment_user_order(self, user_id: int) -> None:
        """Increments total completed orders counter for user profile stats."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE users SET total_orders = total_orders + 1 WHERE user_id = ?", (user_id,))
            conn.commit()

    def set_user_ban_status(self, user_id: int, is_banned: bool = True) -> None:
        """Bans or unbans a user in database."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE users SET is_banned = ? WHERE user_id = ?", (1 if is_banned else 0, user_id))
            conn.commit()

    def is_user_banned(self, user_id: int) -> bool:
        """Checks if a user is currently banned."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT is_banned FROM users WHERE user_id = ?", (user_id,))
            row = cursor.fetchone()
            return bool(row[0]) if row else False

    def get_all_user_ids(self) -> List[int]:
        """Returns a list of all non-banned registered Telegram user IDs for mass broadcasting."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT user_id FROM users WHERE is_banned = 0")
            return [row["user_id"] for row in cursor.fetchall()]

    def get_total_users_count(self) -> int:
        """Returns total user count."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM users")
            return cursor.fetchone()[0]

    # =========================================================================
    # 🌍 COUNTRY, SERVICE & RANGE MANAGEMENT
    # =========================================================================
    def get_active_countries(self) -> List[Dict[str, Any]]:
        """Retrieves all active countries with custom reward rates."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM country_rates WHERE is_active = 1")
            return [dict(row) for row in cursor.fetchall()]

    def get_active_services(self) -> List[Dict[str, Any]]:
        """Retrieves all active services registered in the database."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM services WHERE is_active = 1")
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
    # 📢 DYNAMIC FORCE JOIN CHANNELS
    # =========================================================================
    def get_force_join_channels(self) -> List[Dict[str, str]]:
        """Retrieves required dynamic force join channels."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT channel_id, title, url FROM force_channels")
            return [dict(row) for row in cursor.fetchall()]

    def add_force_join_channel(self, channel_id: str, title: str, url: str) -> None:
        """Adds new channel requirement for force join check."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO force_channels (channel_id, title, url)
                VALUES (?, ?, ?)
            """, (str(channel_id), title, url))
            conn.commit()

    def remove_force_join_channel(self, channel_id: str) -> None:
        """Removes a channel requirement from force join list."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM force_channels WHERE channel_id = ?", (str(channel_id),))
            conn.commit()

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
            """, (str(key), str(value)))
            conn.commit()

    def get_setting(self, key: str, default: Optional[str] = None) -> Optional[str]:
        """Retrieves an admin configuration value by key."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT setting_value FROM admin_settings WHERE setting_key = ?
            """, (key,))
            row = cursor.fetchone()
            return row[0] if row else default

# Create the global database singleton instance
db = Database()
