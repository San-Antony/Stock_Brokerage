import pytest
from decimal import Decimal as D
from src.trading.price_validator import PriceValidator

@pytest.mark.parametrize('price,valid',[('110',True),('90',True),('110.01',False),('89.99',False)])
def test_band(price,valid):
    assert PriceValidator().valid(D(price),D('100')) == valid
