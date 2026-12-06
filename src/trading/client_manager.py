from dataclasses import replace
from typing import Protocol
from src.models.client import Client
from src.models.holding import Holding
from src.models.order import Order
from src.common.enums import Side, Product
from src.trading.margin_engine import MarginAllocation
from src.models.contract_note import ContractNote

class TradingState(Protocol):
    """Member 2 adapter: provide snapshots and atomically reserve an execution."""
    def client(self, client_id: str) -> Client: ...
    def holding(self, client_id: str, symbol: str) -> Holding: ...
    def commit(self, order: Order, allocation: MarginAllocation, note: ContractNote) -> None: ...

class ClientManager:
    """Single-session in-memory adapter; not a settlement ledger."""
    def __init__(self, clients: list[Client], holdings: list[Holding]):
        self.clients = {c.client_id: c for c in clients}
        self.holdings = {(h.client_id, h.symbol): h for h in holdings}
        if len(self.clients) != len(clients) or len(self.holdings) != len(holdings):
            raise ValueError('Duplicate client or holding')
        if any(h.client_id not in self.clients for h in holdings):
            raise ValueError('Unknown holding client')

    def client(self, client_id: str) -> Client:
        """Retrieve current account snapshot."""
        return self.clients[client_id]

    def holding(self, client_id: str, symbol: str) -> Holding:
        """Retrieve holding or a zero holding."""
        return self.holdings.get((client_id, symbol), Holding(client_id, symbol))

    def update_client(self, client: Client) -> None:
        """Replace account snapshot supplied by external modules."""
        self.clients[client.client_id] = client

    def update_holding(self, holding: Holding) -> None:
        """Replace holding snapshot supplied by external modules."""
        self.holdings[holding.client_id, holding.symbol] = holding

    def commit(self, order: Order, allocation: MarginAllocation, note: ContractNote) -> None:
        """Reserve margin and delivery sale quantity; no settlement or fee debit."""
        c = self.client(order.client_id)
        h = self.holding(order.client_id, order.symbol)
        updated = replace(c, available_cash=c.available_cash-allocation.cash,
                          eligible_collateral=c.eligible_collateral-allocation.collateral)
        if order.side == Side.SELL and order.product == Product.DELIVERY:
            self.update_holding(replace(h, sold_today=h.sold_today+order.quantity))
        self.update_client(updated)
