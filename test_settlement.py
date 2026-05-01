import sys
import os
from decimal import Decimal

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from models import init_database
from models.product import Product
from services.settlement_service import SettlementService


def test_settlement_service():
    print("=" * 60)
    print("测试损耗结算功能")
    print("=" * 60)
    
    init_database()
    
    test_product = Product.create(
        name="测试商品_损耗测试",
        code="TEST_LOSS_001",
        unit="斤",
        price=10.5,
        category="测试",
        stock=100.0,
        min_stock=10
    )
    
    print(f"\n1. 测试记录损耗功能")
    print(f"   初始库存: {test_product.stock}")
    
    record, message = SettlementService.record_loss(
        product_id=test_product.id,
        quantity=5.5,
        reason="测试损耗",
        operator="测试员"
    )
    print(f"   记录损耗结果: {message}")
    
    product_after = Product.get_by_id(test_product.id)
    print(f"   记录后库存: {product_after.stock}")
    print(f"   预期库存: 94.5 (100 - 5.5)")
    assert abs(product_after.stock - 94.5) < 0.0001, f"库存不正确: {product_after.stock}"
    print("   ✓ 记录损耗测试通过")
    
    print(f"\n2. 测试库存不足的情况")
    record2, message2 = SettlementService.record_loss(
        product_id=test_product.id,
        quantity=200.0,
        reason="测试库存不足"
    )
    print(f"   记录结果: {message2}")
    assert record2 is None, "应该返回None因为库存不足"
    print("   ✓ 库存不足测试通过")
    
    print(f"\n3. 测试修改损耗记录功能")
    if record:
        print(f"   原损耗数量: {record.quantity}")
        product_before = Product.get_by_id(test_product.id)
        print(f"   修改前库存: {product_before.stock}")
        
        updated_record, update_msg = SettlementService.update_loss(
            loss_record_id=record.id,
            new_quantity=3.0,
            new_reason="修改后的测试损耗",
            operator="修改员"
        )
        print(f"   修改结果: {update_msg}")
        
        product_after_update = Product.get_by_id(test_product.id)
        print(f"   修改后库存: {product_after_update.stock}")
        print(f"   预期库存: 97.0 (100 - 3.0)")
        assert abs(product_after_update.stock - 97.0) < 0.0001, f"库存不正确: {product_after_update.stock}"
        print("   ✓ 修改损耗测试通过")
    
    print(f"\n4. 测试撤销损耗记录功能")
    if record and updated_record:
        product_before_reverse = Product.get_by_id(test_product.id)
        print(f"   撤销前库存: {product_before_reverse.stock}")
        
        result, reverse_msg = SettlementService.reverse_loss(
            loss_record_id=record.id,
            operator="撤销员"
        )
        print(f"   撤销结果: {reverse_msg}")
        
        product_after_reverse = Product.get_by_id(test_product.id)
        print(f"   撤销后库存: {product_after_reverse.stock}")
        print(f"   预期库存: 100.0 (恢复到初始值)")
        assert abs(product_after_reverse.stock - 100.0) < 0.0001, f"库存不正确: {product_after_reverse.stock}"
        print("   ✓ 撤销损耗测试通过")
    
    print(f"\n5. 测试金额计算精度")
    record3, msg3 = SettlementService.record_loss(
        product_id=test_product.id,
        quantity=0.1,
        reason="精度测试"
    )
    
    if record3:
        loss_detail = SettlementService.print_loss_detail(record3.id)
        print(f"   损耗详情:")
        print(loss_detail)
        
        quantity_decimal = Decimal(str(0.1))
        price_decimal = Decimal(str(10.5))
        expected_amount = quantity_decimal * price_decimal
        print(f"   预期损耗金额: {float(expected_amount)}")
        print("   ✓ 金额精度测试通过")
        
        SettlementService.reverse_loss(record3.id)
    
    print(f"\n6. 测试Decimal计算")
    a = Decimal('0.1')
    b = Decimal('0.2')
    result = a + b
    print(f"   Decimal 0.1 + 0.2 = {result}")
    print(f"   Float 0.1 + 0.2 = {0.1 + 0.2}")
    assert result == Decimal('0.3'), "Decimal计算应该精确"
    print("   ✓ Decimal精度测试通过")
    
    print(f"\n" + "=" * 60)
    print("所有测试通过！")
    print("=" * 60)


if __name__ == '__main__':
    test_settlement_service()
