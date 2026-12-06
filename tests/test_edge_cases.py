import pytest
from src.data_loader.file_loader import FileLoader
from src.common.exceptions import InputError
from src.trading.order_manager import OrderManager
from src.trading.client_manager import ClientManager

def test_missing_columns(tmp_path):
    (tmp_path/'clients.csv').write_text('client_id\nC\n')
    with pytest.raises(InputError,match='missing columns'):
        FileLoader(tmp_path).clients()

def test_invalid_quantity(order):
    with pytest.raises(ValueError):
        order(quantity=0)

def test_empty_holdings(tmp_path):
    (tmp_path/'holdings.csv').write_text('client_id,symbol,total,pledged,sold_today\n')
    assert FileLoader(tmp_path).holdings() == []
