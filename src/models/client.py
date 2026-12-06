from dataclasses import dataclass
from decimal import Decimal
from src.common.money import nonnegative

@dataclass(frozen=True)
class Client:
    client_id: str
    available_cash: Decimal
    eligible_collateral: Decimal

    def __post_init__(self):
        nonnegative(self.available_cash)
        nonnegative(self.eligible_collateral)
