from decimal import Decimal as D
from src.models.client import Client
from src.trading.client_manager import ClientManager

def test_update():
    m = ClientManager([Client('C',D('10'),D('0'))],[])
    m.update_client(Client('C',D('20'),D('0')))
    assert m.client('C').available_cash == D('20')
    assert m.holding('C','S').free == 0
