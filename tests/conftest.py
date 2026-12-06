import pytest
from datetime import date, datetime
from decimal import Decimal as D
from src.models.order import Order
from src.common.enums import Side, Product

@pytest.fixture
def order():
    def make(side='BUY', product='DELIVERY', quantity=100, price='100', oid='O1'):
        return Order(oid, 'C', 'S', Side(side), Product(product), quantity, D(price), date(2026,12,7), datetime(2026,12,7,9,30))
    return make
