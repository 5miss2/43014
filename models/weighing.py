import sqlite3
from datetime import datetime
from . import Database

class WeighRecord:
    def __init__(self, id=None, sorting_task_id=None, weight=None, 
                 operator=None, weighed_at=None, product_name=None, order_no=None):
        self.id = id
        self.sorting_task_id = sorting_task_id
        self.weight = weight
        self.operator = operator
        self.weighed_at = weighed_at
        self.product_name = product_name
        self.order_no = order_no
    
    @staticmethod
    def create(sorting_task_id, weight, operator=None):
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            '''INSERT INTO weigh_records (sorting_task_id, weight, operator) 
               VALUES (?, ?, ?)''',
            (sorting_task_id, weight, operator)
        )
        record_id = cursor.lastrowid
        conn.commit()
        db.close()
        return WeighRecord(record_id, sorting_task_id, weight, operator)
    
    @staticmethod
    def get_by_id(record_id):
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT wr.*, p.name as product_name, o.order_no
            FROM weigh_records wr
            LEFT JOIN sorting_tasks st ON wr.sorting_task_id = st.id
            LEFT JOIN products p ON st.product_id = p.id
            LEFT JOIN orders o ON st.order_id = o.id
            WHERE wr.id = ?
        ''', (record_id,))
        row = cursor.fetchone()
        db.close()
        if row:
            return WeighRecord(
                id=row['id'],
                sorting_task_id=row['sorting_task_id'],
                weight=row['weight'],
                operator=row['operator'],
                weighed_at=row['weighed_at'],
                product_name=row['product_name'],
                order_no=row['order_no']
            )
        return None
    
    @staticmethod
    def get_by_sorting_task_id(sorting_task_id):
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT wr.*, p.name as product_name, o.order_no
            FROM weigh_records wr
            LEFT JOIN sorting_tasks st ON wr.sorting_task_id = st.id
            LEFT JOIN products p ON st.product_id = p.id
            LEFT JOIN orders o ON st.order_id = o.id
            WHERE wr.sorting_task_id = ?
            ORDER BY wr.weighed_at DESC
        ''', (sorting_task_id,))
        rows = cursor.fetchall()
        db.close()
        records = []
        for row in rows:
            records.append(WeighRecord(
                id=row['id'],
                sorting_task_id=row['sorting_task_id'],
                weight=row['weight'],
                operator=row['operator'],
                weighed_at=row['weighed_at'],
                product_name=row['product_name'],
                order_no=row['order_no']
            ))
        return records
    
    @staticmethod
    def get_by_date(start_date, end_date):
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT wr.*, p.name as product_name, o.order_no
            FROM weigh_records wr
            LEFT JOIN sorting_tasks st ON wr.sorting_task_id = st.id
            LEFT JOIN products p ON st.product_id = p.id
            LEFT JOIN orders o ON st.order_id = o.id
            WHERE date(wr.weighed_at) BETWEEN ? AND ?
            ORDER BY wr.weighed_at DESC
        ''', (start_date, end_date))
        rows = cursor.fetchall()
        db.close()
        records = []
        for row in rows:
            records.append(WeighRecord(
                id=row['id'],
                sorting_task_id=row['sorting_task_id'],
                weight=row['weight'],
                operator=row['operator'],
                weighed_at=row['weighed_at'],
                product_name=row['product_name'],
                order_no=row['order_no']
            ))
        return records
    
    @staticmethod
    def get_all():
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT wr.*, p.name as product_name, o.order_no
            FROM weigh_records wr
            LEFT JOIN sorting_tasks st ON wr.sorting_task_id = st.id
            LEFT JOIN products p ON st.product_id = p.id
            LEFT JOIN orders o ON st.order_id = o.id
            ORDER BY wr.weighed_at DESC
        ''')
        rows = cursor.fetchall()
        db.close()
        records = []
        for row in rows:
            records.append(WeighRecord(
                id=row['id'],
                sorting_task_id=row['sorting_task_id'],
                weight=row['weight'],
                operator=row['operator'],
                weighed_at=row['weighed_at'],
                product_name=row['product_name'],
                order_no=row['order_no']
            ))
        return records
