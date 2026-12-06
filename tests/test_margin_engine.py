from decimal import Decimal as D
from src.trading.margin_engine import MarginEngine

def test_delivery(order):
    assert MarginEngine().required(order()) == D('10000')

def test_intraday(order):
    assert MarginEngine().required(order(product='INTRADAY')) == D('2000')

def test_cap(order):
    a = MarginEngine().allocate(order(product='INTRADAY'), D('1000'), D('9000'))
    assert a.sufficient and a.cash == a.collateral == D('1000')

def test_insufficient(order):
    assert not MarginEngine().allocate(order(), D('4999'), D('10000')).sufficient
