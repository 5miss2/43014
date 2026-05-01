import sqlite3
from . import Database

class Product:
    def __init__(self, id=None, name=None, code=None, unit=None, price=None, 
                 category=None, stock=None, min_stock=0, created_at=None):
        self.id = id
        self.name = name
        self.code = code
        self.unit = unit
        self.price = price
        self.category = category
        self.stock = stock
        self.min_stock = min_stock
        self.created_at = created_at
    
    @staticmethod
    def create(name, code=None, unit=None, price=None, category=None, stock=0, min_stock=0):
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO products (name, code, unit, price, category, stock, min_stock) VALUES (?, ?, ?, ?, ?, ?, ?)',
            (name, code, unit, price, category, stock, min_stock)
        )
        product_id = cursor.lastrowid
        conn.commit()
        db.close()
        return Product(product_id, name, code, unit, price, category, stock, min_stock)
    
    @staticmethod
    def get_by_id(product_id):
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM products WHERE id = ?', (product_id,))
        row = cursor.fetchone()
        db.close()
        if row:
            return Product(
                id=row['id'],
                name=row['name'],
                code=row['code'],
                unit=row['unit'],
                price=row['price'],
                category=row['category'],
                stock=row['stock'],
                min_stock=row['min_stock'],
                created_at=row['created_at']
            )
        return None
    
    @staticmethod
    def get_by_code(code):
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM products WHERE code = ?', (code,))
        row = cursor.fetchone()
        db.close()
        if row:
            return Product(
                id=row['id'],
                name=row['name'],
                code=row['code'],
                unit=row['unit'],
                price=row['price'],
                category=row['category'],
                stock=row['stock'],
                min_stock=row['min_stock'],
                created_at=row['created_at']
            )
        return None
    
    @staticmethod
    def get_all():
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM products ORDER BY created_at DESC')
        rows = cursor.fetchall()
        db.close()
        products = []
        for row in rows:
            products.append(Product(
                id=row['id'],
                name=row['name'],
                code=row['code'],
                unit=row['unit'],
                price=row['price'],
                category=row['category'],
                stock=row['stock'],
                min_stock=row['min_stock'],
                created_at=row['created_at']
            ))
        return products
    
    @staticmethod
    def get_by_category(category):
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM products WHERE category = ? ORDER BY created_at DESC', (category,))
        rows = cursor.fetchall()
        db.close()
        products = []
        for row in rows:
            products.append(Product(
                id=row['id'],
                name=row['name'],
                code=row['code'],
                unit=row['unit'],
                price=row['price'],
                category=row['category'],
                stock=row['stock'],
                min_stock=row['min_stock'],
                created_at=row['created_at']
            ))
        return products
    
    def update(self):
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            'UPDATE products SET name = ?, code = ?, unit = ?, price = ?, category = ?, stock = ?, min_stock = ? WHERE id = ?',
            (self.name, self.code, self.unit, self.price, self.category, self.stock, self.min_stock, self.id)
        )
        conn.commit()
        db.close()
    
    def update_stock(self, quantity):
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            'UPDATE products SET stock = stock + ? WHERE id = ?',
            (quantity, self.id)
        )
        conn.commit()
        db.close()
    
    def delete(self):
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM products WHERE id = ?', (self.id,))
        conn.commit()
        db.close()
    
    def is_low_stock(self):
        return self.stock <= self.min_stock
