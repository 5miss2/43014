import sys
import os
from datetime import datetime
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.sorting import SortingWave, SortingTask
from models.order import Order, OrderItem
from models.product import Product
from models.weighing import WeighRecord


class SortingService:
    @staticmethod
    def create_sorting_wave(order_ids):
        if not order_ids:
            return None
        
        wave = SortingWave.create()
        
        for order_id in order_ids:
            order = Order.get_by_id(order_id)
            if order:
                items = order.get_items()
                for item in items:
                    wave.add_task(order_id, item.product_id, item.quantity)
                
                order.update_status('SORTING')
        
        return wave
    
    @staticmethod
    def create_wave_from_pending_orders(max_orders=20):
        pending_orders = Order.get_all('NEW')
        if not pending_orders:
            return None
        
        order_ids = [order.id for order in pending_orders[:max_orders]]
        return SortingService.create_sorting_wave(order_ids)
    
    @staticmethod
    def get_wave_by_id(wave_id):
        return SortingWave.get_by_id(wave_id)
    
    @staticmethod
    def get_wave_by_no(wave_no):
        return SortingWave.get_by_wave_no(wave_no)
    
    @staticmethod
    def get_all_waves():
        return SortingWave.get_all()
    
    @staticmethod
    def get_pending_waves():
        return SortingWave.get_by_status('PENDING')
    
    @staticmethod
    def get_in_progress_waves():
        return SortingWave.get_by_status('IN_PROGRESS')
    
    @staticmethod
    def get_completed_waves():
        return SortingWave.get_by_status('COMPLETED')
    
    @staticmethod
    def start_sorting_wave(wave_id):
        wave = SortingWave.get_by_id(wave_id)
        if wave and wave.status == 'PENDING':
            wave.start()
            return True
        return False
    
    @staticmethod
    def complete_sorting_wave(wave_id):
        wave = SortingWave.get_by_id(wave_id)
        if wave and wave.check_all_tasks_completed():
            wave.complete()
            
            tasks = wave.get_tasks()
            order_ids = set(task.order_id for task in tasks)
            for order_id in order_ids:
                order = Order.get_by_id(order_id)
                if order:
                    order.update_status('SORTED')
            
            return True
        return False
    
    @staticmethod
    def get_task_by_id(task_id):
        return SortingTask.get_by_id(task_id)
    
    @staticmethod
    def get_tasks_by_wave(wave_id):
        return SortingTask.get_by_wave_id(wave_id)
    
    @staticmethod
    def get_pending_tasks():
        return SortingTask.get_by_status('PENDING')
    
    @staticmethod
    def get_in_progress_tasks():
        return SortingTask.get_by_status('IN_PROGRESS')
    
    @staticmethod
    def update_sorting_task(task_id, sorted_quantity, operator=None):
        task = SortingTask.get_by_id(task_id)
        if task:
            task.update_sorted_quantity(sorted_quantity)
            
            if sorted_quantity > 0:
                WeighRecord.create(task_id, sorted_quantity, operator)
            
            wave = SortingWave.get_by_id(task.wave_id)
            if wave and wave.check_all_tasks_completed():
                SortingService.complete_sorting_wave(wave.id)
            
            return True
        return False
    
    @staticmethod
    def get_product_summary(wave_id):
        tasks = SortingTask.get_by_wave_id(wave_id)
        if not tasks:
            return {}
        
        product_summary = defaultdict(lambda: {
            'product_id': None,
            'product_name': None,
            'product_code': None,
            'total_quantity': 0,
            'sorted_quantity': 0,
            'order_count': 0
        })
        
        for task in tasks:
            key = task.product_id
            product_summary[key]['product_id'] = task.product_id
            product_summary[key]['product_name'] = task.product_name
            product_summary[key]['product_code'] = task.product_code
            product_summary[key]['total_quantity'] += task.quantity
            product_summary[key]['sorted_quantity'] += task.sorted_quantity
            product_summary[key]['order_count'] += 1
        
        return dict(product_summary)
    
    @staticmethod
    def print_wave_detail(wave_id):
        wave = SortingWave.get_by_id(wave_id)
        if not wave:
            return "分拣波次不存在"
        
        tasks = wave.get_tasks()
        stats = wave.get_statistics()
        
        output = []
        output.append("=" * 70)
        output.append(f"波次编号: {wave.wave_no}")
        output.append(f"波次状态: {wave.get_status_display()}")
        output.append(f"创建时间: {wave.created_at}")
        if wave.completed_at:
            output.append(f"完成时间: {wave.completed_at}")
        output.append("-" * 70)
        output.append(f"总任务数: {stats['total_tasks']}")
        output.append(f"已完成: {stats['completed_tasks']}, 进行中: {stats['in_progress_tasks']}, 待分拣: {stats['pending_tasks']}")
        output.append(f"总数量: {stats['total_quantity']}, 已分拣: {stats['sorted_quantity']}")
        output.append(f"完成率: {stats['completion_rate']:.1f}%")
        output.append("-" * 70)
        output.append("任务明细:")
        output.append(f"{'序号':<5} {'订单号':<18} {'商品':<15} {'应分拣':<10} {'已分拣':<10} {'状态':<10}")
        
        for idx, task in enumerate(tasks, 1):
            output.append(
                f"{idx:<5} {task.order_no or '':<18} {task.product_name or '未知':<15} "
                f"{task.quantity:<10} {task.sorted_quantity:<10} {task.get_status_display():<10}"
            )
        
        output.append("=" * 70)
        
        return "\n".join(output)
    
    @staticmethod
    def print_product_summary(wave_id):
        product_summary = SortingService.get_product_summary(wave_id)
        if not product_summary:
            return "没有分拣数据"
        
        wave = SortingWave.get_by_id(wave_id)
        
        output = []
        output.append("=" * 70)
        output.append(f"波次编号: {wave.wave_no if wave else '未知'}")
        output.append("商品汇总表")
        output.append("-" * 70)
        output.append(f"{'序号':<5} {'商品编码':<12} {'商品名称':<20} {'订单数':<10} {'应分拣':<10} {'已分拣':<10}")
        
        total_orders = 0
        total_quantity = 0
        total_sorted = 0
        
        for idx, (product_id, summary) in enumerate(product_summary.items(), 1):
            total_orders += summary['order_count']
            total_quantity += summary['total_quantity']
            total_sorted += summary['sorted_quantity']
            output.append(
                f"{idx:<5} {summary['product_code'] or '':<12} {summary['product_name'] or '未知':<20} "
                f"{summary['order_count']:<10} {summary['total_quantity']:<10} {summary['sorted_quantity']:<10}"
            )
        
        output.append("-" * 70)
        output.append(f"合计: 商品数 {len(product_summary)}, 订单数 {total_orders}, 应分拣 {total_quantity}, 已分拣 {total_sorted}")
        output.append("=" * 70)
        
        return "\n".join(output)
