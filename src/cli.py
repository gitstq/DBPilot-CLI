#!/usr/bin/env python3
"""
DBPilot-CLI — Main CLI entry point.
Lightweight Terminal AI Database Intelligent Assistant.

Usage:
    python -m dbpilot                    # Interactive mode
    python -m dbpilot demo               # Load demo database
    python -m dbpilot sql <query>        # Execute SQL directly
    python -m dbpilot ask <question>     # Ask in natural language
    python -m dbpilot connect <type>     # Connect to database
    python -m dbpilot tables             # List tables
    python -m dbpilot schema <table>     # Show table schema
    python -m dbpilot export <format>     # Export last result
    python -m dbpilot history            # Show query history
    python -m dbpilot version            # Show version
"""

import os
import sys
import time
from typing import Optional

# Ensure the project root is on the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.database import ConnectionManager, DatabaseConnection
from src.ai_engine import SQLGenerator, get_provider
from src.ui import (
    print_banner,
    print_success,
    print_error,
    print_warning,
    print_info,
    print_section,
    print_table,
    print_schema_table,
    print_connections,
    print_query_history,
    print_help,
    prompt_input,
    style,
    format_result_summary,
    Colors,
)
from src.history import QueryHistory
from src.exporter import ResultExporter
from src.demo import create_demo_database, get_demo_schema_context
from src.__init__ import __version__


class DBPilotApp:
    """Main application controller for DBPilot-CLI."""

    def __init__(self):
        self.conn_manager = ConnectionManager()
        self.history = QueryHistory()
        self.provider_name = os.environ.get("DBPILOT_PROVIDER", "openai")
        self.model_name = os.environ.get("DBPILOT_MODEL", "")
        self.active_connection = None  # type: Optional[str]
        self.last_result = None  # type: Optional[Dict]
        self._sql_generator = None

    @property
    def sql_generator(self) -> Optional[SQLGenerator]:
        """Lazy-initialize SQL generator."""
        if self._sql_generator is None:
            try:
                provider = get_provider(self.provider_name, model=self.model_name or None)
                self._sql_generator = SQLGenerator(provider)
            except Exception as e:
                print_warning(f"AI engine not available: {e}")
                print_info("You can still use raw SQL commands.")
        return self._sql_generator

    def _get_active_conn(self) -> Optional[DatabaseConnection]:
        """Get the currently active database connection."""
        if self.active_connection:
            conn = self.conn_manager.get_connection(self.active_connection)
            if conn and conn.is_connected():
                return conn
        return None

    def _get_schema_context(self, conn: DatabaseConnection) -> str:
        """Build schema context string for AI."""
        tables = conn.get_tables()
        if not tables:
            return "No tables found in the database."

        lines = ["Tables:"]
        for table in tables:
            lines.append(f"\n{table['name']}:")
            try:
                schema = conn.get_table_schema(table["name"])
                for col in schema.get("columns", []):
                    pk = " [PK]" if col.get("primary_key") else ""
                    nn = " NOT NULL" if col.get("notnull") else ""
                    lines.append(f"  - {col['name']} ({col.get('type', 'unknown')}){nn}{pk}")
            except Exception:
                lines.append("  (schema unavailable)")

        return "\n".join(lines)

    # ─── Command Handlers ──────────────────────────────────────────────────

    def cmd_connect(self, args: list):
        """Handle connect command."""
        if len(args) < 2:
            print_error("Usage: connect <name> <type> [options]")
            print_info("Types: sqlite, postgresql, mysql")
            print_info("SQLite: connect mydb sqlite path=./data.db")
            print_info("PostgreSQL: connect mypg postgresql host=localhost port=5432 database=mydb user=postgres password=xxx")
            return

        name = args[0]
        db_type = args[1].lower()
        config = {}

        # Parse key=value options
        for arg in args[2:]:
            if "=" in arg:
                key, value = arg.split("=", 1)
                config[key] = value

        try:
            conn = self.conn_manager.connect(name, db_type, config)
            self.active_connection = name
            tables = conn.get_tables()
            print_success(f"Connected to '{name}' ({db_type})")
            print_info(f"Tables found: {len(tables)}")
            for t in tables:
                count = conn.get_table_row_count(t["name"])
                print(f"    {style(t['name'], Colors.BOLD)} ({count} rows)")
        except Exception as e:
            print_error(f"Connection failed: {e}")

    def cmd_disconnect(self, args: list):
        """Handle disconnect command."""
        if not args:
            print_error("Usage: disconnect <name>")
            return
        name = args[0]
        self.conn_manager.disconnect(name)
        if self.active_connection == name:
            self.active_connection = None
        print_success(f"Disconnected from '{name}'")

    def cmd_list(self, args: list):
        """List active connections."""
        connections = self.conn_manager.list_connections()
        print_connections(connections)

    def cmd_use(self, args: list):
        """Switch active connection."""
        if not args:
            print_error("Usage: use <name>")
            return
        name = args[0]
        if name in self.conn_manager.list_connections():
            self.active_connection = name
            print_success(f"Switched to '{name}'")
        else:
            print_error(f"Connection '{name}' not found")

    def cmd_tables(self, args: list):
        """List all tables in active database."""
        conn = self._get_active_conn()
        if not conn:
            print_error("No active database connection. Use 'connect' first.")
            return

        tables = conn.get_tables()
        if tables:
            rows = []
            for t in tables:
                count = conn.get_table_row_count(t["name"])
                rows.append((t["name"], t.get("type", "table"), count))
            print_table(["Table Name", "Type", "Rows"], rows)
        else:
            print_info("No tables found.")

    def cmd_schema(self, args: list):
        """Show table schema."""
        if not args:
            print_error("Usage: schema <table_name>")
            return

        conn = self._get_active_conn()
        if not conn:
            print_error("No active database connection.")
            return

        table_name = args[0]
        try:
            schema = conn.get_table_schema(table_name)
            print_section(f"Schema: {table_name}")
            print_schema_table(schema)
        except Exception as e:
            print_error(f"Failed to get schema: {e}")

    def cmd_count(self, args: list):
        """Count rows in a table."""
        if not args:
            print_error("Usage: count <table_name>")
            return

        conn = self._get_active_conn()
        if not conn:
            print_error("No active database connection.")
            return

        try:
            count = conn.get_table_row_count(args[0])
            print_info(f"Table '{args[0]}' has {style(str(count), Colors.BOLD, Colors.CYAN)} rows")
        except Exception as e:
            print_error(f"Failed to count rows: {e}")

    def cmd_sql(self, args: list):
        """Execute raw SQL query."""
        if not args:
            print_error("Usage: sql <query>")
            return

        conn = self._get_active_conn()
        if not conn:
            print_error("No active database connection.")
            return

        sql = " ".join(args)
        self._execute_query(conn, sql, source="manual")

    def cmd_ask(self, args: list):
        """Ask a natural language question."""
        if not args:
            print_error("Usage: ask <question>")
            return

        conn = self._get_active_conn()
        if not conn:
            print_error("No active database connection.")
            return

        generator = self.sql_generator
        if not generator:
            print_error("AI engine not configured. Set DBPILOT_PROVIDER environment variable.")
            print_info("Available providers: openai, anthropic, ollama")
            return

        question = " ".join(args)
        schema_context = self._get_schema_context(conn)

        print_info(f"Generating SQL for: {question}")
        try:
            sql = generator.generate_sql(question, schema_context, conn.db_type)
            print(f"  {style('Generated SQL:', Colors.YELLOW, Colors.BOLD)} {sql}")
            print()

            self._execute_query(conn, sql, source="ai", question=question)

            # Analyze results
            if self.last_result and self.last_result.get("rows"):
                result_summary = format_result_summary(
                    self.last_result["columns"],
                    self.last_result["rows"],
                )
                print()
                print_info("Analyzing results...")
                try:
                    analysis = generator.analyze_results(question, sql, result_summary)
                    print(f"  {style('📊 Analysis:', Colors.MAGENTA, Colors.BOLD)}")
                    for line in analysis.split("\n"):
                        print(f"    {line}")
                except Exception as e:
                    print_warning(f"Analysis failed: {e}")

        except Exception as e:
            print_error(f"AI query failed: {e}")

    def cmd_export(self, args: list):
        """Export last query result."""
        if not self.last_result:
            print_error("No results to export. Run a query first.")
            return

        if not args:
            print_error("Usage: export <format> [filepath]")
            print_info("Formats: csv, json, md")
            return

        fmt = args[0]
        filepath = args[1] if len(args) > 1 else None

        try:
            content = ResultExporter.auto_export(
                self.last_result["columns"],
                self.last_result["rows"],
                fmt,
                filepath,
            )
            if filepath:
                print_success(f"Exported to {filepath}")
            else:
                print(content)
        except Exception as e:
            print_error(f"Export failed: {e}")

    def cmd_history(self, args: list):
        """Show query history."""
        entries = self.history.get_recent()
        print_section("Query History")
        print_query_history(entries)

    def cmd_clear(self, args: list):
        """Clear query history."""
        self.history.clear()
        print_success("History cleared.")

    def cmd_provider(self, args: list):
        """Set AI provider."""
        if not args:
            print_info(f"Current provider: {self.provider_name}")
            return
        self.provider_name = args[0].lower()
        self._sql_generator = None  # Reset to reinitialize
        print_success(f"AI provider set to: {self.provider_name}")

    def cmd_model(self, args: list):
        """Set AI model."""
        if not args:
            print_info(f"Current model: {self.model_name or 'default'}")
            return
        self.model_name = args[0]
        self._sql_generator = None
        print_success(f"AI model set to: {self.model_name}")

    def cmd_save(self, args: list):
        """Save connection profile."""
        if not args:
            print_error("Usage: save <profile_name>")
            return
        if not self.active_connection:
            print_error("No active connection to save.")
            return
        conn = self.conn_manager.get_connection(self.active_connection)
        if conn:
            self.conn_manager.save_profile(args[0], conn.db_type, conn.config)
            print_success(f"Profile '{args[0]}' saved.")

    def cmd_profiles(self, args: list):
        """List saved profiles."""
        profiles = self.conn_manager.list_profiles()
        if profiles:
            print_section("Saved Profiles")
            for name, info in profiles.items():
                print(f"  {style(name, Colors.BOLD)} ({info.get('type', '?')})")
        else:
            print_info("No saved profiles.")

    def cmd_demo(self, args: list):
        """Load demo database."""
        print_info("Creating demo database with sample e-commerce data...")
        try:
            # Create demo database directly
            demo_conn_raw = create_demo_database()
            # Create a file-based temp database so we can use our DatabaseConnection wrapper
            import tempfile
            tmp_db = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
            tmp_db.close()

            # Copy all data from demo to the temp file
            import sqlite3 as sqlite_mod
            dest_conn = sqlite_mod.connect(tmp_db.name)
            src_cursor = demo_conn_raw.cursor()
            # Get all CREATE statements for user tables only
            src_cursor.execute("SELECT sql FROM sqlite_master WHERE type='table' AND sql IS NOT NULL AND name NOT LIKE 'sqlite_%'")
            create_stmts = src_cursor.fetchall()
            for (stmt,) in create_stmts:
                dest_conn.execute(stmt)

            # Copy data for each table
            tables = ["products", "customers", "orders", "order_items"]
            for table in tables:
                src_cursor.execute(f"SELECT * FROM {table}")
                rows = src_cursor.fetchall()
                if rows:
                    cols = [desc[0] for desc in src_cursor.description]
                    placeholders = ", ".join(["?"] * len(cols))
                    col_names = ", ".join(cols)
                    dest_conn.executemany(
                        f"INSERT INTO {table} ({col_names}) VALUES ({placeholders})",
                        [tuple(row) for row in rows],
                    )
            dest_conn.commit()
            demo_conn_raw.close()
            dest_conn.close()

            # Now connect through our wrapper
            conn = self.conn_manager.connect("demo", "sqlite", {"path": tmp_db.name})
            self.active_connection = "demo"
            tables_info = conn.get_tables()
            print_success("Demo database loaded!")
            print_info(f"Tables: {', '.join(t['name'] for t in tables_info)}")
            print()
            print_info("Try these commands:")
            print(f"    {style('tables', Colors.GREEN)}                          List all tables")
            print(f"    {style('ask Show top 5 products by price', Colors.GREEN)}  Natural language query")
            print(f"    {style('sql SELECT * FROM customers LIMIT 5', Colors.GREEN)}  Raw SQL")
        except Exception as e:
            print_error(f"Failed to create demo database: {e}")

    def cmd_version(self, args: list):
        """Show version info."""
        print(f"  DBPilot-CLI v{__version__}")

    # ─── Query Execution ──────────────────────────────────────────────────

    def _execute_query(self, conn: DatabaseConnection, sql: str, source: str = "manual", question: str = ""):
        """Execute a SQL query and display results."""
        start_time = time.time()
        try:
            result = conn.execute(sql)
            elapsed_ms = (time.time() - start_time) * 1000

            if "columns" in result and "rows" in result:
                columns = result["columns"]
                rows = result["rows"]
                self.last_result = {"columns": columns, "rows": rows}

                print()
                print_table(columns, rows)
                print_info(f"Query completed in {style(f'{elapsed_ms:.1f}ms', Colors.CYAN)}")

                self.history.add(
                    sql=sql,
                    database=self.active_connection or "?",
                    status="ok",
                    row_count=len(rows),
                    duration_ms=elapsed_ms,
                    source=source,
                )
            else:
                affected = result.get("affected_rows", 0)
                print_success(f"{affected} row(s) affected ({elapsed_ms:.1f}ms)")
                self.history.add(
                    sql=sql,
                    database=self.active_connection or "?",
                    status="ok",
                    row_count=affected,
                    duration_ms=elapsed_ms,
                    source=source,
                )
        except Exception as e:
            elapsed_ms = (time.time() - start_time) * 1000
            print_error(f"Query error: {e}")
            self.history.add(
                sql=sql,
                database=self.active_connection or "?",
                status="error",
                duration_ms=elapsed_ms,
                source=source,
            )

    # ─── SQL Auto-Detection ───────────────────────────────────────────────

    def _is_sql(self, text: str) -> bool:
        """Check if input looks like a SQL statement."""
        sql_keywords = (
            "SELECT", "INSERT", "UPDATE", "DELETE", "CREATE", "ALTER", "DROP",
            "TRUNCATE", "WITH", "EXPLAIN", "PRAGMA", "SHOW", "DESCRIBE",
        )
        first_word = text.split()[0].upper() if text.split() else ""
        return first_word in sql_keywords

    # ─── Interactive REPL ─────────────────────────────────────────────────

    def run_interactive(self):
        """Run the interactive REPL loop."""
        print_banner()
        print_info("Type 'help' for available commands, 'demo' to load sample data.")
        print_info("Type SQL directly or use 'ask' for natural language queries.")
        print()

        while True:
            user_input = prompt_input()
            if not user_input:
                continue

            parts = user_input.split(maxsplit=1)
            cmd = parts[0].lower()
            args_str = parts[1] if len(parts) > 1 else ""
            args = args_str.split() if args_str else []

            # Handle exit
            if cmd in ("exit", "quit", "q"):
                self.conn_manager.close_all()
                print_success("Goodbye!")
                break

            # Handle help
            elif cmd == "help":
                print_help()

            # Handle version
            elif cmd == "version":
                self.cmd_version(args)

            # Handle demo
            elif cmd == "demo":
                self.cmd_demo(args)

            # Handle connection commands
            elif cmd == "connect":
                self.cmd_connect(args)
            elif cmd == "disconnect":
                self.cmd_disconnect(args)
            elif cmd == "list":
                self.cmd_list(args)
            elif cmd == "use":
                self.cmd_use(args)

            # Handle query commands
            elif cmd == "tables":
                self.cmd_tables(args)
            elif cmd == "schema":
                self.cmd_schema(args)
            elif cmd == "count":
                self.cmd_count(args)
            elif cmd == "sql":
                self.cmd_sql([args_str])
            elif cmd == "ask":
                self.cmd_ask([args_str])

            # Handle export
            elif cmd == "export":
                self.cmd_export(args)

            # Handle history
            elif cmd == "history":
                self.cmd_history(args)
            elif cmd == "clear":
                self.cmd_clear(args)

            # Handle settings
            elif cmd == "provider":
                self.cmd_provider(args)
            elif cmd == "model":
                self.cmd_model(args)
            elif cmd == "save":
                self.cmd_save(args)
            elif cmd == "profiles":
                self.cmd_profiles(args)

            # Auto-detect SQL
            elif self._is_sql(user_input):
                self.cmd_sql([user_input])

            else:
                print_error(f"Unknown command: {cmd}. Type 'help' for available commands.")

    # ─── Single Command Mode ──────────────────────────────────────────────

    def run_command(self, argv: list):
        """Run a single command from CLI arguments."""
        if not argv:
            self.run_interactive()
            return

        cmd = argv[0].lower()
        args = argv[1:]

        command_map = {
            "demo": self.cmd_demo,
            "connect": self.cmd_connect,
            "disconnect": self.cmd_disconnect,
            "list": self.cmd_list,
            "use": self.cmd_use,
            "tables": self.cmd_tables,
            "schema": self.cmd_schema,
            "count": self.cmd_count,
            "sql": lambda a: self.cmd_sql([" ".join(a)]),
            "ask": lambda a: self.cmd_ask([" ".join(a)]),
            "export": self.cmd_export,
            "history": self.cmd_history,
            "clear": self.cmd_clear,
            "provider": self.cmd_provider,
            "model": self.cmd_model,
            "save": self.cmd_save,
            "profiles": self.cmd_profiles,
            "version": self.cmd_version,
            "help": lambda a: print_help(),
        }

        handler = command_map.get(cmd)
        if handler:
            handler(args)
        else:
            print_error(f"Unknown command: {cmd}")
            print_info("Run 'dbpilot help' for available commands.")


def main():
    """Main entry point."""
    app = DBPilotApp()

    # Parse CLI arguments
    argv = sys.argv[1:]
    app.run_command(argv)


if __name__ == "__main__":
    main()
