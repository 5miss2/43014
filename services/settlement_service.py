import sys
import os
from datetime import datetime, timedelta
from decimal import Decimal, ROUND_HALF_UP

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models import Database, float_to_decimal, decimal_to_float
from models.settlement import LossRecord, SettlementRecord
from models.product import Product
from models.order import Order


class SettlementService:
    @staticmethod
    def record_loss(product_id, quantity, reason=None, operator=None):
        if quantity <= 0:
            return None, "损耗数量必须大于0"
        
        product = Product.get_by_id(product_id)
        if not product:
            return None, "商品不存在"
        
        stock_decimal = float_to_decimal(product.stock)
        quantity_decimal = Decimal(str(quantity))
        
        if stock_decimal < quantity_decimal:
            return None, f"库存不足，当前库存: {product.stock}, 损耗数量: {quantity}"
        
        db = Database()
        try:
            with db.transaction() as conn:
                cursor = conn.cursor()
                
                cursor.execute(
                    '''INSERT INTO loss_records (product_id, quantity, reason, operator) 
                       VALUES (?, ?, ?, ?)''',
                    (product_id, quantity, reason, operator)
                )
                loss_record_id = cursor.lastrowid
                
                cursor.execute(
                    'UPDATE products SET stock = stock - ? WHERE id = ?',
                    (quantity, product_id)
                )
                
                cursor.execute('SELECT * FROM loss_records WHERE id = ?', (loss_record_id,))
                row = cursor.fetchone()
                cursor.execute('SELECT * FROM products WHERE id = ?', (product_id,))
                product_row = cursor.fetchone()
                
                record = LossRecord(
                    id=row['id'],
                    product_id=row['product_id'],
                    quantity=row['quantity'],
                    reason=row['reason'],
                    operator=row['operator'],
                    recorded_at=row['recorded_at'],
                    product_name=product_row['name'] if product_row else None,
                    product_code=product_row['code'] if product_row else None
                )
                
                return record, "损耗记录成功"
                
        except Exception as e:
            return None, f"操作失败: {str(e)}"
    
    @staticmethod
    def update_loss(loss_record_id, new_quantity, new_reason=None, operator=None):
        if new_quantity <= 0:
            return None, "损耗数量必须大于0"
        
        existing_record = LossRecord.get_by_id(loss_record_id)
        if not existing_record:
            return None, "损耗记录不存在"
        
        product = Product.get_by_id(existing_record.product_id)
        if not product:
            return None, "商品不存在"
        
        old_quantity_decimal = float_to_decimal(existing_record.quantity)
        new_quantity_decimal = Decimal(str(new_quantity))
        quantity_diff = new_quantity_decimal - old_quantity_decimal
        
        stock_decimal = float_to_decimal(product.stock)
        
        if quantity_diff > 0:
            if stock_decimal < quantity_diff:
                return None, f"库存不足，当前库存: {product.stock}, 需增加损耗: {float(quantity_diff)}"
        
        db = Database()
        try:
            with db.transaction() as conn:
                cursor = conn.cursor()
                
                cursor.execute(
                    '''UPDATE loss_records SET quantity = ?, reason = ?, operator = ? 
                       WHERE id = ?''',
                    (new_quantity, new_reason if new_reason else existing_record.reason, 
                     operator if operator else existing_record.operator, loss_record_id)
                )
                
                if quantity_diff != 0:
                    cursor.execute(
                        'UPDATE products SET stock = stock - ? WHERE id = ?',
                        (float(quantity_diff), existing_record.product_id)
                    )
                
                cursor.execute('SELECT * FROM loss_records WHERE id = ?', (loss_record_id,))
                row = cursor.fetchone()
                cursor.execute('SELECT * FROM products WHERE id = ?', (existing_record.product_id,))
                product_row = cursor.fetchone()
                
                record = LossRecord(
                    id=row['id'],
                    product_id=row['product_id'],
                    quantity=row['quantity'],
                    reason=row['reason'],
                    operator=row['operator'],
                    recorded_at=row['recorded_at'],
                    product_name=product_row['name'] if product_row else None,
                    product_code=product_row['code'] if product_row else None
                )
                
                return record, "损耗记录更新成功"
                
        except Exception as e:
            return None, f"操作失败: {str(e)}"
    
    @staticmethod
    def reverse_loss(loss_record_id, operator=None):
        existing_record = LossRecord.get_by_id(loss_record_id)
        if not existing_record:
            return None, "损耗记录不存在"
        
        db = Database()
        try:
            with db.transaction() as conn:
                cursor = conn.cursor()
                
                cursor.execute(
                    'UPDATE products SET stock = stock + ? WHERE id = ?',
                    (existing_record.quantity, existing_record.product_id)
                )
                
                cursor.execute('DELETE FROM loss_records WHERE id = ?', (loss_record_id,))
                
                return True, "损耗记录撤销成功，库存已恢复"
                
        except Exception as e:
            return None, f"操作失败: {str(e)}"
    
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
        
        total_loss = Decimal('0')
        loss_summary = []
        
        for loss in losses:
            product = Product.get_by_id(loss.product_id)
            if product:
                quantity_decimal = float_to_decimal(loss.quantity)
                price_decimal = float_to_decimal(product.price)
                loss_amount = quantity_decimal * price_decimal
            else:
                loss_amount = Decimal('0')
            
            total_loss += loss_amount
            loss_summary.append({
                'product_name': loss.product_name,
                'product_code': loss.product_code,
                'quantity': loss.quantity,
                'reason': loss.reason,
                'operator': loss.operator,
                'amount': float(loss_amount),
                'loss_id': loss.id
            })
        
        return {
            'date': date,
            'total_loss': float(total_loss),
            'total_loss_decimal': total_loss,
            'loss_count': len(losses),
            'losses': loss_summary
        }
    
    @staticmethod
    def perform_settlement(settlement_date=None, operator=None):
        if not settlement_date:
            settlement_date = datetime.now().strftime('%Y-%m-%d')
        
        existing = SettlementRecord.get_by_date(settlement_date)
        if existing:
            return None, "该日期已结算"
        
        db = Database()
        try:
            with db.transaction() as conn:
                orders = Order.get_by_date(settlement_date, settlement_date)
                
                total_orders = len(orders)
                total_amount = Decimal('0')
                for order in orders:
                    total_amount += float_to_decimal(order.total_amount or 0)
                
                loss_summary = SettlementService.get_daily_loss(settlement_date)
                total_loss = loss_summary['total_loss_decimal']
                
                cursor = conn.cursor()
                cursor.execute(
                    '''INSERT INTO settlement_records 
                       (settlement_date, total_orders, total_amount, total_loss, operator) 
                       VALUES (?, ?, ?, ?, ?)''',
                    (settlement_date, total_orders, float(total_amount), float(total_loss), operator)
                )
                settlement_id = cursor.lastrowid
                
                cursor.execute('SELECT * FROM settlement_records WHERE id = ?', (settlement_id,))
                row = cursor.fetchone()
                
                settlement = SettlementRecord(
                    id=row['id'],
                    settlement_date=row['settlement_date'],
                    total_orders=row['total_orders'],
                    total_amount=row['total_amount'],
                    total_loss=row['total_loss'],
                    operator=row['operator'],
                    created_at=row['created_at']
                )
                
                return settlement, "结算完成"
                
        except Exception as e:
            return None, f"结算失败: {str(e)}"
    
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
        output.append("=" * 80)
        output.append(f"损耗报表 ({start_date} 至 {end_date})")
        output.append("-" * 80)
        output.append(f"{'ID':<6} {'商品编码':<12} {'商品名称':<15} {'数量':<10} {'原因':<15} {'操作员':<10} {'时间':<15}")
        
        total_quantity = Decimal('0')
        total_amount = Decimal('0')
        
        for idx, loss in enumerate(losses, 1):
            product = Product.get_by_id(loss.product_id)
            quantity_decimal = float_to_decimal(loss.quantity)
            total_quantity += quantity_decimal
            
            if product:
                price_decimal = float_to_decimal(product.price)
                amount = quantity_decimal * price_decimal
                total_amount += amount
            else:
                amount = Decimal('0')
            
            time_str = loss.recorded_at.split()[1][:5] if loss.recorded_at else ''
            output.append(
                f"{loss.id:<6} {loss.product_code or '':<12} {loss.product_name or '未知':<15} "
                f"{loss.quantity:<10.3f} {loss.reason or '未说明':<15} {loss.operator or '系统':<10} {time_str:<15}"
            )
        
        output.append("-" * 80)
        output.append(f"合计: {len(losses)} 条记录, 总损耗数量: {float(total_quantity):.3f}, 总损耗金额: {float(total_amount):.2f} 元")
        output.append("=" * 80)
        
        return "\n".join(output)
    
    @staticmethod
    def print_settlement_report(settlement_date):
        settlement = SettlementRecord.get_by_date(settlement_date)
        
        output = []
        output.append("=" * 80)
        output.append(" " * 30 + "【日结算报表】")
        output.append("=" * 80)
        output.append(f"结算日期: {settlement_date}")
        
        if settlement:
            total_amount_decimal = float_to_decimal(settlement.total_amount)
            total_loss_decimal = float_to_decimal(settlement.total_loss)
            net_profit = total_amount_decimal - total_loss_decimal
            
            output.append("-" * 80)
            output.append(f"订单总数: {settlement.total_orders} 单")
            output.append(f"销售总额: {float(total_amount_decimal):.2f} 元")
            output.append(f"损耗总额: {float(total_loss_decimal):.2f} 元")
            output.append(f"净利润: {float(net_profit):.2f} 元")
            if settlement.operator:
                output.append(f"结算操作员: {settlement.operator}")
            output.append("-" * 80)
        else:
            output.append("-" * 80)
            output.append("该日期尚未进行结算")
        
        loss_summary = SettlementService.get_daily_loss(settlement_date)
        if loss_summary['losses']:
            output.append("损耗明细:")
            output.append(f"{'ID':<6} {'商品名称':<15} {'数量':<10} {'原因':<15} {'金额':<12}")
            
            for loss in loss_summary['losses']:
                output.append(
                    f"{loss['loss_id']:<6} {loss['product_name'] or '未知':<15} {loss['quantity']:<10.3f} "
                    f"{loss['reason'] or '未说明':<15} {loss['amount']:<12.2f}"
                )
        
        output.append("=" * 80)
        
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
        output.append("=" * 90)
        output.append(f" " * 35 + f"【{year}年{month}月结算报表】")
        output.append("=" * 90)
        output.append(f"{'日期':<12} {'订单数':<8} {'销售额':<15} {'损耗额':<15} {'净利润':<15} {'操作员':<10}")
        output.append("-" * 90)
        
        total_orders = 0
        total_amount = Decimal('0')
        total_loss = Decimal('0')
        
        for settlement in settlements:
            amount_decimal = float_to_decimal(settlement.total_amount)
            loss_decimal = float_to_decimal(settlement.total_loss)
            net_profit = amount_decimal - loss_decimal
            
            total_orders += settlement.total_orders
            total_amount += amount_decimal
            total_loss += loss_decimal
            
            output.append(
                f"{settlement.settlement_date:<12} {settlement.total_orders:<8} "
                f"{float(amount_decimal):<15.2f} {float(loss_decimal):<15.2f} {float(net_profit):<15.2f} "
                f"{settlement.operator or '':<10}"
            )
        
        output.append("-" * 90)
        net_total = total_amount - total_loss
        output.append(
            f"{'合计':<12} {total_orders:<8} "
            f"{float(total_amount):<15.2f} {float(total_loss):<15.2f} {float(net_total):<15.2f}"
        )
        output.append("=" * 90)
        
        return "\n".join(output)
    
    @staticmethod
    def print_loss_detail(loss_id):
        loss = LossRecord.get_by_id(loss_id)
        if not loss:
            return "损耗记录不存在"
        
        product = Product.get_by_id(loss.product_id)
        
        output = []
        output.append("=" * 60)
        output.append(" " * 25 + "【损耗记录详情】")
        output.append("=" * 60)
        output.append(f"记录ID: {loss.id}")
        output.append(f"商品ID: {loss.product_id}")
        output.append(f"商品名称: {loss.product_name or '未知'}")
        output.append(f"商品编码: {loss.product_code or '无'}")
        output.append(f"损耗数量: {loss.quantity}")
        
        if product:
            quantity_decimal = float_to_decimal(loss.quantity)
            price_decimal = float_to_decimal(product.price)
            loss_amount = quantity_decimal * price_decimal
            output.append(f"商品单价: {float(price_decimal):.2f} 元")
            output.append(f"损耗金额: {float(loss_amount):.2f} 元")
            output.append(f"当前库存: {product.stock}")
        
        output.append(f"损耗原因: {loss.reason or '未说明'}")
        output.append(f"操作员: {loss.operator or '系统'}")
        output.append(f"记录时间: {loss.recorded_at}")
        output.append("=" * 60)
        
        return "\n".join(output)
