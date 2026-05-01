import sys
import os
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.weighing import WeighRecord
from models.sorting import SortingTask, SortingWave
from models.order import Order
from models.product import Product


class WeighingService:
    @staticmethod
    def record_weight(sorting_task_id, weight, operator=None):
        if weight <= 0:
            return None
        
        task = SortingTask.get_by_id(sorting_task_id)
        if not task:
            return None
        
        record = WeighRecord.create(sorting_task_id, weight, operator)
        
        new_sorted_quantity = task.sorted_quantity + weight
        task.update_sorted_quantity(new_sorted_quantity)
        
        wave = SortingWave.get_by_id(task.wave_id)
        if wave and wave.check_all_tasks_completed():
            wave.complete()
            
            tasks = wave.get_tasks()
            order_ids = set(t.order_id for t in tasks)
            for order_id in order_ids:
                order = Order.get_by_id(order_id)
                if order:
                    order.update_status('SORTED')
        
        return record
    
    @staticmethod
    def get_record_by_id(record_id):
        return WeighRecord.get_by_id(record_id)
    
    @staticmethod
    def get_records_by_task(task_id):
        return WeighRecord.get_by_sorting_task_id(task_id)
    
    @staticmethod
    def get_records_by_date(start_date, end_date):
        return WeighRecord.get_by_date(start_date, end_date)
    
    @staticmethod
    def get_all_records():
        return WeighRecord.get_all()
    
    @staticmethod
    def get_task_total_weight(task_id):
        records = WeighRecord.get_by_sorting_task_id(task_id)
        if not records:
            return 0
        return sum(record.weight for record in records)
    
    @staticmethod
    def get_wave_total_weight(wave_id):
        tasks = SortingTask.get_by_wave_id(wave_id)
        if not tasks:
            return 0
        
        total_weight = 0
        for task in tasks:
            total_weight += WeighingService.get_task_total_weight(task.id)
        
        return total_weight
    
    @staticmethod
    def print_weighing_history(task_id):
        records = WeighRecord.get_by_sorting_task_id(task_id)
        if not records:
            return "没有称重记录"
        
        task = SortingTask.get_by_id(task_id)
        
        output = []
        output.append("=" * 60)
        output.append(f"订单号: {task.order_no if task else '未知'}")
        output.append(f"商品: {task.product_name if task else '未知'}")
        output.append(f"应分拣数量: {task.quantity if task else 0}")
        output.append("-" * 60)
        output.append("称重历史:")
        output.append(f"{'序号':<5} {'重量':<10} {'操作员':<10} {'称重时间':<20}")
        
        total_weight = 0
        for idx, record in enumerate(records, 1):
            total_weight += record.weight
            output.append(
                f"{idx:<5} {record.weight:<10.2f} {record.operator or '系统':<10} {record.weighed_at:<20}"
            )
        
        output.append("-" * 60)
        output.append(f"累计称重: {total_weight:.2f}")
        if task:
            output.append(f"剩余需分拣: {max(0, task.quantity - total_weight):.2f}")
        output.append("=" * 60)
        
        return "\n".join(output)
    
    @staticmethod
    def print_daily_weighing_report(date):
        records = WeighRecord.get_by_date(date, date)
        if not records:
            return f"{date} 没有称重记录"
        
        output = []
        output.append("=" * 70)
        output.append(f"日期: {date}")
        output.append("称重日报表")
        output.append("-" * 70)
        output.append(f"{'序号':<5} {'订单号':<18} {'商品':<15} {'重量':<10} {'操作员':<10} {'时间':<10}")
        
        total_weight = 0
        for idx, record in enumerate(records, 1):
            total_weight += record.weight
            time_str = record.weighed_at.split()[1] if record.weighed_at else ''
            output.append(
                f"{idx:<5} {record.order_no or '':<18} {record.product_name or '未知':<15} "
                f"{record.weight:<10.2f} {record.operator or '系统':<10} {time_str:<10}"
            )
        
        output.append("-" * 70)
        output.append(f"合计: {len(records)} 条记录, 总重量: {total_weight:.2f}")
        output.append("=" * 70)
        
        return "\n".join(output)
