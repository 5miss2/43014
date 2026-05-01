import sys
import os
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.order import Order, OrderItem
from models.product import Product
from models.customer import Customer


class OrderService:
    @staticmethod
    def create_order(customer_name, customer_phone, delivery_address, 
                    delivery_phone=None, delivery_time=None, remark=None, items=None):
        customer = None
        if customer_phone:
            customers = Customer.get_all()
            for c in customers:
                if c.phone == customer_phone:
                    customer = c
                    break
        
        if not customer:
            customer = Customer.create(customer_name, customer_phone, delivery_address)
        
        if not delivery_phone:
            delivery_phone = customer_phone
        
        order = Order.create(
            customer_id=customer.id,
            delivery_address=delivery_address,
            delivery_phone=delivery_phone,
            delivery_time=delivery_time,
            remark=remark
        )
        
        if items:
            for item in items:
                product_id = item.get('product_id')
                quantity = item.get('quantity')
                price = item.get('price')
                
                if not price:
                    product = Product.get_by_id(product_id)
                    if product:
                        price = product.price
                
                if product_id and quantity and price:
                    order.add_item(product_id, quantity, price)
        
        return order
    
    @staticmethod
    def get_order_by_id(order_id):
        return Order.get_by_id(order_id)
    
    @staticmethod
    def get_order_by_no(order_no):
        return Order.get_by_order_no(order_no)
    
    @staticmethod
    def get_all_orders(status=None):
        return Order.get_all(status)
    
    @staticmethod
    def get_orders_by_date(start_date, end_date):
        return Order.get_by_date(start_date, end_date)
    
    @staticmethod
    def get_orders_today():
        today = datetime.now().strftime('%Y-%m-%d')
        return Order.get_by_date(today, today)
    
    @staticmethod
    def update_order_status(order_id, status):
        order = Order.get_by_id(order_id)
        if order:
            return order.update_status(status)
        return False
    
    @staticmethod
    def add_order_item(order_id, product_id, quantity, price=None):
        order = Order.get_by_id(order_id)
        if not order:
            return None
        
        if not price:
            product = Product.get_by_id(product_id)
            if product:
                price = product.price
        
        if not price:
            return None
        
        return order.add_item(product_id, quantity, price)
    
    @staticmethod
    def get_order_statistics(start_date=None, end_date=None):
        if not start_date:
            start_date = datetime.now().strftime('%Y-%m-%d')
        if not end_date:
            end_date = datetime.now().strftime('%Y-%m-%d')
        
        orders = Order.get_by_date(start_date, end_date)
        
        total_orders = len(orders)
        total_amount = sum(order.total_amount or 0 for order in orders)
        
        status_counts = {}
        for order in orders:
            status = order.status
            if status not in status_counts:
                status_counts[status] = 0
            status_counts[status] += 1
        
        return {
            'total_orders': total_orders,
            'total_amount': total_amount,
            'status_counts': status_counts,
            'start_date': start_date,
            'end_date': end_date
        }
    
    @staticmethod
    def get_pending_orders_for_sorting():
        return Order.get_all('NEW')
    
    @staticmethod
    def get_orders_ready_for_delivery():
        return Order.get_all('PACKED')
    
    @staticmethod
    def print_order_detail(order_id):
        order = Order.get_by_id(order_id)
        if not order:
            return "订单不存在"
        
        items = order.get_items()
        
        output = []
        output.append("=" * 60)
        output.append(f"订单编号: {order.order_no}")
        output.append(f"客户名称: {order.customer_name or '未知'}")
        output.append(f"配送地址: {order.delivery_address}")
        output.append(f"联系电话: {order.delivery_phone}")
        output.append(f"配送时间: {order.delivery_time or '尽快配送'}")
        output.append(f"订单状态: {order.get_status_display()}")
        output.append(f"创建时间: {order.created_at}")
        output.append("-" * 60)
        output.append("商品明细:")
        output.append(f"{'序号':<5} {'商品名称':<20} {'数量':<10} {'单价':<10} {'金额':<10}")
        
        total_amount = 0
        for idx, item in enumerate(items, 1):
            amount = item.quantity * item.price
            total_amount += amount
            output.append(f"{idx:<5} {item.product_name or '未知':<20} {item.quantity:<10} {item.price:<10.2f} {amount:<10.2f}")
        
        output.append("-" * 60)
        output.append(f"订单总额: {total_amount:.2f} 元")
        if order.remark:
            output.append(f"备注: {order.remark}")
        output.append("=" * 60)
        
        return "\n".join(output)
    
    @staticmethod
    def get_orders_summary(orders):
        if not orders:
            return "没有订单数据"
        
        output = []
        output.append("=" * 80)
        output.append(f"{'订单编号':<18} {'客户名称':<15} {'状态':<10} {'金额':<12} {'创建时间':<20}")
        output.append("-" * 80)
        
        total_amount = 0
        for order in orders:
            total_amount += order.total_amount or 0
            output.append(
                f"{order.order_no:<18} {order.customer_name or '未知':<15} "
                f"{order.get_status_display():<10} {order.total_amount or 0:<12.2f} "
                f"{order.created_at:<20}"
            )
        
        output.append("-" * 80)
        output.append(f"订单总数: {len(orders)} 个, 总金额: {total_amount:.2f} 元")
        output.append("=" * 80)
        
        return "\n".join(output)
