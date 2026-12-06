from decimal import Decimal
from dataclasses import replace
from src.models.order import Order, OrderDecision
from src.models.contract_note import ContractNote
from src.trading.client_manager import TradingState
from src.trading.order_validator import OrderValidator
from src.trading.contract_note_generator import ContractNoteGenerator

class OrderManager:
    def __init__(self, state: TradingState, prices: dict[str, Decimal]):
        self.state = state
        self.prices = prices
        self.seen: set[str] = set()

    def process(self, order: Order) -> tuple[OrderDecision, ContractNote | None]:
        """Validate, reserve and execute once in a single-threaded session."""
        if order.order_id in self.seen:
            raise ValueError('Duplicate order ID: ' + order.order_id)
        client = self.state.client(order.client_id)
        holding = self.state.holding(order.client_id, order.symbol)
        decision, allocation = OrderValidator().validate(order, client, holding, self.prices[order.symbol])
        note = None
        if decision.accepted:
            note = ContractNoteGenerator().generate(order)
            self.state.commit(order, allocation, note)
            decision = replace(decision, status='EXECUTED')
        self.seen.add(order.order_id)
        return decision, note
