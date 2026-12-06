from decimal import Decimal
from src.common.money import nonnegative
from src.config import PRICE_BAND

class PriceValidator:
    def valid(self, price: Decimal, previous_close: Decimal) -> bool:
        """Check inclusive price boundaries."""
        if nonnegative(previous_close) == 0:
            raise ValueError('Previous close must be positive')
        return previous_close * (1 - PRICE_BAND) <= price <= previous_close * (1 + PRICE_BAND)
