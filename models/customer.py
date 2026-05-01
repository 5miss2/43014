import sqlite3
from . import Database

class Customer:
    def __init__(self, id=None, name=None, phone=None, address=None, created_at=None):
        self.id = id
        self.name = name
        self.phone = phone
        self.address = address
        self.created_at = created_at
    
    @staticmethod
    def create(name, phone=None, address=None):
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO customers (name, phone, address) VALUES (?, ?, ?)',
            (name, phone, address)
        )
        customer_id = cursor.lastrowid
        conn.commit()
        db.close()
        return Customer(customer_id, name, phone, address)
    
    @staticmethod
    def get_by_id(customer_id):
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM customers WHERE id = ?', (customer_id,))
        row = cursor.fetchone()
        db.close()
        if row:
            return Customer(
                id=row['id'],
                name=row['name'],
                phone=row['phone'],
                address=row['address'],
                created_at=row['created_at']
            )
        return None
    
    @staticmethod
    def get_all():
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM customers ORDER BY created_at DESC')
        rows = cursor.fetchall()
        db.close()
        customers = []
        for row in rows:
            customers.append(Customer(
                id=row['id'],
                name=row['name'],
                phone=row['phone'],
                address=row['address'],
                created_at=row['created_at']
            ))
        return customers
    
    def update(self):
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            'UPDATE customers SET name = ?, phone = ?, address = ? WHERE id = ?',
            (self.name, self.phone, self.address, self.id)
        )
        conn.commit()
        db.close()
    
    def delete(self):
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM customers WHERE id = ?', (self.id,))
        conn.commit()
        db.close()
