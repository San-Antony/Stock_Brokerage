import pytest
from decimal import Decimal as D
from src.trading.charges_engine import ChargesEngine

@pytest.mark.parametrize('product,quantity,expected',[('DELIVERY',100,'0'),('INTRADAY',100,'3'),('INTRADAY',1000,'20'),('INTRADAY',1,'1')])
def test_brokerage(order,product,quantity,expected):
    assert ChargesEngine().calculate(order(product=product,quantity=quantity)).brokerage == D(expected)

@pytest.mark.parametrize('side,product,expected',[('BUY','DELIVERY',('0','10','.35','.01','1.50','.06')),('SELL','DELIVERY',('0','10','.35','.01','0','.06')),('BUY','INTRADAY',('3','0','.35','.01','.30','.60')),('SELL','INTRADAY',('3','2.50','.35','.01','0','.60'))])
def test_charges(order,side,product,expected):
    n = ChargesEngine().calculate(order(side=side,product=product))
    actual = (n.brokerage,n.stt,n.exchange_charge,n.sebi_fee,n.stamp_duty,n.gst)
    assert actual == tuple(map(D,expected))
    assert n.total_charges == sum(actual)
    assert all(x.as_tuple().exponent == -2 for x in actual)
