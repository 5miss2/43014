import sqlite3
from datetime import datetime
from . import Database
from config import Config

class SortingTask:
    def __init__(self, id=None, wave_id=None, order_id=None, product_id=None, 
                 quantity=None, sorted_quantity=0, status='PENDING', sorted_at=None,
                 order_no=None, product_name=None, product_code=None):
        self.id = id
        self.wave_id = wave_id
        self.order_id = order_id
        self.product_id = product_id
        self.quantity = quantity
        self.sorted_quantity = sorted_quantity
        self.status = status
        self.sorted_at = sorted_at
        self.order_no = order_no
        self.product_name = product_name
        self.product_code = product_code
    
    @staticmethod
    def create(wave_id, order_id, product_id, quantity):
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            '''INSERT INTO sorting_tasks (wave_id, order_id, product_id, quantity, sorted_quantity, status) 
               VALUES (?, ?, ?, ?, 0, 'PENDING')''',
            (wave_id, order_id, product_id, quantity)
        )
        task_id = cursor.lastrowid
        conn.commit()
        db.close()
        return SortingTask(task_id, wave_id, order_id, product_id, quantity)
    
    @staticmethod
    def get_by_id(task_id):
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT st.*, o.order_no, p.name as product_name, p.code as product_code
            FROM sorting_tasks st
            LEFT JOIN orders o ON st.order_id = o.id
            LEFT JOIN products p ON st.product_id = p.id
            WHERE st.id = ?
        ''', (task_id,))
        row = cursor.fetchone()
        db.close()
        if row:
            return SortingTask(
                id=row['id'],
                wave_id=row['wave_id'],
                order_id=row['order_id'],
                product_id=row['product_id'],
                quantity=row['quantity'],
                sorted_quantity=row['sorted_quantity'],
                status=row['status'],
                sorted_at=row['sorted_at'],
                order_no=row['order_no'],
                product_name=row['product_name'],
                product_code=row['product_code']
            )
        return None
    
    @staticmethod
    def get_by_wave_id(wave_id):
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT st.*, o.order_no, p.name as product_name, p.code as product_code
            FROM sorting_tasks st
            LEFT JOIN orders o ON st.order_id = o.id
            LEFT JOIN products p ON st.product_id = p.id
            WHERE st.wave_id = ?
            ORDER BY st.id
        ''', (wave_id,))
        rows = cursor.fetchall()
        db.close()
        tasks = []
        for row in rows:
            tasks.append(SortingTask(
                id=row['id'],
                wave_id=row['wave_id'],
                order_id=row['order_id'],
                product_id=row['product_id'],
                quantity=row['quantity'],
                sorted_quantity=row['sorted_quantity'],
                status=row['status'],
                sorted_at=row['sorted_at'],
                order_no=row['order_no'],
                product_name=row['product_name'],
                product_code=row['product_code']
            ))
        return tasks
    
    @staticmethod
    def get_by_status(status):
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT st.*, o.order_no, p.name as product_name, p.code as product_code
            FROM sorting_tasks st
            LEFT JOIN orders o ON st.order_id = o.id
            LEFT JOIN products p ON st.product_id = p.id
            WHERE st.status = ?
            ORDER BY st.id
        ''', (status,))
        rows = cursor.fetchall()
        db.close()
        tasks = []
        for row in rows:
            tasks.append(SortingTask(
                id=row['id'],
                wave_id=row['wave_id'],
                order_id=row['order_id'],
                product_id=row['product_id'],
                quantity=row['quantity'],
                sorted_quantity=row['sorted_quantity'],
                status=row['status'],
                sorted_at=row['sorted_at'],
                order_no=row['order_no'],
                product_name=row['product_name'],
                product_code=row['product_code']
            ))
        return tasks
    
    def update_sorted_quantity(self, quantity):
        self.sorted_quantity = quantity
        if self.sorted_quantity >= self.quantity:
            self.status = 'COMPLETED'
            self.sorted_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        else:
            self.status = 'IN_PROGRESS'
        
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            '''UPDATE sorting_tasks SET sorted_quantity = ?, status = ?, sorted_at = ? 
               WHERE id = ?''',
            (self.sorted_quantity, self.status, self.sorted_at, self.id)
        )
        conn.commit()
        db.close()
    
    def update_status(self, status):
        if status in Config.SORTING_STATUS:
            self.status = status
            db = Database()
            conn = db.get_connection()
            cursor = conn.cursor()
            cursor.execute(
                'UPDATE sorting_tasks SET status = ? WHERE id = ?',
                (status, self.id)
            )
            conn.commit()
            db.close()
            return True
        return False
    
    def get_status_display(self):
        return Config.SORTING_STATUS.get(self.status, self.status)


class SortingWave:
    def __init__(self, id=None, wave_no=None, status='PENDING', created_at=None, 
                 completed_at=None, tasks=None):
        self.id = id
        self.wave_no = wave_no
        self.status = status
        self.created_at = created_at
        self.completed_at = completed_at
        self._tasks = tasks
    
    @staticmethod
    def generate_wave_no():
        now = datetime.now()
        date_str = now.strftime('%Y%m%d%H%M%S')
        return f'WAVE{date_str}'
    
    @staticmethod
    def create():
        wave_no = SortingWave.generate_wave_no()
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO sorting_waves (wave_no, status) VALUES (?, ?)',
            (wave_no, 'PENDING')
        )
        wave_id = cursor.lastrowid
        conn.commit()
        db.close()
        return SortingWave(wave_id, wave_no, 'PENDING')
    
    @staticmethod
    def get_by_id(wave_id):
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM sorting_waves WHERE id = ?', (wave_id,))
        row = cursor.fetchone()
        db.close()
        if row:
            return SortingWave(
                id=row['id'],
                wave_no=row['wave_no'],
                status=row['status'],
                created_at=row['created_at'],
                completed_at=row['completed_at']
            )
        return None
    
    @staticmethod
    def get_by_wave_no(wave_no):
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM sorting_waves WHERE wave_no = ?', (wave_no,))
        row = cursor.fetchone()
        db.close()
        if row:
            return SortingWave(
                id=row['id'],
                wave_no=row['wave_no'],
                status=row['status'],
                created_at=row['created_at'],
                completed_at=row['completed_at']
            )
        return None
    
    @staticmethod
    def get_all():
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM sorting_waves ORDER BY created_at DESC')
        rows = cursor.fetchall()
        db.close()
        waves = []
        for row in rows:
            waves.append(SortingWave(
                id=row['id'],
                wave_no=row['wave_no'],
                status=row['status'],
                created_at=row['created_at'],
                completed_at=row['completed_at']
            ))
        return waves
    
    @staticmethod
    def get_by_status(status):
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM sorting_waves WHERE status = ? ORDER BY created_at DESC', (status,))
        rows = cursor.fetchall()
        db.close()
        waves = []
        for row in rows:
            waves.append(SortingWave(
                id=row['id'],
                wave_no=row['wave_no'],
                status=row['status'],
                created_at=row['created_at'],
                completed_at=row['completed_at']
            ))
        return waves
    
    def get_tasks(self):
        if self._tasks is None:
            self._tasks = SortingTask.get_by_wave_id(self.id)
        return self._tasks
    
    def add_task(self, order_id, product_id, quantity):
        task = SortingTask.create(self.id, order_id, product_id, quantity)
        if self._tasks is None:
            self._tasks = []
        self._tasks.append(task)
        return task
    
    def start(self):
        self.status = 'IN_PROGRESS'
        db = Database()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            'UPDATE sorting_waves SET status = ? WHERE id = ?',
            (self.status, self.id)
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
            'UPDATE sorting_waves SET status = ?, completed_at = ? WHERE id = ?',
            (self.status, self.completed_at, self.id)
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
        
        total_quantity = sum(task.quantity for task in tasks)
        sorted_quantity = sum(task.sorted_quantity for task in tasks)
        
        return {
            'total_tasks': total_tasks,
            'completed_tasks': completed_tasks,
            'in_progress_tasks': in_progress_tasks,
            'pending_tasks': pending_tasks,
            'total_quantity': total_quantity,
            'sorted_quantity': sorted_quantity,
            'completion_rate': (sorted_quantity / total_quantity * 100) if total_quantity > 0 else 0
        }
    
    def get_status_display(self):
        return Config.SORTING_STATUS.get(self.status, self.status)
