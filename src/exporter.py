"""
Export utility for query results.
Supports CSV, JSON, and Markdown formats.
"""

import csv
import io
import json
import os
from typing import Any, Dict, List, Optional


class ResultExporter:
    """Export query results to various formats."""

    @staticmethod
    def to_csv(columns: List[str], rows: List[tuple], filepath: Optional[str] = None) -> str:
        """Export results to CSV format."""
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(columns)
        for row in rows:
            writer.writerow(row)

        content = output.getvalue()
        if filepath:
            ResultExporter._write_file(filepath, content)
        return content

    @staticmethod
    def to_json(columns: List[str], rows: List[tuple], filepath: Optional[str] = None, indent: int = 2) -> str:
        """Export results to JSON format."""
        records = []
        for row in rows:
            record = {}
            for i, col in enumerate(columns):
                record[col] = row[i] if i < len(row) else None
            records.append(record)

        content = json.dumps(records, indent=indent, ensure_ascii=False, default=str)
        if filepath:
            ResultExporter._write_file(filepath, content)
        return content

    @staticmethod
    def to_markdown(columns: List[str], rows: List[tuple], filepath: Optional[str] = None, max_rows: int = 100) -> str:
        """Export results to Markdown table format."""
        lines = []

        # Header
        header = "| " + " | ".join(columns) + " |"
        separator = "| " + " | ".join(["---"] * len(columns)) + " |"
        lines.append(header)
        lines.append(separator)

        # Rows
        for row in rows[:max_rows]:
            values = [str(v) if v is not None else "" for v in row]
            line = "| " + " | ".join(values) + " |"
            lines.append(line)

        content = "\n".join(lines) + "\n"
        if filepath:
            ResultExporter._write_file(filepath, content)
        return content

    @staticmethod
    def to_vertical(columns: List[str], rows: List[tuple]) -> str:
        """Format results in vertical display mode (one column per line)."""
        lines = []
        for i, row in enumerate(rows):
            lines.append(f"── Row {i + 1} ──")
            for j, col in enumerate(columns):
                val = row[j] if j < len(row) else None
                lines.append(f"  {col}: {val}")
            lines.append("")
        return "\n".join(lines)

    @staticmethod
    def _write_file(filepath: str, content: str):
        """Write content to a file."""
        filepath = os.path.expanduser(filepath)
        directory = os.path.dirname(filepath)
        if directory and not os.path.exists(directory):
            os.makedirs(directory, exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)

    @staticmethod
    def auto_export(columns: List[str], rows: List[tuple], format: str, filepath: Optional[str] = None) -> str:
        """Auto-export to the specified format."""
        format = format.lower()
        if format in ("csv",):
            return ResultExporter.to_csv(columns, rows, filepath)
        elif format in ("json",):
            return ResultExporter.to_json(columns, rows, filepath)
        elif format in ("md", "markdown"):
            return ResultExporter.to_markdown(columns, rows, filepath)
        else:
            raise ValueError(f"Unsupported export format: {format}. Use: csv, json, md")
