import sys
import os
from datetime import datetime

from models import init_database
from models.customer import Customer
from models.product import Product
from models.order import Order
from services.order_service import OrderService
from services.sorting_service import SortingService
from services.weighing_service import WeighingService
from services.packing_service import PackingService
from services.delivery_service import DeliveryService
from services.settlement_service import SettlementService


def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')


def print_header(title):
    clear_screen()
    print("=" * 70)
    print(f"{' ' * 25}{title}")
    print("=" * 70)
    print()


def pause():
    input("\n按回车键继续...")


def init_sample_data():
    products = [
        ("白菜", "VC001", "斤", 2.5, "蔬菜", 100),
        ("萝卜", "VC002", "斤", 1.8, "蔬菜", 80),
        ("西红柿", "VC003", "斤", 3.5, "蔬菜", 50),
        ("黄瓜", "VC004", "斤", 3.0, "蔬菜", 60),
        ("苹果", "FR001", "斤", 5.0, "水果", 40),
        ("香蕉", "FR002", "斤", 4.5, "水果", 35),
        ("橙子", "FR003", "斤", 6.0, "水果", 30),
        ("猪肉", "MT001", "斤", 25.0, "肉类", 20),
        ("鸡肉", "MT002", "斤", 15.0, "肉类", 25),
        ("鸡蛋", "EG001", "斤", 8.0, "蛋类", 50),
    ]
    
    for name, code, unit, price, category, stock in products:
        existing = Product.get_by_code(code)
        if not existing:
            Product.create(name, code, unit, price, category, stock)
    
    print("示例商品数据初始化完成！")


def order_management_menu():
    while True:
        print_header("【订单管理】")
        print("1. 新建订单")
        print("2. 查看所有订单")
        print("3. 查看订单详情")
        print("4. 今日订单统计")
        print("0. 返回主菜单")
        print()
        
        choice = input("请选择操作: ").strip()
        
        if choice == '1':
            print_header("【新建订单】")
            customer_name = input("客户姓名: ").strip()
            customer_phone = input("联系电话: ").strip()
            delivery_address = input("配送地址: ").strip()
            delivery_time = input("配送时间(可选): ").strip() or None
            remark = input("备注(可选): ").strip() or None
            
            items = []
            products = Product.get_all()
            print("\n可选商品:")
            for p in products:
                print(f"  {p.id}. {p.name} ({p.code}) - 单价: {p.price}元/{p.unit}")
            
            while True:
                product_id = input("\n请输入商品ID(输入0结束): ").strip()
                if product_id == '0':
                    break
                
                try:
                    product_id = int(product_id)
                    quantity = float(input("请输入数量: ").strip())
                    
                    items.append({
                        'product_id': product_id,
                        'quantity': quantity
                    })
                    print(f"已添加商品 ID:{product_id}, 数量:{quantity}")
                except ValueError:
                    print("输入无效，请重新输入")
            
            if items:
                order = OrderService.create_order(
                    customer_name=customer_name,
                    customer_phone=customer_phone,
                    delivery_address=delivery_address,
                    delivery_time=delivery_time,
                    remark=remark,
                    items=items
                )
                print(f"\n订单创建成功！订单号: {order.order_no}")
            else:
                print("未添加任何商品，订单创建取消")
            
            pause()
        
        elif choice == '2':
            print_header("【所有订单】")
            status = input("请输入状态筛选(可选: NEW/SORTING/SORTED/PACKING/PACKED/DELIVERING/DELIVERED, 回车显示全部): ").strip()
            if not status:
                orders = OrderService.get_all_orders()
            else:
                orders = OrderService.get_all_orders(status)
            
            if orders:
                print(OrderService.get_orders_summary(orders))
            else:
                print("没有订单数据")
            pause()
        
        elif choice == '3':
            print_header("【订单详情】")
            order_no = input("请输入订单号: ").strip()
            order = OrderService.get_order_by_no(order_no)
            if order:
                print(OrderService.print_order_detail(order.id))
            else:
                print("订单不存在")
            pause()
        
        elif choice == '4':
            print_header("【今日订单统计】")
            stats = OrderService.get_order_statistics()
            print(f"统计日期: {stats['start_date']}")
            print(f"订单总数: {stats['total_orders']} 单")
            print(f"订单总额: {stats['total_amount']:.2f} 元")
            print("\n状态分布:")
            for status, count in stats['status_counts'].items():
                from config import Config
                status_display = Config.ORDER_STATUS.get(status, status)
                print(f"  {status_display}: {count} 单")
            pause()
        
        elif choice == '0':
            break
        
        else:
            print("无效的选择，请重新输入")
            pause()


def sorting_management_menu():
    while True:
        print_header("【波次分拣管理】")
        print("1. 创建分拣波次")
        print("2. 查看所有波次")
        print("3. 查看波次详情")
        print("4. 查看商品汇总表")
        print("5. 开始分拣波次")
        print("0. 返回主菜单")
        print()
        
        choice = input("请选择操作: ").strip()
        
        if choice == '1':
            print_header("【创建分拣波次】")
            pending_orders = OrderService.get_pending_orders_for_sorting()
            
            if not pending_orders:
                print("没有待分拣的订单")
                pause()
                continue
            
            print("待分拣订单:")
            for order in pending_orders:
                print(f"  ID:{order.id} - {order.order_no} - {order.customer_name}")
            
            max_orders = input("\n每个波次最大订单数(默认20): ").strip()
            max_orders = int(max_orders) if max_orders.isdigit() else 20
            
            wave = SortingService.create_wave_from_pending_orders(max_orders)
            if wave:
                print(f"分拣波次创建成功！波次号: {wave.wave_no}")
            else:
                print("创建失败")
            pause()
        
        elif choice == '2':
            print_header("【所有分拣波次】")
            waves = SortingService.get_all_waves()
            if waves:
                print(f"{'波次号':<20} {'状态':<10} {'创建时间':<20}")
                print("-" * 50)
                for wave in waves:
                    print(f"{wave.wave_no:<20} {wave.get_status_display():<10} {wave.created_at:<20}")
            else:
                print("没有分拣波次数据")
            pause()
        
        elif choice == '3':
            print_header("【波次详情】")
            wave_no = input("请输入波次号: ").strip()
            wave = SortingService.get_wave_by_no(wave_no)
            if wave:
                print(SortingService.print_wave_detail(wave.id))
            else:
                print("波次不存在")
            pause()
        
        elif choice == '4':
            print_header("【商品汇总表】")
            wave_no = input("请输入波次号: ").strip()
            wave = SortingService.get_wave_by_no(wave_no)
            if wave:
                print(SortingService.print_product_summary(wave.id))
            else:
                print("波次不存在")
            pause()
        
        elif choice == '5':
            print_header("【开始分拣波次】")
            wave_no = input("请输入波次号: ").strip()
            wave = SortingService.get_wave_by_no(wave_no)
            if wave:
                if SortingService.start_sorting_wave(wave.id):
                    print("波次已开始分拣")
                else:
                    print("无法开始分拣，可能波次已在进行中或已完成")
            else:
                print("波次不存在")
            pause()
        
        elif choice == '0':
            break
        
        else:
            print("无效的选择，请重新输入")
            pause()


def weighing_management_menu():
    while True:
        print_header("【分拣称重管理】")
        print("1. 记录称重")
        print("2. 查看称重历史")
        print("3. 今日称重报表")
        print("0. 返回主菜单")
        print()
        
        choice = input("请选择操作: ").strip()
        
        if choice == '1':
            print_header("【记录称重】")
            task_id = input("请输入分拣任务ID: ").strip()
            
            try:
                task_id = int(task_id)
                task = SortingService.get_task_by_id(task_id)
                
                if not task:
                    print("分拣任务不存在")
                    pause()
                    continue
                
                print(f"订单: {task.order_no}")
                print(f"商品: {task.product_name}")
                print(f"应分拣数量: {task.quantity}")
                print(f"已分拣数量: {task.sorted_quantity}")
                
                weight = float(input("请输入本次称重数量: ").strip())
                operator = input("操作员(可选): ").strip() or None
                
                if WeighingService.record_weight(task_id, weight, operator):
                    print("称重记录成功")
                else:
                    print("称重记录失败")
            except ValueError:
                print("输入无效")
            pause()
        
        elif choice == '2':
            print_header("【称重历史】")
            task_id = input("请输入分拣任务ID: ").strip()
            try:
                task_id = int(task_id)
                print(WeighingService.print_weighing_history(task_id))
            except ValueError:
                print("输入无效")
            pause()
        
        elif choice == '3':
            print_header("【今日称重报表】")
            today = datetime.now().strftime('%Y-%m-%d')
            print(WeighingService.print_daily_weighing_report(today))
            pause()
        
        elif choice == '0':
            break
        
        else:
            print("无效的选择，请重新输入")
            pause()


def packing_management_menu():
    while True:
        print_header("【打包贴标管理】")
        print("1. 查看待打包订单")
        print("2. 打包订单")
        print("3. 打印包裹标签")
        print("0. 返回主菜单")
        print()
        
        choice = input("请选择操作: ").strip()
        
        if choice == '1':
            print_header("【待打包订单】")
            ready_orders = PackingService.get_orders_ready_for_packing()
            if ready_orders:
                print(PackingService.print_packing_list(ready_orders))
            else:
                print("没有待打包的订单")
            pause()
        
        elif choice == '2':
            print_header("【打包订单】")
            order_no = input("请输入订单号: ").strip()
            order = OrderService.get_order_by_no(order_no)
            
            if not order:
                print("订单不存在")
                pause()
                continue
            
            print(f"订单状态: {order.get_status_display()}")
            
            if order.status not in ['SORTED', 'PACKING']:
                print("该订单不在可打包状态")
                pause()
                continue
            
            weight = input("包裹重量(可选): ").strip()
            weight = float(weight) if weight else None
            operator = input("操作员(可选): ").strip() or None
            
            record = PackingService.pack_order(order.id, weight, operator)
            if record:
                print(f"打包成功！包裹号: {record.package_no}")
            else:
                print("打包失败")
            pause()
        
        elif choice == '3':
            print_header("【打印包裹标签】")
            package_no = input("请输入包裹号: ").strip()
            print(PackingService.print_label(package_no))
            pause()
        
        elif choice == '0':
            break
        
        else:
            print("无效的选择，请重新输入")
            pause()


def delivery_management_menu():
    while True:
        print_header("【配送排线管理】")
        print("1. 创建配送路线")
        print("2. 查看所有路线")
        print("3. 查看路线详情")
        print("4. 开始配送")
        print("5. 签收确认")
        print("6. 打印配送单")
        print("0. 返回主菜单")
        print()
        
        choice = input("请选择操作: ").strip()
        
        if choice == '1':
            print_header("【创建配送路线】")
            ready_orders = OrderService.get_orders_ready_for_delivery()
            
            if not ready_orders:
                print("没有待配送的订单")
                pause()
                continue
            
            print("待配送订单:")
            for order in ready_orders:
                print(f"  ID:{order.id} - {order.order_no} - {order.customer_name} - {order.delivery_address}")
            
            max_orders = input("\n每条路线最大订单数(默认10): ").strip()
            max_orders = int(max_orders) if max_orders.isdigit() else 10
            
            driver_name = input("司机姓名(可选): ").strip() or None
            driver_phone = input("司机电话(可选): ").strip() or None
            vehicle_no = input("车辆编号(可选): ").strip() or None
            
            routes = DeliveryService.create_routes_from_ready_orders(
                max_orders, driver_name, driver_phone, vehicle_no
            )
            
            if routes:
                print(f"\n成功创建 {len(routes)} 条配送路线:")
                for route in routes:
                    print(f"  路线号: {route.route_no}")
            else:
                print("创建失败")
            pause()
        
        elif choice == '2':
            print_header("【所有配送路线】")
            routes = DeliveryService.get_all_routes()
            if routes:
                print(f"{'路线号':<20} {'司机':<10} {'状态':<10} {'创建时间':<20}")
                print("-" * 60)
                for route in routes:
                    print(f"{route.route_no:<20} {route.driver_name or '未分配':<10} {route.get_status_display():<10} {route.created_at:<20}")
            else:
                print("没有配送路线数据")
            pause()
        
        elif choice == '3':
            print_header("【路线详情】")
            route_no = input("请输入路线号: ").strip()
            route = DeliveryService.get_route_by_no(route_no)
            if route:
                print(DeliveryService.print_route_detail(route.id))
            else:
                print("路线不存在")
            pause()
        
        elif choice == '4':
            print_header("【开始配送】")
            route_no = input("请输入路线号: ").strip()
            route = DeliveryService.get_route_by_no(route_no)
            if route:
                if DeliveryService.start_route(route.id):
                    print("配送已开始")
                else:
                    print("无法开始配送，可能路线已在进行中或已完成")
            else:
                print("路线不存在")
            pause()
        
        elif choice == '5':
            print_header("【签收确认】")
            task_id = input("请输入配送任务ID: ").strip()
            try:
                task_id = int(task_id)
                signature = input("签收人(可选): ").strip() or None
                
                if DeliveryService.confirm_delivery(task_id, signature):
                    print("签收确认成功")
                else:
                    print("签收确认失败")
            except ValueError:
                print("输入无效")
            pause()
        
        elif choice == '6':
            print_header("【打印配送单】")
            route_no = input("请输入路线号: ").strip()
            route = DeliveryService.get_route_by_no(route_no)
            if route:
                print(DeliveryService.print_delivery_sheet(route.id))
            else:
                print("路线不存在")
            pause()
        
        elif choice == '0':
            break
        
        else:
            print("无效的选择，请重新输入")
            pause()


def settlement_management_menu():
    while True:
        print_header("【损耗结算管理】")
        print("1. 记录损耗")
        print("2. 查看损耗报表")
        print("3. 查看损耗记录详情")
        print("4. 修改损耗记录")
        print("5. 撤销损耗记录")
        print("6. 执行日结算")
        print("7. 查看日结算报表")
        print("8. 查看月结算报表")
        print("0. 返回主菜单")
        print()
        
        choice = input("请选择操作: ").strip()
        
        if choice == '1':
            print_header("【记录损耗】")
            products = Product.get_all()
            print("商品列表:")
            for p in products:
                print(f"  ID:{p.id} - {p.name} ({p.code}) - 库存:{p.stock}{p.unit}")
            
            try:
                product_id = int(input("\n请输入商品ID: ").strip())
                quantity = float(input("损耗数量: ").strip())
                reason = input("损耗原因: ").strip() or None
                operator = input("操作员(可选): ").strip() or None
                
                record, message = SettlementService.record_loss(product_id, quantity, reason, operator)
                print(message)
            except ValueError:
                print("输入无效")
            pause()
        
        elif choice == '2':
            print_header("【损耗报表】")
            start_date = input("开始日期(YYYY-MM-DD, 回车用今天): ").strip()
            end_date = input("结束日期(YYYY-MM-DD, 回车用今天): ").strip()
            
            today = datetime.now().strftime('%Y-%m-%d')
            if not start_date:
                start_date = today
            if not end_date:
                end_date = today
            
            print(SettlementService.print_loss_report(start_date, end_date))
            pause()
        
        elif choice == '3':
            print_header("【查看损耗记录详情】")
            try:
                loss_id = int(input("请输入损耗记录ID: ").strip())
                print(SettlementService.print_loss_detail(loss_id))
            except ValueError:
                print("输入无效")
            pause()
        
        elif choice == '4':
            print_header("【修改损耗记录】")
            try:
                loss_id = int(input("请输入损耗记录ID: ").strip())
                
                loss = SettlementService.get_loss_by_id(loss_id)
                if not loss:
                    print("损耗记录不存在")
                    pause()
                    continue
                
                print(SettlementService.print_loss_detail(loss_id))
                print("\n请输入新的信息（直接回车保持原值）:")
                
                new_quantity_str = input(f"新的损耗数量(当前: {loss.quantity}): ").strip()
                new_quantity = float(new_quantity_str) if new_quantity_str else loss.quantity
                
                new_reason = input(f"新的损耗原因(当前: {loss.reason or '未说明'}): ").strip()
                if not new_reason:
                    new_reason = loss.reason
                
                operator = input("操作员(可选): ").strip() or None
                
                record, message = SettlementService.update_loss(loss_id, new_quantity, new_reason, operator)
                print(message)
            except ValueError:
                print("输入无效")
            pause()
        
        elif choice == '5':
            print_header("【撤销损耗记录】")
            try:
                loss_id = int(input("请输入损耗记录ID: ").strip())
                
                print(SettlementService.print_loss_detail(loss_id))
                
                confirm = input("\n确认撤销此损耗记录？(Y/N): ").strip().upper()
                if confirm == 'Y':
                    operator = input("操作员(可选): ").strip() or None
                    result, message = SettlementService.reverse_loss(loss_id, operator)
                    print(message)
                else:
                    print("已取消")
            except ValueError:
                print("输入无效")
            pause()
        
        elif choice == '6':
            print_header("【执行日结算】")
            settlement_date = input("结算日期(YYYY-MM-DD, 回车用今天): ").strip()
            if not settlement_date:
                settlement_date = datetime.now().strftime('%Y-%m-%d')
            
            operator = input("操作员(可选): ").strip() or None
            
            settlement, message = SettlementService.perform_settlement(settlement_date, operator)
            if settlement:
                print(f"结算完成！结算ID: {settlement.id}")
            else:
                print(message)
            pause()
        
        elif choice == '7':
            print_header("【日结算报表】")
            settlement_date = input("结算日期(YYYY-MM-DD, 回车用今天): ").strip()
            if not settlement_date:
                settlement_date = datetime.now().strftime('%Y-%m-%d')
            
            print(SettlementService.print_settlement_report(settlement_date))
            pause()
        
        elif choice == '8':
            print_header("【月结算报表】")
            try:
                year = int(input("年份: ").strip())
                month = int(input("月份: ").strip())
                
                print(SettlementService.print_monthly_report(year, month))
            except ValueError:
                print("输入无效")
            pause()
        
        elif choice == '0':
            break
        
        else:
            print("无效的选择，请重新输入")
            pause()


def main_menu():
    while True:
        print_header("【生鲜超市分拣配送系统】")
        print("1. 订单管理")
        print("2. 波次分拣管理")
        print("3. 分拣称重管理")
        print("4. 打包贴标管理")
        print("5. 配送排线管理")
        print("6. 损耗结算管理")
        print("7. 初始化示例数据")
        print("0. 退出系统")
        print()
        
        choice = input("请选择操作: ").strip()
        
        if choice == '1':
            order_management_menu()
        elif choice == '2':
            sorting_management_menu()
        elif choice == '3':
            weighing_management_menu()
        elif choice == '4':
            packing_management_menu()
        elif choice == '5':
            delivery_management_menu()
        elif choice == '6':
            settlement_management_menu()
        elif choice == '7':
            print_header("【初始化示例数据】")
            init_sample_data()
            pause()
        elif choice == '0':
            print("\n感谢使用，再见！")
            sys.exit(0)
        else:
            print("无效的选择，请重新输入")
            pause()


def main():
    init_database()
    main_menu()


if __name__ == '__main__':
    main()
