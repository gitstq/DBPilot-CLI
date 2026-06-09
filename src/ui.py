"""
Terminal UI rendering utilities.
Uses ANSI escape codes for colored, formatted output without external dependencies.
"""

import os
import sys
import textwrap
from typing import Any, Dict, List, Optional


# ─── ANSI Color Codes ────────────────────────────────────────────────────────

class Colors:
    """ANSI color code constants."""
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    ITALIC = "\033[3m"
    UNDERLINE = "\033[4m"

    BLACK = "\033[30m"
    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    BLUE = "\033[34m"
    MAGENTA = "\033[35m"
    CYAN = "\033[36m"
    WHITE = "\033[37m"

    BG_BLACK = "\033[40m"
    BG_RED = "\033[41m"
    BG_GREEN = "\033[42m"
    BG_YELLOW = "\033[43m"
    BG_BLUE = "\033[44m"
    BG_MAGENTA = "\033[45m"
    BG_CYAN = "\033[46m"
    BG_WHITE = "\033[47m"

    # Bright colors
    BRIGHT_RED = "\033[91m"
    BRIGHT_GREEN = "\033[92m"
    BRIGHT_YELLOW = "\033[93m"
    BRIGHT_BLUE = "\033[94m"
    BRIGHT_MAGENTA = "\033[95m"
    BRIGHT_CYAN = "\033[96m"
    BRIGHT_WHITE = "\033[97m"


def supports_color() -> bool:
    """Check if the terminal supports color output."""
    if os.environ.get("NO_COLOR"):
        return False
    if not sys.stdout.isatty():
        return False
    if os.environ.get("TERM") in ("dumb", ""):
        return False
    return True


ENABLE_COLOR = supports_color()


def style(text: str, *styles: str) -> str:
    """Apply ANSI styles to text."""
    if not ENABLE_COLOR:
        return text
    return "".join(styles) + text + Colors.RESET


# ─── Output Formatting ─────────────────────────────────────────────────────────

def print_banner():
    """Print the DBPilot-CLI welcome banner."""
    banner = f"""
{style('╔══════════════════════════════════════════════════════════════╗', Colors.CYAN, Colors.BOLD)}
{style('║                                                              ║', Colors.CYAN, Colors.BOLD)}
{style('║', Colors.CYAN, Colors.BOLD)}   {style('🧭  DBPilot-CLI', Colors.BRIGHT_CYAN, Colors.BOLD)}  {style('v1.0.0', Colors.DIM)}                       {style('║', Colors.CYAN, Colors.BOLD)}
{style('║', Colors.CYAN, Colors.BOLD)}   {style('Lightweight Terminal AI Database Assistant', Colors.DIM)}           {style('║', Colors.CYAN, Colors.BOLD)}
{style('║', Colors.CYAN, Colors.BOLD)}   {style('轻量级终端AI数据库智能助手', Colors.DIM)}                {style('║', Colors.CYAN, Colors.BOLD)}
{style('║                                                              ║', Colors.CYAN, Colors.BOLD)}
{style('╚══════════════════════════════════════════════════════════════╝', Colors.CYAN, Colors.BOLD)}
"""
    print(banner)


def print_success(message: str):
    """Print a success message."""
    print(f"  {style('✓', Colors.GREEN, Colors.BOLD)} {message}")


def print_error(message: str):
    """Print an error message."""
    print(f"  {style('✗', Colors.RED, Colors.BOLD)} {style(message, Colors.RED)}")


def print_warning(message: str):
    """Print a warning message."""
    print(f"  {style('⚠', Colors.YELLOW, Colors.BOLD)} {style(message, Colors.YELLOW)}")


def print_info(message: str):
    """Print an info message."""
    print(f"  {style('ℹ', Colors.BLUE, Colors.BOLD)} {message}")


def print_section(title: str):
    """Print a section header."""
    print()
    print(f"  {style(f'── {title} ──', Colors.CYAN, Colors.BOLD)}")
    print()


def print_table(columns: List[str], rows: List[tuple], max_width: int = 40, max_rows: int = 50):
    """Print data in a formatted table layout."""
    if not columns or not rows:
        print_info("No data to display.")
        return

    # Calculate column widths
    col_widths = []
    for i, col in enumerate(columns):
        max_val = len(str(col))
        for row in rows[:max_rows]:
            val = str(row[i]) if i < len(row) else ""
            max_val = max(max_val, len(val))
        col_widths.append(min(max_val, max_width))

    # Print header separator
    total_width = sum(col_widths) + len(col_widths) * 3 + 1
    separator = "┌" + "─" * (total_width - 2) + "┐"
    print(f"  {style(separator, Colors.CYAN)}")

    # Print header
    header_parts = []
    for i, col in enumerate(columns):
        header_parts.append(f" {str(col).ljust(col_widths[i])} ")
    header_line = "│" + "│".join(header_parts) + "│"
    print(f"  {style(header_line, Colors.CYAN, Colors.BOLD)}")

    # Print header-body separator
    mid_sep = "├" + "─" * (total_width - 2) + "┤"
    print(f"  {style(mid_sep, Colors.CYAN)}")

    # Print rows
    for row in rows[:max_rows]:
        row_parts = []
        for i, val in enumerate(row):
            val_str = str(val) if i < len(row) else ""
            if len(val_str) > col_widths[i]:
                val_str = val_str[: col_widths[i] - 3] + "..."
            row_parts.append(f" {val_str.ljust(col_widths[i])} ")
        row_line = "│" + "│".join(row_parts) + "│"
        print(f"  {row_line}")

    # Print footer separator
    footer = "└" + "─" * (total_width - 2) + "┘"
    print(f"  {style(footer, Colors.CYAN)}")

    if len(rows) > max_rows:
        print(f"  {style(f'... and {len(rows) - max_rows} more rows', Colors.DIM)}")

    print(f"  {style(f'Total: {len(rows)} rows', Colors.DIM)}")


def print_schema_table(schema: Dict[str, Any]):
    """Print database schema in a readable format."""
    columns = schema.get("columns", [])
    if not columns:
        print_info("No columns found.")
        return

    print_table(
        columns=["Column", "Type", "Nullable", "Default", "PK"],
        rows=[
            (
                col["name"],
                col.get("type", "unknown"),
                "NO" if col.get("notnull") else "YES",
                str(col.get("default", ""))[:20],
                "🔑" if col.get("primary_key") else "",
            )
            for col in columns
        ],
    )

    fks = schema.get("foreign_keys", [])
    if fks:
        print()
        print_info(f"Foreign Keys: {len(fks)}")
        for fk in fks:
            print(f"    {style(fk['from'], Colors.YELLOW)} → {style(fk['table'] + '.' + fk['to'], Colors.CYAN)}")


def print_connections(connections: List[str]):
    """Print list of active connections."""
    if not connections:
        print_info("No active connections.")
        return
    for i, name in enumerate(connections, 1):
        print(f"  {style(f'{i}.', Colors.CYAN)} {style(name, Colors.BOLD)}")


def print_query_history(history: List[Dict[str, Any]], limit: int = 20):
    """Print query history entries."""
    if not history:
        print_info("No query history.")
        return
    for i, entry in enumerate(history[-limit:], 1):
        ts = entry.get("timestamp", "")[:19]
        db = entry.get("database", "?")
        sql = entry.get("sql", "")[:60]
        status = entry.get("status", "ok")
        icon = "✓" if status == "ok" else "✗"
        color = Colors.GREEN if status == "ok" else Colors.RED
        print(f"  {style(icon, color)} {style(ts, Colors.DIM)} {style(f'[{db}]', Colors.CYAN)} {sql}")


def format_result_summary(columns: List[str], rows: List[tuple], max_rows: int = 10) -> str:
    """Format query results as a text summary for AI analysis."""
    if not rows:
        return "Query returned no results."

    lines = [f"Columns: {', '.join(columns)}"]
    lines.append(f"Total rows: {len(rows)}")
    lines.append("")

    for i, row in enumerate(rows[:max_rows]):
        values = [f"{col}={val}" for col, val in zip(columns, row)]
        lines.append(f"Row {i + 1}: {', '.join(values)}")

    if len(rows) > max_rows:
        lines.append(f"... and {len(rows) - max_rows} more rows")

    return "\n".join(lines)


def print_help():
    """Print the interactive help menu."""
    help_text = f"""
  {style('Available Commands:', Colors.BOLD, Colors.CYAN)}

  {style('Connection:', Colors.YELLOW, Colors.BOLD)}
    {style('connect', Colors.GREEN)} <name> <type> [options]   Connect to a database
    {style('disconnect', Colors.GREEN)} <name>                 Disconnect from database
    {style('list', Colors.GREEN)}                              List active connections
    {style('use', Colors.GREEN)} <name>                        Switch active connection

  {style('Query:', Colors.YELLOW, Colors.BOLD)}
    {style('sql', Colors.GREEN)} <query>                       Execute raw SQL
    {style('ask', Colors.GREEN)} <question>                   Ask question in natural language
    {style('tables', Colors.GREEN)}                            List all tables
    {style('schema', Colors.GREEN)} <table>                    Show table schema
    {style('count', Colors.GREEN)} <table>                     Count rows in table

  {style('Export:', Colors.YELLOW, Colors.BOLD)}
    {style('export', Colors.GREEN)} <format> [file]             Export last result (csv/json/md)

  {style('History:', Colors.YELLOW, Colors.BOLD)}
    {style('history', Colors.GREEN)}                            Show query history
    {style('clear', Colors.GREEN)}                              Clear query history

  {style('Settings:', Colors.YELLOW, Colors.BOLD)}
    {style('provider', Colors.GREEN)} <name>                   Set AI provider (openai/anthropic/ollama)
    {style('model', Colors.GREEN)} <name>                      Set AI model name
    {style('save', Colors.GREEN)} <name>                       Save current connection profile
    {style('profiles', Colors.GREEN)}                          List saved profiles

  {style('Other:', Colors.YELLOW, Colors.BOLD)}
    {style('demo', Colors.GREEN)}                              Load demo database
    {style('help', Colors.GREEN)}                              Show this help
    {style('exit', Colors.GREEN)}                              Exit DBPilot

  {style('Tips:', Colors.DIM)}
    • Type SQL directly (auto-detected if starts with SELECT/INSERT/UPDATE/DELETE/CREATE)
    • Use {style('ask', Colors.GREEN)} for natural language queries
    • Use {style('demo', Colors.GREEN)} to quickly try with sample data
"""
    print(help_text)


def prompt_input(prompt: str = "dbpilot> ") -> str:
    """Read user input with a styled prompt."""
    try:
        return input(f"  {style(prompt, Colors.GREEN, Colors.BOLD)}").strip()
    except (EOFError, KeyboardInterrupt):
        print()
        return "exit"
