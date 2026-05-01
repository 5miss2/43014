import sqlite3
from datetime import datetime
from . import Database

class LossRecord:
    def __init__(self, id=None, product_id=None, quantity=None, reason=None,
                 operator=None, recorded_at=None, product_name=None, product_code=None):
        self.id = id
        self.product_id = product_id
        self.quantity = quantity
        self.reason = reason
        self.operator = operator
        self.recorded_at = recorded_at
        self.product_name = product_name
        self.product_code = product_code
    
    @staticmethod
    def create(product_id, quantity, reason=None, operator=None):
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            '''INSERT INTO loss_records (product_id, quantity, reason, operator) 
               VALUES (?, ?, ?, ?)''',
            (product_id, quantity, reason, operator)
        )
        record_id = cursor.lastrowid
        conn.commit()
        db.close()
        return LossRecord(record_id, product_id, quantity, reason, operator)
    
    @staticmethod
    def get_by_id(record_id):
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT lr.*, p.name as product_name, p.code as product_code
            FROM loss_records lr
            LEFT JOIN products p ON lr.product_id = p.id
            WHERE lr.id = ?
        ''', (record_id,))
        row = cursor.fetchone()
        db.close()
        if row:
            return LossRecord(
                id=row['id'],
                product_id=row['product_id'],
                quantity=row['quantity'],
                reason=row['reason'],
                operator=row['operator'],
                recorded_at=row['recorded_at'],
                product_name=row['product_name'],
                product_code=row['product_code']
            )
        return None
    
    @staticmethod
    def get_by_product_id(product_id):
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT lr.*, p.name as product_name, p.code as product_code
            FROM loss_records lr
            LEFT JOIN products p ON lr.product_id = p.id
            WHERE lr.product_id = ?
            ORDER BY lr.recorded_at DESC
        ''', (product_id,))
        rows = cursor.fetchall()
        db.close()
        records = []
        for row in rows:
            records.append(LossRecord(
                id=row['id'],
                product_id=row['product_id'],
                quantity=row['quantity'],
                reason=row['reason'],
                operator=row['operator'],
                recorded_at=row['recorded_at'],
                product_name=row['product_name'],
                product_code=row['product_code']
            ))
        return records
    
    @staticmethod
    def get_by_date(start_date, end_date):
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT lr.*, p.name as product_name, p.code as product_code
            FROM loss_records lr
            LEFT JOIN products p ON lr.product_id = p.id
            WHERE date(lr.recorded_at) BETWEEN ? AND ?
            ORDER BY lr.recorded_at DESC
        ''', (start_date, end_date))
        rows = cursor.fetchall()
        db.close()
        records = []
        for row in rows:
            records.append(LossRecord(
                id=row['id'],
                product_id=row['product_id'],
                quantity=row['quantity'],
                reason=row['reason'],
                operator=row['operator'],
                recorded_at=row['recorded_at'],
                product_name=row['product_name'],
                product_code=row['product_code']
            ))
        return records
    
    @staticmethod
    def get_all():
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT lr.*, p.name as product_name, p.code as product_code
            FROM loss_records lr
            LEFT JOIN products p ON lr.product_id = p.id
            ORDER BY lr.recorded_at DESC
        ''')
        rows = cursor.fetchall()
        db.close()
        records = []
        for row in rows:
            records.append(LossRecord(
                id=row['id'],
                product_id=row['product_id'],
                quantity=row['quantity'],
                reason=row['reason'],
                operator=row['operator'],
                recorded_at=row['recorded_at'],
                product_name=row['product_name'],
                product_code=row['product_code']
            ))
        return records
    
    def update(self):
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            '''UPDATE loss_records SET quantity = ?, reason = ?, operator = ? 
               WHERE id = ?''',
            (self.quantity, self.reason, self.operator, self.id)
        )
        conn.commit()
        db.close()


class SettlementRecord:
    def __init__(self, id=None, settlement_date=None, total_orders=None,
                 total_amount=None, total_loss=None, operator=None, created_at=None):
        self.id = id
        self.settlement_date = settlement_date
        self.total_orders = total_orders
        self.total_amount = total_amount
        self.total_loss = total_loss
        self.operator = operator
        self.created_at = created_at
    
    @staticmethod
    def create(settlement_date, total_orders, total_amount, total_loss, operator=None):
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            '''INSERT INTO settlement_records 
               (settlement_date, total_orders, total_amount, total_loss, operator) 
               VALUES (?, ?, ?, ?, ?)''',
            (settlement_date, total_orders, total_amount, total_loss, operator)
        )
        record_id = cursor.lastrowid
        conn.commit()
        db.close()
        return SettlementRecord(record_id, settlement_date, total_orders, total_amount, total_loss, operator)
    
    @staticmethod
    def get_by_id(record_id):
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM settlement_records WHERE id = ?', (record_id,))
        row = cursor.fetchone()
        db.close()
        if row:
            return SettlementRecord(
                id=row['id'],
                settlement_date=row['settlement_date'],
                total_orders=row['total_orders'],
                total_amount=row['total_amount'],
                total_loss=row['total_loss'],
                operator=row['operator'],
                created_at=row['created_at']
            )
        return None
    
    @staticmethod
    def get_by_date(settlement_date):
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM settlement_records WHERE settlement_date = ?', (settlement_date,))
        row = cursor.fetchone()
        db.close()
        if row:
            return SettlementRecord(
                id=row['id'],
                settlement_date=row['settlement_date'],
                total_orders=row['total_orders'],
                total_amount=row['total_amount'],
                total_loss=row['total_loss'],
                operator=row['operator'],
                created_at=row['created_at']
            )
        return None
    
    @staticmethod
    def get_by_date_range(start_date, end_date):
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM settlement_records 
            WHERE settlement_date BETWEEN ? AND ?
            ORDER BY settlement_date DESC
        ''', (start_date, end_date))
        rows = cursor.fetchall()
        db.close()
        records = []
        for row in rows:
            records.append(SettlementRecord(
                id=row['id'],
                settlement_date=row['settlement_date'],
                total_orders=row['total_orders'],
                total_amount=row['total_amount'],
                total_loss=row['total_loss'],
                operator=row['operator'],
                created_at=row['created_at']
            ))
        return records
    
    @staticmethod
    def get_all():
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM settlement_records ORDER BY settlement_date DESC')
        rows = cursor.fetchall()
        db.close()
        records = []
        for row in rows:
            records.append(SettlementRecord(
                id=row['id'],
                settlement_date=row['settlement_date'],
                total_orders=row['total_orders'],
                total_amount=row['total_amount'],
                total_loss=row['total_loss'],
                operator=row['operator'],
                created_at=row['created_at']
            ))
        return records
