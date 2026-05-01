import sys
import os
from datetime import datetime
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.delivery import DeliveryRoute, DeliveryTask
from models.order import Order
from models.customer import Customer
from models.packing import PackingRecord


class DeliveryService:
    @staticmethod
    def create_route(driver_name=None, driver_phone=None, vehicle_no=None, order_ids=None):
        route = DeliveryRoute.create(driver_name, driver_phone, vehicle_no)
        
        if order_ids:
            route.add_orders(order_ids)
            
            for order_id in order_ids:
                order = Order.get_by_id(order_id)
                if order:
                    order.update_status('DELIVERING')
        
        return route
    
    @staticmethod
    def create_routes_from_ready_orders(max_orders_per_route=10, driver_name=None, driver_phone=None, vehicle_no=None):
        ready_orders = Order.get_all('PACKED')
        if not ready_orders:
            return []
        
        routes = []
        order_groups = []
        current_group = []
        
        for order in ready_orders:
            current_group.append(order.id)
            if len(current_group) >= max_orders_per_route:
                order_groups.append(current_group)
                current_group = []
        
        if current_group:
            order_groups.append(current_group)
        
        for idx, order_ids in enumerate(order_groups):
            route_driver = driver_name if driver_name else f"配送员{idx + 1}"
            route = DeliveryService.create_route(
                driver_name=route_driver,
                driver_phone=driver_phone,
                vehicle_no=vehicle_no,
                order_ids=order_ids
            )
            routes.append(route)
        
        return routes
    
    @staticmethod
    def get_route_by_id(route_id):
        return DeliveryRoute.get_by_id(route_id)
    
    @staticmethod
    def get_route_by_no(route_no):
        return DeliveryRoute.get_by_route_no(route_no)
    
    @staticmethod
    def get_all_routes():
        return DeliveryRoute.get_all()
    
    @staticmethod
    def get_pending_routes():
        return DeliveryRoute.get_by_status('PENDING')
    
    @staticmethod
    def get_in_progress_routes():
        return DeliveryRoute.get_by_status('IN_PROGRESS')
    
    @staticmethod
    def get_completed_routes():
        return DeliveryRoute.get_by_status('COMPLETED')
    
    @staticmethod
    def start_route(route_id):
        route = DeliveryRoute.get_by_id(route_id)
        if route and route.status == 'PENDING':
            route.start()
            
            tasks = route.get_tasks()
            for task in tasks:
                task.start_delivery()
            
            return True
        return False
    
    @staticmethod
    def complete_route(route_id):
        route = DeliveryRoute.get_by_id(route_id)
        if route and route.check_all_tasks_completed():
            route.complete()
            return True
        return False
    
    @staticmethod
    def get_task_by_id(task_id):
        return DeliveryTask.get_by_id(task_id)
    
    @staticmethod
    def get_tasks_by_route(route_id):
        return DeliveryTask.get_by_route_id(route_id)
    
    @staticmethod
    def get_pending_tasks():
        return DeliveryTask.get_by_status('PENDING')
    
    @staticmethod
    def get_in_progress_tasks():
        return DeliveryTask.get_by_status('IN_PROGRESS')
    
    @staticmethod
    def confirm_delivery(task_id, signature=None):
        task = DeliveryTask.get_by_id(task_id)
        if task:
            task.confirm_delivery(signature)
            
            order = Order.get_by_id(task.order_id)
            if order:
                order.update_status('DELIVERED')
            
            route = DeliveryRoute.get_by_id(task.route_id)
            if route and route.check_all_tasks_completed():
                route.complete()
            
            return True
        return False
    
    @staticmethod
    def add_order_to_route(route_id, order_id):
        route = DeliveryRoute.get_by_id(route_id)
        if not route or route.status != 'PENDING':
            return None
        
        order = Order.get_by_id(order_id)
        if not order or order.status != 'PACKED':
            return None
        
        tasks = route.get_tasks()
        sequence = len(tasks) + 1
        task = route.add_task(order_id, sequence)
        
        order.update_status('DELIVERING')
        
        return task
    
    @staticmethod
    def remove_order_from_route(route_id, order_id):
        route = DeliveryRoute.get_by_id(route_id)
        if not route or route.status != 'PENDING':
            return False
        
        tasks = route.get_tasks()
        for task in tasks:
            if task.order_id == order_id:
                order = Order.get_by_id(order_id)
                if order:
                    order.update_status('PACKED')
                return True
        
        return False
    
    @staticmethod
    def optimize_route(route_id):
        route = DeliveryRoute.get_by_id(route_id)
        if not route or route.status != 'PENDING':
            return None
        
        tasks = route.get_tasks()
        if not tasks:
            return None
        
        area_groups = defaultdict(list)
        for task in tasks:
            address = task.delivery_address or ''
            area = address[:3] if len(address) >= 3 else '其他'
            area_groups[area].append(task)
        
        sorted_tasks = []
        for area in sorted(area_groups.keys()):
            sorted_tasks.extend(area_groups[area])
        
        for idx, task in enumerate(sorted_tasks, 1):
            task.sequence = idx
        
        return sorted_tasks
    
    @staticmethod
    def print_route_detail(route_id):
        route = DeliveryRoute.get_by_id(route_id)
        if not route:
            return "配送路线不存在"
        
        tasks = route.get_tasks()
        stats = route.get_statistics()
        
        output = []
        output.append("=" * 80)
        output.append(f"路线编号: {route.route_no}")
        output.append(f"司机姓名: {route.driver_name or '未分配'}")
        output.append(f"联系电话: {route.driver_phone or '未填写'}")
        output.append(f"车辆编号: {route.vehicle_no or '未分配'}")
        output.append(f"路线状态: {route.get_status_display()}")
        output.append(f"创建时间: {route.created_at}")
        if route.started_at:
            output.append(f"开始时间: {route.started_at}")
        if route.completed_at:
            output.append(f"完成时间: {route.completed_at}")
        output.append("-" * 80)
        output.append(f"总配送数: {stats['total_tasks']}")
        output.append(f"已完成: {stats['completed_tasks']}, 配送中: {stats['in_progress_tasks']}, 待配送: {stats['pending_tasks']}")
        output.append(f"订单总金额: {stats['total_amount']:.2f} 元")
        output.append(f"完成率: {stats['completion_rate']:.1f}%")
        output.append("-" * 80)
        output.append("配送明细:")
        output.append(f"{'序号':<5} {'订单号':<18} {'客户':<10} {'地址':<20} {'电话':<12} {'状态':<10}")
        
        for task in tasks:
            addr_short = task.delivery_address[:18] if task.delivery_address else ''
            output.append(
                f"{task.sequence:<5} {task.order_no or '':<18} {task.customer_name or '未知':<10} "
                f"{addr_short:<20} {task.delivery_phone or '':<12} {task.get_status_display():<10}"
            )
        
        output.append("=" * 80)
        
        return "\n".join(output)
    
    @staticmethod
    def print_delivery_sheet(route_id):
        route = DeliveryRoute.get_by_id(route_id)
        if not route:
            return "配送路线不存在"
        
        tasks = route.get_tasks()
        
        output = []
        output.append("=" * 80)
        output.append(" " * 30 + "【配送单】")
        output.append("=" * 80)
        output.append(f"路线编号: {route.route_no}")
        output.append(f"司机: {route.driver_name or '未分配'}    电话: {route.driver_phone or '未填写'}    车辆: {route.vehicle_no or '未分配'}")
        output.append(f"配送日期: {datetime.now().strftime('%Y-%m-%d')}")
        output.append("-" * 80)
        output.append(f"{'序号':<5} {'订单号':<18} {'客户':<10} {'地址':<25} {'电话':<12} {'签收':<10}")
        
        for task in tasks:
            addr_short = task.delivery_address[:23] if task.delivery_address else ''
            output.append(
                f"{task.sequence:<5} {task.order_no or '':<18} {task.customer_name or '未知':<10} "
                f"{addr_short:<25} {task.delivery_phone or '':<12} {'':<10}"
            )
        
        output.append("-" * 80)
        output.append(f"合计: {len(tasks)} 个订单")
        output.append("=" * 80)
        output.append("备注: 请在配送完成后要求客户签字确认。")
        
        return "\n".join(output)
