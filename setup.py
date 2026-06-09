"""
DBPilot-CLI — Lightweight Terminal AI Database Intelligent Assistant
轻量级终端AI数据库智能助手

Zero core dependencies. Pure Python 3.8+ standard library only.
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as f:
    long_description = f.read()

setup(
    name="dbpilot-cli",
    version="1.0.0",
    author="gitstq",
    description="Lightweight Terminal AI Database Intelligent Assistant",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/gitstq/DBPilot-CLI",
    license="MIT",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    python_requires=">=3.8",
    install_requires=[],
    extras_require={
        "postgresql": ["psycopg2-binary>=2.9"],
        "mysql": ["mysql-connector-python>=8.0"],
        "all": ["psycopg2-binary>=2.9", "mysql-connector-python>=8.0"],
    },
    entry_points={
        "console_scripts": [
            "dbpilot=cli:main",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Environment :: Console",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Database",
        "Topic :: Utilities",
    ],
)
