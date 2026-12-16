"""Singleton Design Pattern implementation (Creational - Lecture 9).

Provides:
- DatabaseManager: Thread-safe Singleton managing SQLite schema initialization,
  WAL/foreign-key configuration, and connection factory methods.
- AppConfig: Thread-safe Singleton holding global platform business rules and
  non-functional security/pricing thresholds.
"""

from __future__ import annotations

import os
import sqlite3
import threading
from contextlib import contextmanager
from typing import Iterator, Optional


class AppConfig:
    """Singleton holding centralized application configuration & business rules."""

    _instance: Optional["AppConfig"] = None
    _lock = threading.Lock()

    def __new__(cls) -> "AppConfig":
        raise RuntimeError("Use AppConfig.get_instance() instead of direct instantiation.")

    def _init_defaults(self) -> None:
        self.app_name: str = "FreshCart"
        self.vat_rate: float = 0.14  # 14% VAT in Egypt
        self.delivery_fee: float = 25.00
        self.free_delivery_threshold: float = 400.00
        self.max_failed_login_attempts: int = 5  # NFR-9
        self.lockout_minutes: int = 15  # NFR-9
        self.session_timeout_minutes: int = 30  # NFR-10
        self.otp_expiry_minutes: int = 10  # FR-2
        self.currency_code: str = "EGP"

    @classmethod
    def get_instance(cls) -> "AppConfig":
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    inst = object.__new__(cls)
                    inst._init_defaults()
                    cls._instance = inst
        return cls._instance


class DatabaseManager:
    """Thread-safe Singleton managing database path, schema DDL, and connections."""

    _instance: Optional["DatabaseManager"] = None
    _lock = threading.Lock()

    def __new__(cls) -> "DatabaseManager":
        raise RuntimeError("Use DatabaseManager.get_instance() instead of direct instantiation.")

    def _configure(self, db_path: str) -> None:
        self.db_path = db_path
        db_dir = os.path.dirname(os.path.abspath(db_path))
        if db_dir and not os.path.exists(db_dir):
            os.makedirs(db_dir, exist_ok=True)

    @classmethod
    def get_instance(cls, db_path: Optional[str] = None) -> "DatabaseManager":
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    default_path = os.path.join(
                        os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
                        "freshcart.db",
                    )
                    inst = object.__new__(cls)
                    inst._configure(db_path or default_path)
                    cls._instance = inst
        elif db_path is not None and os.path.abspath(db_path) != os.path.abspath(cls._instance.db_path):
            with cls._lock:
                cls._instance._configure(db_path)
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        """Reset Singleton reference (used exclusively by isolated test fixtures)."""
        with cls._lock:
            cls._instance = None

    def get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    @contextmanager
    def transaction(self) -> Iterator[sqlite3.Connection]:
        conn = self.get_connection()
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def initialize_schema(self, schema_sql_path: Optional[str] = None) -> None:
        if schema_sql_path is None:
            schema_sql_path = os.path.join(
                os.path.dirname(os.path.dirname(__file__)),
                "database",
                "schema_sqlite.sql",
            )
        with open(schema_sql_path, "r", encoding="utf-8") as f:
            ddl = f.read()
        conn = self.get_connection()
        try:
            conn.executescript(ddl)
            conn.commit()
        finally:
            conn.close()
