"""
Database connection manager.
Supports SQLite (built-in), PostgreSQL (psycopg2), MySQL (mysql-connector-python).
"""

import json
import os
import sqlite3
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple


class DatabaseConnection:
    """Unified database connection wrapper."""

    def __init__(self, db_type: str, config: Dict[str, Any]):
        self.db_type = db_type.lower()
        self.config = config
        self._connection = None
        self._connect()

    def _connect(self):
        """Establish database connection based on type."""
        if self.db_type == "sqlite":
            db_path = self.config.get("path", ":memory:")
            self._connection = sqlite3.connect(db_path)
            self._connection.row_factory = sqlite3.Row
        elif self.db_type == "postgresql":
            try:
                import psycopg2
                self._connection = psycopg2.connect(
                    host=self.config.get("host", "localhost"),
                    port=self.config.get("port", 5432),
                    database=self.config.get("database", "postgres"),
                    user=self.config.get("user", "postgres"),
                    password=self.config.get("password", ""),
                )
            except ImportError:
                raise RuntimeError(
                    "PostgreSQL support requires 'psycopg2-binary'. "
                    "Install it with: pip install psycopg2-binary"
                )
        elif self.db_type == "mysql":
            try:
                import mysql.connector
                self._connection = mysql.connector.connect(
                    host=self.config.get("host", "localhost"),
                    port=self.config.get("port", 3306),
                    database=self.config.get("database", "mysql"),
                    user=self.config.get("user", "root"),
                    password=self.config.get("password", ""),
                )
            except ImportError:
                raise RuntimeError(
                    "MySQL support requires 'mysql-connector-python'. "
                    "Install it with: pip install mysql-connector-python"
                )
        else:
            raise ValueError(f"Unsupported database type: {self.db_type}")

    def execute(self, sql: str, params: Optional[Tuple] = None) -> Any:
        """Execute a SQL statement and return results."""
        cursor = self._connection.cursor()
        try:
            if params:
                cursor.execute(sql, params)
            else:
                cursor.execute(sql)

            if sql.strip().upper().startswith(("SELECT", "SHOW", "DESCRIBE", "PRAGMA", "EXPLAIN")):
                columns = [desc[0] for desc in cursor.description] if cursor.description else []
                rows = cursor.fetchall()
                return {"columns": columns, "rows": rows}
            else:
                self._connection.commit()
                return {"affected_rows": cursor.rowcount, "last_id": getattr(cursor, "lastrowid", None)}
        except Exception as e:
            self._connection.rollback()
            raise e
        finally:
            cursor.close()

    def get_tables(self) -> List[Dict[str, str]]:
        """Get list of all tables in the database."""
        if self.db_type == "sqlite":
            result = self.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")
            return [{"name": row[0], "type": "table"} for row in result["rows"]]
        elif self.db_type == "postgresql":
            result = self.execute(
                "SELECT table_name, table_type FROM information_schema.tables "
                "WHERE table_schema = 'public' ORDER BY table_name"
            )
            return [{"name": row[0], "type": row[1]} for row in result["rows"]]
        elif self.db_type == "mysql":
            result = self.execute("SHOW TABLES")
            return [{"name": row[0], "type": "table"} for row in result["rows"]]
        return []

    def get_table_schema(self, table_name: str) -> Dict[str, Any]:
        """Get detailed schema information for a specific table."""
        if self.db_type == "sqlite":
            result = self.execute(f"PRAGMA table_info({table_name})")
            columns = []
            for row in result["rows"]:
                columns.append({
                    "name": row[1],
                    "type": row[2],
                    "notnull": bool(row[3]),
                    "default": row[4],
                    "primary_key": bool(row[5]),
                })
            # Get foreign keys
            fk_result = self.execute(f"PRAGMA foreign_key_list({table_name})")
            fks = []
            for row in fk_result["rows"]:
                fks.append({
                    "from": row[3],
                    "table": row[2],
                    "to": row[4],
                })
            return {"columns": columns, "foreign_keys": fks}

        elif self.db_type == "postgresql":
            result = self.execute(
                f"SELECT column_name, data_type, is_nullable, column_default "
                f"FROM information_schema.columns WHERE table_name = '{table_name}' "
                f"AND table_schema = 'public' ORDER BY ordinal_position"
            )
            columns = []
            for row in result["rows"]:
                columns.append({
                    "name": row[0],
                    "type": row[1],
                    "notnull": row[2] == "NO",
                    "default": row[3],
                })
            return {"columns": columns, "foreign_keys": []}

        elif self.db_type == "mysql":
            result = self.execute(f"DESCRIBE {table_name}")
            columns = []
            for row in result["rows"]:
                columns.append({
                    "name": row[0],
                    "type": row[1],
                    "notnull": row[2] == "NO",
                    "default": row[4],
                    "primary_key": row[3] == "PRI",
                })
            return {"columns": columns, "foreign_keys": []}

        return {"columns": [], "foreign_keys": []}

    def get_table_row_count(self, table_name: str) -> int:
        """Get approximate row count for a table."""
        try:
            if self.db_type == "sqlite":
                result = self.execute(f"SELECT COUNT(*) FROM {table_name}")
            elif self.db_type == "postgresql":
                result = self.execute(
                    f"SELECT reltuples::bigint FROM pg_class WHERE relname = '{table_name}'"
                )
            elif self.db_type == "mysql":
                result = self.execute(f"SELECT COUNT(*) FROM {table_name}")
            else:
                return 0
            return result["rows"][0][0] if result["rows"] else 0
        except Exception:
            return 0

    def close(self):
        """Close the database connection."""
        if self._connection:
            self._connection.close()
            self._connection = None

    def is_connected(self) -> bool:
        """Check if connection is alive."""
        try:
            if self._connection:
                self.execute("SELECT 1")
                return True
        except Exception:
            return False
        return False


class ConnectionManager:
    """Manages multiple database connections and profiles."""

    CONFIG_FILE = os.path.expanduser("~/.dbpilot/connections.json")

    def __init__(self):
        self._connections: Dict[str, DatabaseConnection] = {}
        self._ensure_config_dir()

    def _ensure_config_dir(self):
        """Ensure config directory exists."""
        config_dir = os.path.dirname(self.CONFIG_FILE)
        if not os.path.exists(config_dir):
            os.makedirs(config_dir, exist_ok=True)

    def connect(self, name: str, db_type: str, config: Dict[str, Any]) -> DatabaseConnection:
        """Create and register a new database connection."""
        if name in self._connections:
            self._connections[name].close()
        conn = DatabaseConnection(db_type, config)
        self._connections[name] = conn
        return conn

    def disconnect(self, name: str):
        """Disconnect a named connection."""
        if name in self._connections:
            self._connections[name].close()
            del self._connections[name]

    def get_connection(self, name: str) -> Optional[DatabaseConnection]:
        """Get a connection by name."""
        return self._connections.get(name)

    def list_connections(self) -> List[str]:
        """List all active connection names."""
        return list(self._connections.keys())

    def save_profile(self, name: str, db_type: str, config: Dict[str, Any]):
        """Save a connection profile to disk."""
        profiles = self._load_profiles()
        profiles[name] = {
            "type": db_type,
            "config": {k: v for k, v in config.items() if k != "password"},
            "has_password": bool(config.get("password")),
            "saved_at": datetime.now().isoformat(),
        }
        with open(self.CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(profiles, f, indent=2, ensure_ascii=False)

    def load_profile(self, name: str) -> Optional[Dict[str, Any]]:
        """Load a saved connection profile."""
        profiles = self._load_profiles()
        if name in profiles:
            return profiles[name]
        return None

    def delete_profile(self, name: str):
        """Delete a saved connection profile."""
        profiles = self._load_profiles()
        if name in profiles:
            del profiles[name]
            with open(self.CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump(profiles, f, indent=2, ensure_ascii=False)

    def list_profiles(self) -> Dict[str, Dict]:
        """List all saved connection profiles."""
        return self._load_profiles()

    def _load_profiles(self) -> Dict[str, Dict]:
        """Load profiles from config file."""
        if os.path.exists(self.CONFIG_FILE):
            try:
                with open(self.CONFIG_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return {}
        return {}

    def close_all(self):
        """Close all active connections."""
        for name in list(self._connections.keys()):
            self._connections[name].close()
        self._connections.clear()
