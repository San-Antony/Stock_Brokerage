from src.models.holding import Holding
from src.trading.holdings_validator import HoldingsValidator

def test_free():
    assert Holding('C','S',120,20,10).free == 90

def test_pledged():
    assert Holding('C','S',100,20,0).free == 80

def test_sold():
    assert Holding('C','S',100,0,20).free == 80

def test_sufficient(order):
    assert HoldingsValidator().shortfall(order(side='SELL'), Holding('C','S',100)) == 0

def test_shortfall(order):
    assert HoldingsValidator().shortfall(order(side='SELL'), Holding('C','S',90)) == 10

def test_intraday_short(order):
    assert HoldingsValidator().shortfall(order(side='SELL',product='INTRADAY'), Holding('C','S')) == 0
