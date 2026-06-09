"""
DBPilot-CLI — 轻量级终端AI数据库智能助手
Lightweight Terminal AI Database Intelligent Assistant

Zero core dependencies. Pure Python + standard library.
Supports SQLite (built-in), PostgreSQL, MySQL via optional drivers.
"""

import sys
import os

# Ensure src package is importable
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.__init__ import __version__

__all__ = ["__version__"]
