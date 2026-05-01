import sqlite3
from datetime import datetime
from . import Database
from config import Config

class DeliveryTask:
    def __init__(self, id=None, route_id=None, order_id=None, sequence=None, 
                 status='PENDING', delivered_at=None, signature=None,
                 order_no=None, customer_name=None, delivery_address=None, 
                 delivery_phone=None, total_amount=None):
        self.id = id
        self.route_id = route_id
        self.order_id = order_id
        self.sequence = sequence
        self.status = status
        self.delivered_at = delivered_at
        self.signature = signature
        self.order_no = order_no
        self.customer_name = customer_name
        self.delivery_address = delivery_address
        self.delivery_phone = delivery_phone
        self.total_amount = total_amount
    
    @staticmethod
    def create(route_id, order_id, sequence):
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            '''INSERT INTO delivery_tasks (route_id, order_id, sequence, status) 
               VALUES (?, ?, ?, 'PENDING')''',
            (route_id, order_id, sequence)
        )
        task_id = cursor.lastrowid
        conn.commit()
        db.close()
        return DeliveryTask(task_id, route_id, order_id, sequence)
    
    @staticmethod
    def get_by_id(task_id):
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT dt.*, o.order_no, c.name as customer_name, 
                   o.delivery_address, o.delivery_phone, o.total_amount
            FROM delivery_tasks dt
            LEFT JOIN orders o ON dt.order_id = o.id
            LEFT JOIN customers c ON o.customer_id = c.id
            WHERE dt.id = ?
        ''', (task_id,))
        row = cursor.fetchone()
        db.close()
        if row:
            return DeliveryTask(
                id=row['id'],
                route_id=row['route_id'],
                order_id=row['order_id'],
                sequence=row['sequence'],
                status=row['status'],
                delivered_at=row['delivered_at'],
                signature=row['signature'],
                order_no=row['order_no'],
                customer_name=row['customer_name'],
                delivery_address=row['delivery_address'],
                delivery_phone=row['delivery_phone'],
                total_amount=row['total_amount']
            )
        return None
    
    @staticmethod
    def get_by_route_id(route_id):
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT dt.*, o.order_no, c.name as customer_name, 
                   o.delivery_address, o.delivery_phone, o.total_amount
            FROM delivery_tasks dt
            LEFT JOIN orders o ON dt.order_id = o.id
            LEFT JOIN customers c ON o.customer_id = c.id
            WHERE dt.route_id = ?
            ORDER BY dt.sequence
        ''', (route_id,))
        rows = cursor.fetchall()
        db.close()
        tasks = []
        for row in rows:
            tasks.append(DeliveryTask(
                id=row['id'],
                route_id=row['route_id'],
                order_id=row['order_id'],
                sequence=row['sequence'],
                status=row['status'],
                delivered_at=row['delivered_at'],
                signature=row['signature'],
                order_no=row['order_no'],
                customer_name=row['customer_name'],
                delivery_address=row['delivery_address'],
                delivery_phone=row['delivery_phone'],
                total_amount=row['total_amount']
            ))
        return tasks
    
    @staticmethod
    def get_by_status(status):
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT dt.*, o.order_no, c.name as customer_name, 
                   o.delivery_address, o.delivery_phone, o.total_amount
            FROM delivery_tasks dt
            LEFT JOIN orders o ON dt.order_id = o.id
            LEFT JOIN customers c ON o.customer_id = c.id
            WHERE dt.status = ?
            ORDER BY dt.sequence
        ''', (status,))
        rows = cursor.fetchall()
        db.close()
        tasks = []
        for row in rows:
            tasks.append(DeliveryTask(
                id=row['id'],
                route_id=row['route_id'],
                order_id=row['order_id'],
                sequence=row['sequence'],
                status=row['status'],
                delivered_at=row['delivered_at'],
                signature=row['signature'],
                order_no=row['order_no'],
                customer_name=row['customer_name'],
                delivery_address=row['delivery_address'],
                delivery_phone=row['delivery_phone'],
                total_amount=row['total_amount']
            ))
        return tasks
    
    def start_delivery(self):
        self.status = 'IN_PROGRESS'
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            'UPDATE delivery_tasks SET status = ? WHERE id = ?',
            (self.status, self.id)
        )
        conn.commit()
        db.close()
    
    def confirm_delivery(self, signature=None):
        self.status = 'COMPLETED'
        self.delivered_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        self.signature = signature
        
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            '''UPDATE delivery_tasks SET status = ?, delivered_at = ?, signature = ? 
               WHERE id = ?''',
            (self.status, self.delivered_at, self.signature, self.id)
        )
        conn.commit()
        db.close()
    
    def update_status(self, status):
        if status in Config.DELIVERY_STATUS:
            self.status = status
            db = Database()
            conn = db.get_connection()
            cursor = conn.cursor()
            cursor.execute(
                'UPDATE delivery_tasks SET status = ? WHERE id = ?',
                (status, self.id)
            )
            conn.commit()
            db.close()
            return True
        return False
    
    def get_status_display(self):
        return Config.DELIVERY_STATUS.get(self.status, self.status)


class DeliveryRoute:
    def __init__(self, id=None, route_no=None, driver_name=None, driver_phone=None,
                 vehicle_no=None, status='PENDING', created_at=None, started_at=None,
                 completed_at=None, tasks=None):
        self.id = id
        self.route_no = route_no
        self.driver_name = driver_name
        self.driver_phone = driver_phone
        self.vehicle_no = vehicle_no
        self.status = status
        self.created_at = created_at
        self.started_at = started_at
        self.completed_at = completed_at
        self._tasks = tasks
    
    @staticmethod
    def generate_route_no():
        now = datetime.now()
        date_str = now.strftime('%Y%m%d%H%M%S')
        return f'ROUTE{date_str}'
    
    @staticmethod
    def create(driver_name=None, driver_phone=None, vehicle_no=None):
        route_no = DeliveryRoute.generate_route_no()
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            '''INSERT INTO delivery_routes (route_no, driver_name, driver_phone, vehicle_no, status) 
               VALUES (?, ?, ?, ?, 'PENDING')''',
            (route_no, driver_name, driver_phone, vehicle_no)
        )
        route_id = cursor.lastrowid
        conn.commit()
        db.close()
        return DeliveryRoute(route_id, route_no, driver_name, driver_phone, vehicle_no)
    
    @staticmethod
    def get_by_id(route_id):
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM delivery_routes WHERE id = ?', (route_id,))
        row = cursor.fetchone()
        db.close()
        if row:
            return DeliveryRoute(
                id=row['id'],
                route_no=row['route_no'],
                driver_name=row['driver_name'],
                driver_phone=row['driver_phone'],
                vehicle_no=row['vehicle_no'],
                status=row['status'],
                created_at=row['created_at'],
                started_at=row['started_at'],
                completed_at=row['completed_at']
            )
        return None
    
    @staticmethod
    def get_by_route_no(route_no):
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM delivery_routes WHERE route_no = ?', (route_no,))
        row = cursor.fetchone()
        db.close()
        if row:
            return DeliveryRoute(
                id=row['id'],
                route_no=row['route_no'],
                driver_name=row['driver_name'],
                driver_phone=row['driver_phone'],
                vehicle_no=row['vehicle_no'],
                status=row['status'],
                created_at=row['created_at'],
                started_at=row['started_at'],
                completed_at=row['completed_at']
            )
        return None
    
    @staticmethod
    def get_all():
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM delivery_routes ORDER BY created_at DESC')
        rows = cursor.fetchall()
        db.close()
        routes = []
        for row in rows:
            routes.append(DeliveryRoute(
                id=row['id'],
                route_no=row['route_no'],
                driver_name=row['driver_name'],
                driver_phone=row['driver_phone'],
                vehicle_no=row['vehicle_no'],
                status=row['status'],
                created_at=row['created_at'],
                started_at=row['started_at'],
                completed_at=row['completed_at']
            ))
        return routes
    
    @staticmethod
    def get_by_status(status):
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM delivery_routes WHERE status = ? ORDER BY created_at DESC', (status,))
        rows = cursor.fetchall()
        db.close()
        routes = []
        for row in rows:
            routes.append(DeliveryRoute(
                id=row['id'],
                route_no=row['route_no'],
                driver_name=row['driver_name'],
                driver_phone=row['driver_phone'],
                vehicle_no=row['vehicle_no'],
                status=row['status'],
                created_at=row['created_at'],
                started_at=row['started_at'],
                completed_at=row['completed_at']
            ))
        return routes
    
    def get_tasks(self):
        if self._tasks is None:
            self._tasks = DeliveryTask.get_by_route_id(self.id)
        return self._tasks
    
    def add_task(self, order_id, sequence=None):
        if sequence is None:
            tasks = self.get_tasks()
            sequence = len(tasks) + 1
        task = DeliveryTask.create(self.id, order_id, sequence)
        if self._tasks is None:
            self._tasks = []
        self._tasks.append(task)
        return task
    
    def add_orders(self, order_ids):
        for idx, order_id in enumerate(order_ids):
            self.add_task(order_id, idx + 1)
    
    def start(self):
        self.status = 'IN_PROGRESS'
        self.started_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            'UPDATE delivery_routes SET status = ?, started_at = ? WHERE id = ?',
            (self.status, self.started_at, self.id)
        )
        conn.commit()
        db.close()
    
    def complete(self):
        self.status = 'COMPLETED'
        self.completed_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            'UPDATE delivery_routes SET status = ?, completed_at = ? WHERE id = ?',
            (self.status, self.completed_at, self.id)
        )
        conn.commit()
        db.close()
    
    def update(self):
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            '''UPDATE delivery_routes SET driver_name = ?, driver_phone = ?, vehicle_no = ? 
               WHERE id = ?''',
            (self.driver_name, self.driver_phone, self.vehicle_no, self.id)
        )
        conn.commit()
        db.close()
    
    def check_all_tasks_completed(self):
        tasks = self.get_tasks()
        if not tasks:
            return False
        return all(task.status == 'COMPLETED' for task in tasks)
    
    def get_statistics(self):
        tasks = self.get_tasks()
        total_tasks = len(tasks)
        completed_tasks = sum(1 for task in tasks if task.status == 'COMPLETED')
        in_progress_tasks = sum(1 for task in tasks if task.status == 'IN_PROGRESS')
        pending_tasks = sum(1 for task in tasks if task.status == 'PENDING')
        
        total_amount = sum(task.total_amount or 0 for task in tasks)
        
        return {
            'total_tasks': total_tasks,
            'completed_tasks': completed_tasks,
            'in_progress_tasks': in_progress_tasks,
            'pending_tasks': pending_tasks,
            'total_amount': total_amount,
            'completion_rate': (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0
        }
    
    def get_status_display(self):
        return Config.DELIVERY_STATUS.get(self.status, self.status)
