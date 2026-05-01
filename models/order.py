import sqlite3
from datetime import datetime
from . import Database
from config import Config

class OrderItem:
    def __init__(self, id=None, order_id=None, product_id=None, quantity=None, 
                 price=None, amount=None, product_name=None):
        self.id = id
        self.order_id = order_id
        self.product_id = product_id
        self.quantity = quantity
        self.price = price
        self.amount = amount
        self.product_name = product_name
    
    @staticmethod
    def create(order_id, product_id, quantity, price):
        amount = quantity * price
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO order_items (order_id, product_id, quantity, price, amount) VALUES (?, ?, ?, ?, ?)',
            (order_id, product_id, quantity, price, amount)
        )
        item_id = cursor.lastrowid
        conn.commit()
        db.close()
        return OrderItem(item_id, order_id, product_id, quantity, price, amount)
    
    @staticmethod
    def get_by_order_id(order_id):
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT oi.*, p.name as product_name
            FROM order_items oi
            LEFT JOIN products p ON oi.product_id = p.id
            WHERE oi.order_id = ?
        ''', (order_id,))
        rows = cursor.fetchall()
        db.close()
        items = []
        for row in rows:
            items.append(OrderItem(
                id=row['id'],
                order_id=row['order_id'],
                product_id=row['product_id'],
                quantity=row['quantity'],
                price=row['price'],
                amount=row['amount'],
                product_name=row['product_name']
            ))
        return items


class Order:
    def __init__(self, id=None, order_no=None, customer_id=None, total_amount=None,
                 status=None, delivery_address=None, delivery_phone=None, 
                 delivery_time=None, remark=None, created_at=None, updated_at=None,
                 customer_name=None):
        self.id = id
        self.order_no = order_no
        self.customer_id = customer_id
        self.total_amount = total_amount
        self.status = status or 'NEW'
        self.delivery_address = delivery_address
        self.delivery_phone = delivery_phone
        self.delivery_time = delivery_time
        self.remark = remark
        self.created_at = created_at
        self.updated_at = updated_at
        self.customer_name = customer_name
        self._items = None
    
    @staticmethod
    def generate_order_no():
        now = datetime.now()
        date_str = now.strftime('%Y%m%d%H%M%S')
        return f'ORD{date_str}'
    
    @staticmethod
    def create(customer_id, delivery_address, delivery_phone, delivery_time=None, remark=None):
        order_no = Order.generate_order_no()
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            '''INSERT INTO orders (order_no, customer_id, total_amount, status, 
               delivery_address, delivery_phone, delivery_time, remark) 
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
            (order_no, customer_id, 0, 'NEW', delivery_address, delivery_phone, delivery_time, remark)
        )
        order_id = cursor.lastrowid
        conn.commit()
        db.close()
        return Order(order_id, order_no, customer_id, 0, 'NEW', 
                    delivery_address, delivery_phone, delivery_time, remark)
    
    @staticmethod
    def get_by_id(order_id):
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT o.*, c.name as customer_name
            FROM orders o
            LEFT JOIN customers c ON o.customer_id = c.id
            WHERE o.id = ?
        ''', (order_id,))
        row = cursor.fetchone()
        db.close()
        if row:
            return Order(
                id=row['id'],
                order_no=row['order_no'],
                customer_id=row['customer_id'],
                total_amount=row['total_amount'],
                status=row['status'],
                delivery_address=row['delivery_address'],
                delivery_phone=row['delivery_phone'],
                delivery_time=row['delivery_time'],
                remark=row['remark'],
                created_at=row['created_at'],
                updated_at=row['updated_at'],
                customer_name=row['customer_name']
            )
        return None
    
    @staticmethod
    def get_by_order_no(order_no):
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT o.*, c.name as customer_name
            FROM orders o
            LEFT JOIN customers c ON o.customer_id = c.id
            WHERE o.order_no = ?
        ''', (order_no,))
        row = cursor.fetchone()
        db.close()
        if row:
            return Order(
                id=row['id'],
                order_no=row['order_no'],
                customer_id=row['customer_id'],
                total_amount=row['total_amount'],
                status=row['status'],
                delivery_address=row['delivery_address'],
                delivery_phone=row['delivery_phone'],
                delivery_time=row['delivery_time'],
                remark=row['remark'],
                created_at=row['created_at'],
                updated_at=row['updated_at'],
                customer_name=row['customer_name']
            )
        return None
    
    @staticmethod
    def get_all(status=None):
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        if status:
            cursor.execute('''
                SELECT o.*, c.name as customer_name
                FROM orders o
                LEFT JOIN customers c ON o.customer_id = c.id
                WHERE o.status = ?
                ORDER BY o.created_at DESC
            ''', (status,))
        else:
            cursor.execute('''
                SELECT o.*, c.name as customer_name
                FROM orders o
                LEFT JOIN customers c ON o.customer_id = c.id
                ORDER BY o.created_at DESC
            ''')
        rows = cursor.fetchall()
        db.close()
        orders = []
        for row in rows:
            orders.append(Order(
                id=row['id'],
                order_no=row['order_no'],
                customer_id=row['customer_id'],
                total_amount=row['total_amount'],
                status=row['status'],
                delivery_address=row['delivery_address'],
                delivery_phone=row['delivery_phone'],
                delivery_time=row['delivery_time'],
                remark=row['remark'],
                created_at=row['created_at'],
                updated_at=row['updated_at'],
                customer_name=row['customer_name']
            ))
        return orders
    
    @staticmethod
    def get_by_date(start_date, end_date):
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT o.*, c.name as customer_name
            FROM orders o
            LEFT JOIN customers c ON o.customer_id = c.id
            WHERE date(o.created_at) BETWEEN ? AND ?
            ORDER BY o.created_at DESC
        ''', (start_date, end_date))
        rows = cursor.fetchall()
        db.close()
        orders = []
        for row in rows:
            orders.append(Order(
                id=row['id'],
                order_no=row['order_no'],
                customer_id=row['customer_id'],
                total_amount=row['total_amount'],
                status=row['status'],
                delivery_address=row['delivery_address'],
                delivery_phone=row['delivery_phone'],
                delivery_time=row['delivery_time'],
                remark=row['remark'],
                created_at=row['created_at'],
                updated_at=row['updated_at'],
                customer_name=row['customer_name']
            ))
        return orders
    
    def get_items(self):
        if self._items is None:
            self._items = OrderItem.get_by_order_id(self.id)
        return self._items
    
    def add_item(self, product_id, quantity, price):
        item = OrderItem.create(self.id, product_id, quantity, price)
        if self._items is None:
            self._items = []
        self._items.append(item)
        self._update_total_amount()
        return item
    
    def _update_total_amount(self):
        items = self.get_items()
        total_amount = sum(item.amount for item in items)
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            'UPDATE orders SET total_amount = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?',
            (total_amount, self.id)
        )
        conn.commit()
        db.close()
        self.total_amount = total_amount
    
    def update_status(self, status):
        if status in Config.ORDER_STATUS:
            db = Database()
            conn = db.get_connection()
            cursor = conn.cursor()
            cursor.execute(
                'UPDATE orders SET status = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?',
                (status, self.id)
            )
            conn.commit()
            db.close()
            self.status = status
            return True
        return False
    
    def update(self):
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            '''UPDATE orders SET delivery_address = ?, delivery_phone = ?, 
               delivery_time = ?, remark = ?, updated_at = CURRENT_TIMESTAMP 
               WHERE id = ?''',
            (self.delivery_address, self.delivery_phone, self.delivery_time, self.remark, self.id)
        )
        conn.commit()
        db.close()
    
    def delete(self):
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM order_items WHERE order_id = ?', (self.id,))
        cursor.execute('DELETE FROM orders WHERE id = ?', (self.id,))
        conn.commit()
        db.close()
    
    def get_status_display(self):
        return Config.ORDER_STATUS.get(self.status, self.status)
