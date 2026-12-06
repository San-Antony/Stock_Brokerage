from src.common.enums import Side, Product
from src.models.order import Order
from src.models.holding import Holding

class HoldingsValidator:
    def shortfall(self, order: Order, holding: Holding) -> int:
        """Return delivery sale shortfall; intraday shorts are permitted."""
        if order.side == Side.SELL and order.product == Product.DELIVERY:
            return holding.shortfall(order.quantity)
        return 0
