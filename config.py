import os

class Config:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    DATA_DIR = os.path.join(BASE_DIR, 'data')
    
    DATABASE_PATH = os.path.join(DATA_DIR, 'supermarket.db')
    
    ORDER_STATUS = {
        'NEW': '新建',
        'SORTING': '分拣中',
        'SORTED': '已分拣',
        'PACKING': '打包中',
        'PACKED': '已打包',
        'DELIVERING': '配送中',
        'DELIVERED': '已签收',
        'CANCELLED': '已取消'
    }
    
    SORTING_STATUS = {
        'PENDING': '待分拣',
        'IN_PROGRESS': '分拣中',
        'COMPLETED': '已完成'
    }
    
    DELIVERY_STATUS = {
        'PENDING': '待配送',
        'IN_PROGRESS': '配送中',
        'COMPLETED': '已完成'
    }
