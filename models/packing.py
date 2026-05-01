import sqlite3
from datetime import datetime
from . import Database

class PackingRecord:
    def __init__(self, id=None, order_id=None, package_no=None, weight=None,
                 operator=None, packed_at=None, order_no=None, customer_name=None):
        self.id = id
        self.order_id = order_id
        self.package_no = package_no
        self.weight = weight
        self.operator = operator
        self.packed_at = packed_at
        self.order_no = order_no
        self.customer_name = customer_name
    
    @staticmethod
    def generate_package_no():
        now = datetime.now()
        date_str = now.strftime('%Y%m%d%H%M%S')
        return f'PKG{date_str}'
    
    @staticmethod
    def create(order_id, weight=None, operator=None):
        package_no = PackingRecord.generate_package_no()
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            '''INSERT INTO packing_records (order_id, package_no, weight, operator) 
               VALUES (?, ?, ?, ?)''',
            (order_id, package_no, weight, operator)
        )
        record_id = cursor.lastrowid
        conn.commit()
        db.close()
        return PackingRecord(record_id, order_id, package_no, weight, operator)
    
    @staticmethod
    def get_by_id(record_id):
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT pr.*, o.order_no, c.name as customer_name
            FROM packing_records pr
            LEFT JOIN orders o ON pr.order_id = o.id
            LEFT JOIN customers c ON o.customer_id = c.id
            WHERE pr.id = ?
        ''', (record_id,))
        row = cursor.fetchone()
        db.close()
        if row:
            return PackingRecord(
                id=row['id'],
                order_id=row['order_id'],
                package_no=row['package_no'],
                weight=row['weight'],
                operator=row['operator'],
                packed_at=row['packed_at'],
                order_no=row['order_no'],
                customer_name=row['customer_name']
            )
        return None
    
    @staticmethod
    def get_by_order_id(order_id):
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT pr.*, o.order_no, c.name as customer_name
            FROM packing_records pr
            LEFT JOIN orders o ON pr.order_id = o.id
            LEFT JOIN customers c ON o.customer_id = c.id
            WHERE pr.order_id = ?
            ORDER BY pr.packed_at DESC
        ''', (order_id,))
        rows = cursor.fetchall()
        db.close()
        records = []
        for row in rows:
            records.append(PackingRecord(
                id=row['id'],
                order_id=row['order_id'],
                package_no=row['package_no'],
                weight=row['weight'],
                operator=row['operator'],
                packed_at=row['packed_at'],
                order_no=row['order_no'],
                customer_name=row['customer_name']
            ))
        return records
    
    @staticmethod
    def get_by_package_no(package_no):
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT pr.*, o.order_no, c.name as customer_name
            FROM packing_records pr
            LEFT JOIN orders o ON pr.order_id = o.id
            LEFT JOIN customers c ON o.customer_id = c.id
            WHERE pr.package_no = ?
        ''', (package_no,))
        row = cursor.fetchone()
        db.close()
        if row:
            return PackingRecord(
                id=row['id'],
                order_id=row['order_id'],
                package_no=row['package_no'],
                weight=row['weight'],
                operator=row['operator'],
                packed_at=row['packed_at'],
                order_no=row['order_no'],
                customer_name=row['customer_name']
            )
        return None
    
    @staticmethod
    def get_by_date(start_date, end_date):
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT pr.*, o.order_no, c.name as customer_name
            FROM packing_records pr
            LEFT JOIN orders o ON pr.order_id = o.id
            LEFT JOIN customers c ON o.customer_id = c.id
            WHERE date(pr.packed_at) BETWEEN ? AND ?
            ORDER BY pr.packed_at DESC
        ''', (start_date, end_date))
        rows = cursor.fetchall()
        db.close()
        records = []
        for row in rows:
            records.append(PackingRecord(
                id=row['id'],
                order_id=row['order_id'],
                package_no=row['package_no'],
                weight=row['weight'],
                operator=row['operator'],
                packed_at=row['packed_at'],
                order_no=row['order_no'],
                customer_name=row['customer_name']
            ))
        return records
    
    @staticmethod
    def get_all():
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT pr.*, o.order_no, c.name as customer_name
            FROM packing_records pr
            LEFT JOIN orders o ON pr.order_id = o.id
            LEFT JOIN customers c ON o.customer_id = c.id
            ORDER BY pr.packed_at DESC
        ''')
        rows = cursor.fetchall()
        db.close()
        records = []
        for row in rows:
            records.append(PackingRecord(
                id=row['id'],
                order_id=row['order_id'],
                package_no=row['package_no'],
                weight=row['weight'],
                operator=row['operator'],
                packed_at=row['packed_at'],
                order_no=row['order_no'],
                customer_name=row['customer_name']
            ))
        return records
    
    def update(self):
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            'UPDATE packing_records SET weight = ?, operator = ? WHERE id = ?',
            (self.weight, self.operator, self.id)
        )
        conn.commit()
        db.close()
