from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from src.common.enums import Side, Product
from src.common.money import nonnegative

@dataclass(frozen=True)
class Order:
    order_id: str
    client_id: str
    symbol: str
    side: Side
    product: Product
    quantity: int
    price: Decimal
    trading_date: date
    timestamp: datetime

    def __post_init__(self):
        if not all((self.order_id, self.client_id, self.symbol)):
            raise ValueError('Blank identifier')
        if type(self.quantity) is not int or self.quantity <= 0 or nonnegative(self.price) == 0:
            raise ValueError('Quantity and price must be positive')
        if not isinstance(self.side, Side) or not isinstance(self.product, Product):
            raise ValueError('Invalid side or product')
        if self.timestamp.date() != self.trading_date:
            raise ValueError('Timestamp date mismatch')

    @property
    def trade_value(self) -> Decimal:
        return self.price * self.quantity

@dataclass(frozen=True)
class OrderDecision:
    order_id: str
    status: str
    accepted: bool
    failed_rule_ids: tuple[str, ...]
    rejection_reasons: tuple[str, ...]
    required_margin: Decimal
    available_cash: Decimal
    eligible_collateral: Decimal
    trade_value: Decimal
    holdings_shortfall: int = 0
