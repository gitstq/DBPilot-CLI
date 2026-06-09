"""
Demo database generator for testing and demonstration.
Creates a sample SQLite database with realistic data.
"""

import sqlite3
import random
from datetime import datetime, timedelta
from typing import Optional


def create_demo_database(db_path: Optional[str] = None) -> sqlite3.Connection:
    """Create a demo SQLite database with sample e-commerce data."""
    conn = sqlite3.connect(db_path or ":memory:")
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    # ─── Products table ──────────────────────────────────────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL NOT NULL,
            stock INTEGER NOT NULL DEFAULT 0,
            rating REAL DEFAULT 0,
            created_at TEXT NOT NULL
        )
    """)

    # ─── Customers table ──────────────────────────────────────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            city TEXT NOT NULL,
            age INTEGER,
            registered_at TEXT NOT NULL
        )
    """)

    # ─── Orders table ────────────────────────────────────────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER NOT NULL,
            order_date TEXT NOT NULL,
            total_amount REAL NOT NULL,
            status TEXT NOT NULL DEFAULT 'pending',
            FOREIGN KEY (customer_id) REFERENCES customers(id)
        )
    """)

    # ─── Order Items table ────────────────────────────────────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            unit_price REAL NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(id),
            FOREIGN KEY (product_id) REFERENCES products(id)
        )
    """)

    # ─── Insert sample data ───────────────────────────────────────────────
    categories = ["Electronics", "Books", "Clothing", "Home & Kitchen", "Sports"]
    cities = ["Beijing", "Shanghai", "Guangzhou", "Shenzhen", "Hangzhou", "Chengdu", "Wuhan", "Nanjing"]
    statuses = ["completed", "pending", "shipped", "cancelled"]

    product_names = {
        "Electronics": [
            ("Wireless Headphones", 299.99), ("USB-C Hub", 89.99), ("Mechanical Keyboard", 459.00),
            ("Webcam HD 1080p", 199.00), ("Portable SSD 1TB", 549.00), ("Smart Watch Pro", 1299.00),
            ("Bluetooth Speaker", 179.99), ("Wireless Mouse", 129.00),
        ],
        "Books": [
            ("Python Programming", 79.00), ("Data Science Handbook", 129.00), ("AI Fundamentals", 99.00),
            ("Clean Code", 89.00), ("System Design", 109.00), ("Algorithms", 119.00),
        ],
        "Clothing": [
            ("Cotton T-Shirt", 89.00), ("Denim Jeans", 299.00), ("Winter Jacket", 599.00),
            ("Running Shoes", 459.00), ("Wool Sweater", 349.00),
        ],
        "Home & Kitchen": [
            ("Coffee Maker", 399.00), ("Air Purifier", 1299.00), ("Robot Vacuum", 2499.00),
            ("Smart LED Bulb", 59.00), ("Kitchen Scale", 89.00),
        ],
        "Sports": [
            ("Yoga Mat", 129.00), ("Resistance Bands Set", 69.00), ("Dumbbell Set 20kg", 399.00),
            ("Jump Rope", 39.00), ("Fitness Tracker", 299.00),
        ],
    }

    first_names = ["Wei", "Fang", "Jie", "Lei", "Hui", "Ming", "Xin", "Tao", "Lin", "Yang",
                   "Yuki", "Alex", "Sam", "Jordan", "Chris", "Robin", "Taylor", "Morgan"]
    last_names = ["Zhang", "Li", "Wang", "Liu", "Chen", "Yang", "Huang", "Zhao", "Wu", "Zhou",
                  "Smith", "Johnson", "Lee", "Brown", "Davis", "Wilson"]

    # Insert products
    products = []
    for cat, items in product_names.items():
        for name, price in items:
            stock = random.randint(5, 500)
            rating = round(random.uniform(3.0, 5.0), 1)
            created = (datetime.now() - timedelta(days=random.randint(30, 365))).isoformat()
            cursor.execute(
                "INSERT INTO products (name, category, price, stock, rating, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (name, cat, price, stock, rating, created),
            )
            products.append(cursor.lastrowid)

    # Insert customers
    customers = []
    for i in range(20):
        name = f"{random.choice(first_names)} {random.choice(last_names)}"
        email = f"{name.split()[0].lower()}{i + 1}@example.com"
        city = random.choice(cities)
        age = random.randint(18, 65)
        registered = (datetime.now() - timedelta(days=random.randint(60, 730))).isoformat()
        cursor.execute(
            "INSERT INTO customers (name, email, city, age, registered_at) VALUES (?, ?, ?, ?, ?)",
            (name, email, city, age, registered),
        )
        customers.append(cursor.lastrowid)

    # Insert orders
    for cust_id in customers:
        num_orders = random.randint(1, 5)
        for _ in range(num_orders):
            order_date = (datetime.now() - timedelta(days=random.randint(0, 180))).isoformat()
            num_items = random.randint(1, 4)
            total = 0
            status = random.choices(statuses, weights=[60, 15, 20, 5])[0]

            cursor.execute(
                "INSERT INTO orders (customer_id, order_date, total_amount, status) VALUES (?, ?, ?, ?)",
                (cust_id, order_date, 0, status),
            )
            order_id = cursor.lastrowid

            for _ in range(num_items):
                prod_id = random.choice(products)
                qty = random.randint(1, 3)
                cursor.execute("SELECT price FROM products WHERE id = ?", (prod_id,))
                price = cursor.fetchone()[0]
                total += price * qty
                cursor.execute(
                    "INSERT INTO order_items (order_id, product_id, quantity, unit_price) VALUES (?, ?, ?, ?)",
                    (order_id, prod_id, qty, price),
                )

            cursor.execute("UPDATE orders SET total_amount = ? WHERE id = ?", (round(total, 2), order_id))

    conn.commit()
    return conn


def get_demo_schema_context() -> str:
    """Get schema description text for AI context."""
    return """
Tables:
1. products (id, name, category, price, stock, rating, created_at)
   - Product catalog with categories: Electronics, Books, Clothing, Home & Kitchen, Sports

2. customers (id, name, email, city, age, registered_at)
   - Customer information with cities: Beijing, Shanghai, Guangzhou, Shenzhen, Hangzhou, Chengdu, Wuhan, Nanjing

3. orders (id, customer_id, order_date, total_amount, status)
   - Order records. status can be: completed, pending, shipped, cancelled
   - Foreign key: customer_id -> customers(id)

4. order_items (id, order_id, product_id, quantity, unit_price)
   - Order line items
   - Foreign keys: order_id -> orders(id), product_id -> products(id)
"""
