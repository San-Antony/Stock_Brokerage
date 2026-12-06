from decimal import Decimal
from src.models.order import Order, OrderDecision
from src.models.client import Client
from src.models.holding import Holding
from src.trading.margin_engine import MarginEngine, MarginAllocation
from src.trading.holdings_validator import HoldingsValidator
from src.trading.price_validator import PriceValidator

class OrderValidator:
    def validate(self, order: Order, client: Client, holding: Holding,
                 close: Decimal) -> tuple[OrderDecision, MarginAllocation]:
        """Evaluate all applicable rules in BR-11 precedence order."""
        failures = []
        shortfall = HoldingsValidator().shortfall(order, holding)
        if shortfall:
            failures.append(('BR-05', f'Holdings shortfall: {shortfall}'))
        allocation = MarginEngine().allocate(order, client.available_cash, client.eligible_collateral)
        if not allocation.sufficient:
            failures.append(('BR-01', 'Insufficient margin'))
        if not PriceValidator().valid(order.price, close):
            failures.append(('BR-11', 'Price outside permitted band'))
        accepted = not failures
        return OrderDecision(order.order_id, 'ACCEPTED' if accepted else 'REJECTED', accepted,
                             tuple(x[0] for x in failures), tuple(x[1] for x in failures),
                             allocation.required, client.available_cash, client.eligible_collateral,
                             order.trade_value, shortfall), allocation
