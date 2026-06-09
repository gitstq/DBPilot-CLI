"""Tests for DBPilot-CLI core modules."""

import os
import sys
import json
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.database import DatabaseConnection, ConnectionManager
from src.history import QueryHistory
from src.exporter import ResultExporter
from src.demo import create_demo_database, get_demo_schema_context
from src.ui import style, Colors, supports_color


class TestDatabaseConnection(unittest.TestCase):
    """Test database connection and operations."""

    def setUp(self):
        self.conn = DatabaseConnection("sqlite", {"path": ":memory:"})

    def tearDown(self):
        self.conn.close()

    def test_sqlite_connection(self):
        """Test SQLite connection creation."""
        self.assertTrue(self.conn.is_connected())

    def test_create_table(self):
        """Test table creation."""
        self.conn.execute(
            "CREATE TABLE test (id INTEGER PRIMARY KEY, name TEXT NOT NULL)"
        )
        result = self.conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='test'")
        self.assertEqual(len(result["rows"]), 1)

    def test_insert_and_select(self):
        """Test data insertion and retrieval."""
        self.conn.execute(
            "CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT)"
        )
        self.conn.execute("INSERT INTO users (name) VALUES (?)", ("Alice",))
        self.conn.execute("INSERT INTO users (name) VALUES (?)", ("Bob",))
        result = self.conn.execute("SELECT name FROM users ORDER BY name")
        self.assertEqual(len(result["rows"]), 2)
        self.assertEqual(result["rows"][0][0], "Alice")

    def test_get_tables(self):
        """Test table listing."""
        self.conn.execute("CREATE TABLE foo (id INTEGER)")
        self.conn.execute("CREATE TABLE bar (id INTEGER)")
        tables = self.conn.get_tables()
        self.assertEqual(len(tables), 2)

    def test_get_table_schema(self):
        """Test schema retrieval."""
        self.conn.execute(
            "CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT NOT NULL, price REAL)"
        )
        schema = self.conn.get_table_schema("products")
        self.assertEqual(len(schema["columns"]), 3)
        self.assertEqual(schema["columns"][0]["name"], "id")
        self.assertTrue(schema["columns"][0]["primary_key"])

    def test_unsupported_db_type(self):
        """Test unsupported database type error."""
        with self.assertRaises(ValueError):
            DatabaseConnection("oracle", {})


class TestConnectionManager(unittest.TestCase):
    """Test connection manager."""

    def setUp(self):
        self.tmp_dir = tempfile.mkdtemp()
        self.config_path = os.path.join(self.tmp_dir, "connections.json")
        self.manager = ConnectionManager()
        self.manager.CONFIG_FILE = self.config_path

    def test_connect_and_list(self):
        """Test connection creation and listing."""
        self.manager.connect("test", "sqlite", {"path": ":memory:"})
        connections = self.manager.list_connections()
        self.assertIn("test", connections)

    def test_disconnect(self):
        """Test connection disconnection."""
        self.manager.connect("test", "sqlite", {"path": ":memory:"})
        self.manager.disconnect("test")
        self.assertNotIn("test", self.manager.list_connections())

    def test_save_and_load_profile(self):
        """Test profile persistence."""
        self.manager.save_profile("mydb", "sqlite", {"path": "./test.db"})
        profile = self.manager.load_profile("mydb")
        self.assertIsNotNone(profile)
        self.assertEqual(profile["type"], "sqlite")

    def test_delete_profile(self):
        """Test profile deletion."""
        self.manager.save_profile("temp", "sqlite", {"path": ":memory:"})
        self.manager.delete_profile("temp")
        self.assertIsNone(self.manager.load_profile("temp"))

    def test_close_all(self):
        """Test closing all connections."""
        self.manager.connect("a", "sqlite", {"path": ":memory:"})
        self.manager.connect("b", "sqlite", {"path": ":memory:"})
        self.manager.close_all()
        self.assertEqual(len(self.manager.list_connections()), 0)


class TestExporter(unittest.TestCase):
    """Test result export functionality."""

    def setUp(self):
        self.columns = ["id", "name", "price"]
        self.rows = [
            (1, "Widget A", 29.99),
            (2, "Widget B", 49.99),
            (3, "Widget C", 19.99),
        ]

    def test_csv_export(self):
        """Test CSV export."""
        content = ResultExporter.to_csv(self.columns, self.rows)
        lines = content.strip().split("\n")
        self.assertEqual(len(lines), 4)  # header + 3 rows
        self.assertIn("id,name,price", lines[0])

    def test_json_export(self):
        """Test JSON export."""
        content = ResultExporter.to_json(self.columns, self.rows)
        data = json.loads(content)
        self.assertEqual(len(data), 3)
        self.assertEqual(data[0]["name"], "Widget A")

    def test_markdown_export(self):
        """Test Markdown export."""
        content = ResultExporter.to_markdown(self.columns, self.rows)
        self.assertIn("| id | name | price |", content)
        self.assertIn("| --- | --- | --- |", content)

    def test_vertical_export(self):
        """Test vertical display export."""
        content = ResultExporter.to_vertical(self.columns, self.rows)
        self.assertIn("Row 1", content)
        self.assertIn("name: Widget A", content)

    def test_file_export(self):
        """Test file export."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as f:
            filepath = f.name
        try:
            ResultExporter.to_csv(self.columns, self.rows, filepath)
            with open(filepath, "r") as f:
                content = f.read()
            self.assertIn("id,name,price", content)
        finally:
            os.unlink(filepath)


class TestDemoDatabase(unittest.TestCase):
    """Test demo database generation."""

    def test_create_demo_database(self):
        """Test demo database creation."""
        conn = create_demo_database()
        cursor = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
        )
        table_names = [row[0] for row in cursor.fetchall()]
        self.assertIn("products", table_names)
        self.assertIn("customers", table_names)
        self.assertIn("orders", table_names)
        self.assertIn("order_items", table_names)
        conn.close()

    def test_demo_data_integrity(self):
        """Test demo data has expected records."""
        conn = create_demo_database()
        cursor = conn.execute("SELECT COUNT(*) FROM products")
        self.assertGreater(cursor.fetchone()[0], 0)
        cursor = conn.execute("SELECT COUNT(*) FROM customers")
        self.assertGreater(cursor.fetchone()[0], 0)
        cursor = conn.execute("SELECT COUNT(*) FROM orders")
        self.assertGreater(cursor.fetchone()[0], 0)
        conn.close()

    def test_schema_context(self):
        """Test schema context generation."""
        context = get_demo_schema_context()
        self.assertIn("products", context)
        self.assertIn("customers", context)
        self.assertIn("orders", context)


class TestQueryHistory(unittest.TestCase):
    """Test query history management."""

    def setUp(self):
        self.tmp_dir = tempfile.mkdtemp()
        self.history_file = os.path.join(self.tmp_dir, "history.json")
        self.history = QueryHistory()
        self.history.HISTORY_FILE = self.history_file
        self.history.HISTORY_DIR = self.tmp_dir

    def test_add_and_retrieve(self):
        """Test adding and retrieving history entries."""
        self.history.add("SELECT 1", "test_db", "ok", 1, 5.0)
        entries = self.history.get_recent()
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0]["sql"], "SELECT 1")

    def test_search(self):
        """Test history search."""
        self.history.add("SELECT * FROM users", "test_db")
        self.history.add("SELECT * FROM orders", "test_db")
        self.history.add("INSERT INTO users VALUES (1, 'test')", "test_db")
        results = self.history.search("users")
        self.assertEqual(len(results), 2)

    def test_clear(self):
        """Test history clearing."""
        self.history.add("SELECT 1", "test_db")
        self.history.clear()
        self.assertEqual(len(self.history.get_recent()), 0)

    def test_stats(self):
        """Test history statistics."""
        self.history.add("SELECT 1", "test_db", "ok")
        self.history.add("SELECT 2", "test_db", "ok")
        self.history.add("INVALID", "test_db", "error")
        stats = self.history.get_stats()
        self.assertEqual(stats["total_queries"], 3)
        self.assertEqual(stats["successful"], 2)
        self.assertEqual(stats["failed"], 1)

    def test_persistence(self):
        """Test history persistence across instances."""
        self.history.add("SELECT 1", "test_db")
        new_history = QueryHistory()
        new_history.HISTORY_FILE = self.history_file
        new_history.HISTORY_DIR = self.tmp_dir
        new_history._ensure_dir()
        new_history._load()
        entries = new_history.get_recent()
        self.assertEqual(len(entries), 1)


class TestUI(unittest.TestCase):
    """Test UI utilities."""

    def test_style_function(self):
        """Test style function produces output."""
        result = style("test", Colors.RED)
        self.assertIn("test", result)

    def test_supports_color(self):
        """Test color support detection returns boolean."""
        result = supports_color()
        self.assertIsInstance(result, bool)


if __name__ == "__main__":
    unittest.main()
