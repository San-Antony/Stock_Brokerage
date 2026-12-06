from dataclasses import dataclass
from decimal import Decimal
from src.common.enums import Side, Product
from src.common.money import D, nonnegative
from src.config import DELIVERY_MARGIN, INTRADAY_MARGIN, COLLATERAL_CAP
from src.models.order import Order

@dataclass(frozen=True)
class MarginAllocation:
    required: Decimal
    cash: Decimal
    collateral: Decimal
    sufficient: bool

class MarginEngine:
    def required(self, order: Order) -> Decimal:
        """Return exact required margin, before any settlement."""
        rate = INTRADAY_MARGIN if order.product == Product.INTRADAY else (
            DELIVERY_MARGIN if order.side == Side.BUY else D('0'))
        return order.trade_value * rate

    def allocate(self, order: Order, cash: Decimal, collateral: Decimal) -> MarginAllocation:
        """Allocate eligible collateral up to the cap, then cash."""
        nonnegative(cash)
        nonnegative(collateral)
        required = self.required(order)
        used = min(collateral, required * COLLATERAL_CAP)
        needed = required - used
        return MarginAllocation(required, needed, used, cash >= needed)
