from decimal import Decimal as D
from src.models.client import Client
from src.models.holding import Holding
from src.trading.client_manager import ClientManager
from src.trading.order_manager import OrderManager

def manager(cash='10000',holdings=100):
    return OrderManager(ClientManager([Client('C',D(cash),D('0'))],[Holding('C','S',holdings)]),{'S':D('100')})

def test_execute(order):
    m = manager()
    d,n = m.process(order())
    assert d.accepted and n and m.state.client('C').available_cash == 0
    assert not m.process(order(oid='O2'))[0].accepted

def test_multiple(order):
    d,n = manager(holdings=0).process(order(side='SELL',price='120'))
    assert d.failed_rule_ids == ('BR-05','BR-11') and n is None

def test_margin_band(order):
    d,n = manager(cash='0').process(order(price='120'))
    assert d.failed_rule_ids == ('BR-01','BR-11') and n is None

def test_sell_reservation(order):
    m = manager()
    assert m.process(order(side='SELL'))[0].accepted
    assert not m.process(order(side='SELL',oid='O2'))[0].accepted

def test_intraday_short(order):
    assert manager(holdings=0).process(order(side='SELL',product='INTRADAY'))[0].accepted
