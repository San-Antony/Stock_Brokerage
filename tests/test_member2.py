from datetime import date
from decimal import Decimal as D
from src.settlement.settlement_engine import next_business_day
from src.settlement.auction_engine import auction_cost
from src.settlement.interest_engine import interest
from src.risk.collateral_engine import collateral_value
from src.models.holding import Holding
from src.data_loader.file_loader import FileLoader
from src.settlement.state import BrokerageState
from src.trading.order_manager import OrderManager
from pathlib import Path

def test_friday_holiday():
    assert next_business_day(date(2026,12,4),{date(2026,12,7)})==date(2026,12,8)

def test_auction():
    assert auction_cost(2,D(100))==D(240)

def test_interest():
    assert interest(D(-1000))==D('.50')
    assert interest(D(-1))==D(0)

def test_haircuts():
    h=Holding('C','S',10,10)
    assert [collateral_value(h,D(100),g) for g in ('GROUP_A','GROUP_B','GROUP_C')]==[D(900),D(750),D(0)]

def test_integration():
    loader=FileLoader(Path('data'))
    state=BrokerageState(loader.clients(),loader.holdings(),loader.holidays(),loader.prices(),{'DUMMY':'GROUP_A'})
    manager=OrderManager(state,loader.prices())
    orders=loader.orders()
    assert manager.process(orders[0])[0].accepted
    assert manager.process(orders[1])[0].accepted
    assert state.usable_proceeds('DEMO1')==D(1600)
    state.end_day(orders[0].trading_date)
    state.start_day(date(2026,12,8))
    assert not state.pending
    assert state.holding('DEMO1','DUMMY').total==90
    assert state.usable_proceeds('DEMO1')==0
