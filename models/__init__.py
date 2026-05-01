import sqlite3
import os
import sys
from decimal import Decimal
from contextlib import contextmanager

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import Config

class Database:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        self._connection = None
    
    def get_connection(self):
        if self._connection is None:
            os.makedirs(Config.DATA_DIR, exist_ok=True)
            self._connection = sqlite3.connect(Config.DATABASE_PATH)
            self._connection.row_factory = sqlite3.Row
        return self._connection
    
    def close(self):
        if self._connection is not None:
            self._connection.close()
            self._connection = None
    
    @contextmanager
    def transaction(self):
        conn = self.get_connection()
        try:
            conn.execute('BEGIN TRANSACTION')
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e


def decimal_to_float(value):
    if isinstance(value, Decimal):
        return float(value)
    return value

def float_to_decimal(value):
    if value is None:
        return Decimal('0')
    return Decimal(str(value))

def init_database():
    db = Database()
    conn = db.get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT,
            address TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            code TEXT UNIQUE,
            unit TEXT,
            price REAL,
            category TEXT,
            stock REAL,
            min_stock REAL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_no TEXT UNIQUE NOT NULL,
            customer_id INTEGER,
            total_amount REAL,
            status TEXT DEFAULT 'NEW',
            delivery_address TEXT,
            delivery_phone TEXT,
            delivery_time TEXT,
            remark TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (customer_id) REFERENCES customers (id)
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER,
            product_id INTEGER,
            quantity REAL,
            price REAL,
            amount REAL,
            FOREIGN KEY (order_id) REFERENCES orders (id),
            FOREIGN KEY (product_id) REFERENCES products (id)
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sorting_waves (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            wave_no TEXT UNIQUE NOT NULL,
            status TEXT DEFAULT 'PENDING',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            completed_at TIMESTAMP
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sorting_tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            wave_id INTEGER,
            order_id INTEGER,
            product_id INTEGER,
            quantity REAL,
            sorted_quantity REAL DEFAULT 0,
            status TEXT DEFAULT 'PENDING',
            sorted_at TIMESTAMP,
            FOREIGN KEY (wave_id) REFERENCES sorting_waves (id),
            FOREIGN KEY (order_id) REFERENCES orders (id),
            FOREIGN KEY (product_id) REFERENCES products (id)
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS weigh_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sorting_task_id INTEGER,
            weight REAL,
            operator TEXT,
            weighed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (sorting_task_id) REFERENCES sorting_tasks (id)
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS packing_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER,
            package_no TEXT UNIQUE,
            weight REAL,
            operator TEXT,
            packed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (order_id) REFERENCES orders (id)
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS delivery_routes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            route_no TEXT UNIQUE NOT NULL,
            driver_name TEXT,
            driver_phone TEXT,
            vehicle_no TEXT,
            status TEXT DEFAULT 'PENDING',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            started_at TIMESTAMP,
            completed_at TIMESTAMP
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS delivery_tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            route_id INTEGER,
            order_id INTEGER,
            sequence INTEGER,
            status TEXT DEFAULT 'PENDING',
            delivered_at TIMESTAMP,
            signature TEXT,
            FOREIGN KEY (route_id) REFERENCES delivery_routes (id),
            FOREIGN KEY (order_id) REFERENCES orders (id)
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS loss_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER,
            quantity REAL,
            reason TEXT,
            operator TEXT,
            recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (product_id) REFERENCES products (id)
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS settlement_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            settlement_date TEXT UNIQUE,
            total_orders INTEGER,
            total_amount REAL,
            total_loss REAL,
            operator TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    db.close()
