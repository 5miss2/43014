import sys
import os
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.packing import PackingRecord
from models.order import Order, OrderItem
from models.product import Product
from models.customer import Customer


class PackingService:
    @staticmethod
    def pack_order(order_id, weight=None, operator=None):
        order = Order.get_by_id(order_id)
        if not order:
            return None
        
        if order.status not in ['SORTED', 'PACKING']:
            return None
        
        order.update_status('PACKING')
        
        record = PackingRecord.create(order_id, weight, operator)
        
        order.update_status('PACKED')
        
        return record
    
    @staticmethod
    def get_record_by_id(record_id):
        return PackingRecord.get_by_id(record_id)
    
    @staticmethod
    def get_record_by_package_no(package_no):
        return PackingRecord.get_by_package_no(package_no)
    
    @staticmethod
    def get_records_by_order(order_id):
        return PackingRecord.get_by_order_id(order_id)
    
    @staticmethod
    def get_records_by_date(start_date, end_date):
        return PackingRecord.get_by_date(start_date, end_date)
    
    @staticmethod
    def get_all_records():
        return PackingRecord.get_all()
    
    @staticmethod
    def get_orders_ready_for_packing():
        return Order.get_all('SORTED')
    
    @staticmethod
    def generate_label(package_no):
        record = PackingRecord.get_by_package_no(package_no)
        if not record:
            return None
        
        order = Order.get_by_id(record.order_id)
        if not order:
            return None
        
        items = order.get_items()
        customer = Customer.get_by_id(order.customer_id) if order.customer_id else None
        
        label = {
            'package_no': package_no,
            'order_no': order.order_no,
            'customer_name': customer.name if customer else order.customer_name,
            'delivery_address': order.delivery_address,
            'delivery_phone': order.delivery_phone,
            'delivery_time': order.delivery_time,
            'total_items': len(items),
            'weight': record.weight,
            'packed_at': record.packed_at,
            'items': []
        }
        
        for item in items:
            label['items'].append({
                'product_name': item.product_name,
                'quantity': item.quantity,
                'price': item.price
            })
        
        return label
    
    @staticmethod
    def print_label(package_no):
        label = PackingService.generate_label(package_no)
        if not label:
            return "包裹标签不存在"
        
        output = []
        output.append("=" * 60)
        output.append(" " * 20 + "【包裹标签】")
        output.append("=" * 60)
        output.append(f"包裹编号: {label['package_no']}")
        output.append(f"订单编号: {label['order_no']}")
        output.append("-" * 60)
        output.append(f"收件人: {label['customer_name']}")
        output.append(f"联系电话: {label['delivery_phone']}")
        output.append(f"配送地址: {label['delivery_address']}")
        output.append(f"配送时间: {label['delivery_time'] or '尽快配送'}")
        output.append("-" * 60)
        output.append("商品清单:")
        
        for idx, item in enumerate(label['items'], 1):
            output.append(f"  {idx}. {item['product_name']} x {item['quantity']}")
        
        output.append("-" * 60)
        output.append(f"商品总数: {label['total_items']} 件")
        if label['weight']:
            output.append(f"包裹重量: {label['weight']} kg")
        output.append(f"打包时间: {label['packed_at']}")
        output.append("=" * 60)
        
        return "\n".join(output)
    
    @staticmethod
    def print_packing_list(orders):
        if not orders:
            return "没有待打包的订单"
        
        output = []
        output.append("=" * 80)
        output.append(" " * 30 + "【打包清单】")
        output.append("=" * 80)
        output.append(f"{'序号':<5} {'订单编号':<18} {'客户名称':<15} {'商品数':<10} {'状态':<10}")
        output.append("-" * 80)
        
        total_orders = 0
        total_items = 0
        
        for idx, order in enumerate(orders, 1):
            items = order.get_items()
            item_count = len(items)
            total_orders += 1
            total_items += item_count
            
            output.append(
                f"{idx:<5} {order.order_no:<18} {order.customer_name or '未知':<15} "
                f"{item_count:<10} {order.get_status_display():<10}"
            )
        
        output.append("-" * 80)
        output.append(f"合计: {total_orders} 个订单, {total_items} 件商品")
        output.append("=" * 80)
        
        return "\n".join(output)
    
    @staticmethod
    def batch_pack(order_ids, operator=None):
        results = []
        for order_id in order_ids:
            record = PackingService.pack_order(order_id, operator=operator)
            if record:
                results.append({
                    'order_id': order_id,
                    'package_no': record.package_no,
                    'status': 'success'
                })
            else:
                results.append({
                    'order_id': order_id,
                    'status': 'failed'
                })
        return results
