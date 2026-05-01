import sys
import os
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.settlement import LossRecord, SettlementRecord
from models.product import Product
from models.order import Order
from models.order import OrderItem


class SettlementService:
    @staticmethod
    def record_loss(product_id, quantity, reason=None, operator=None):
        if quantity <= 0:
            return None
        
        product = Product.get_by_id(product_id)
        if not product:
            return None
        
        record = LossRecord.create(product_id, quantity, reason, operator)
        
        product.update_stock(-quantity)
        
        return record
    
    @staticmethod
    def get_loss_by_id(record_id):
        return LossRecord.get_by_id(record_id)
    
    @staticmethod
    def get_loss_by_product(product_id):
        return LossRecord.get_by_product_id(product_id)
    
    @staticmethod
    def get_loss_by_date(start_date, end_date):
        return LossRecord.get_by_date(start_date, end_date)
    
    @staticmethod
    def get_all_losses():
        return LossRecord.get_all()
    
    @staticmethod
    def get_daily_loss(date=None):
        if not date:
            date = datetime.now().strftime('%Y-%m-%d')
        
        losses = LossRecord.get_by_date(date, date)
        
        total_loss = 0
        loss_summary = []
        
        for loss in losses:
            product = Product.get_by_id(loss.product_id)
            if product:
                loss_amount = loss.quantity * product.price
            else:
                loss_amount = 0
            
            total_loss += loss_amount
            loss_summary.append({
                'product_name': loss.product_name,
                'product_code': loss.product_code,
                'quantity': loss.quantity,
                'reason': loss.reason,
                'operator': loss.operator,
                'amount': loss_amount
            })
        
        return {
            'date': date,
            'total_loss': total_loss,
            'loss_count': len(losses),
            'losses': loss_summary
        }
    
    @staticmethod
    def perform_settlement(settlement_date=None, operator=None):
        if not settlement_date:
            settlement_date = datetime.now().strftime('%Y-%m-%d')
        
        existing = SettlementRecord.get_by_date(settlement_date)
        if existing:
            return None
        
        orders = Order.get_by_date(settlement_date, settlement_date)
        
        total_orders = len(orders)
        total_amount = sum(order.total_amount or 0 for order in orders)
        
        loss_summary = SettlementService.get_daily_loss(settlement_date)
        total_loss = loss_summary['total_loss']
        
        settlement = SettlementRecord.create(
            settlement_date=settlement_date,
            total_orders=total_orders,
            total_amount=total_amount,
            total_loss=total_loss,
            operator=operator
        )
        
        return settlement
    
    @staticmethod
    def get_settlement_by_id(record_id):
        return SettlementRecord.get_by_id(record_id)
    
    @staticmethod
    def get_settlement_by_date(settlement_date):
        return SettlementRecord.get_by_date(settlement_date)
    
    @staticmethod
    def get_settlement_by_range(start_date, end_date):
        return SettlementRecord.get_by_date_range(start_date, end_date)
    
    @staticmethod
    def get_all_settlements():
        return SettlementRecord.get_all()
    
    @staticmethod
    def print_loss_report(start_date, end_date):
        losses = LossRecord.get_by_date(start_date, end_date)
        if not losses:
            return f"{start_date} 至 {end_date} 没有损耗记录"
        
        output = []
        output.append("=" * 70)
        output.append(f"损耗报表 ({start_date} 至 {end_date})")
        output.append("-" * 70)
        output.append(f"{'序号':<5} {'商品编码':<12} {'商品名称':<20} {'数量':<10} {'原因':<15} {'操作员':<10}")
        
        total_quantity = 0
        for idx, loss in enumerate(losses, 1):
            total_quantity += loss.quantity
            output.append(
                f"{idx:<5} {loss.product_code or '':<12} {loss.product_name or '未知':<20} "
                f"{loss.quantity:<10} {loss.reason or '未说明':<15} {loss.operator or '系统':<10}"
            )
        
        output.append("-" * 70)
        output.append(f"合计: {len(losses)} 条记录, 总损耗数量: {total_quantity}")
        output.append("=" * 70)
        
        return "\n".join(output)
    
    @staticmethod
    def print_settlement_report(settlement_date):
        settlement = SettlementRecord.get_by_date(settlement_date)
        
        output = []
        output.append("=" * 70)
        output.append(" " * 25 + "【日结算报表】")
        output.append("=" * 70)
        output.append(f"结算日期: {settlement_date}")
        
        if settlement:
            output.append("-" * 70)
            output.append(f"订单总数: {settlement.total_orders} 单")
            output.append(f"销售总额: {settlement.total_amount:.2f} 元")
            output.append(f"损耗总额: {settlement.total_loss:.2f} 元")
            output.append(f"净利润: {settlement.total_amount - settlement.total_loss:.2f} 元")
            output.append("-" * 70)
        else:
            output.append("-" * 70)
            output.append("该日期尚未进行结算")
        
        loss_summary = SettlementService.get_daily_loss(settlement_date)
        if loss_summary['losses']:
            output.append("损耗明细:")
            output.append(f"{'序号':<5} {'商品名称':<20} {'数量':<10} {'原因':<15} {'金额':<10}")
            
            for idx, loss in enumerate(loss_summary['losses'], 1):
                output.append(
                    f"{idx:<5} {loss['product_name'] or '未知':<20} {loss['quantity']:<10} "
                    f"{loss['reason'] or '未说明':<15} {loss['amount']:<10.2f}"
                )
        
        output.append("=" * 70)
        
        return "\n".join(output)
    
    @staticmethod
    def print_monthly_report(year, month):
        start_date = f"{year}-{month:02d}-01"
        if month == 12:
            end_date = f"{year + 1}-01-01"
        else:
            end_date = f"{year}-{month + 1:02d}-01"
        
        settlements = SettlementRecord.get_by_date_range(start_date, end_date)
        
        output = []
        output.append("=" * 80)
        output.append(f" " * 30 + f"【{year}年{month}月结算报表】")
        output.append("=" * 80)
        output.append(f"{'日期':<12} {'订单数':<10} {'销售额':<15} {'损耗额':<15} {'净利润':<15}")
        output.append("-" * 80)
        
        total_orders = 0
        total_amount = 0
        total_loss = 0
        
        for settlement in settlements:
            net_profit = settlement.total_amount - settlement.total_loss
            total_orders += settlement.total_orders
            total_amount += settlement.total_amount
            total_loss += settlement.total_loss
            
            output.append(
                f"{settlement.settlement_date:<12} {settlement.total_orders:<10} "
                f"{settlement.total_amount:<15.2f} {settlement.total_loss:<15.2f} {net_profit:<15.2f}"
            )
        
        output.append("-" * 80)
        net_total = total_amount - total_loss
        output.append(
            f"{'合计':<12} {total_orders:<10} {total_amount:<15.2f} {total_loss:<15.2f} {net_total:<15.2f}"
        )
        output.append("=" * 80)
        
        return "\n".join(output)
