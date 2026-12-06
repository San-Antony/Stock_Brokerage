from dataclasses import dataclass

@dataclass(frozen=True)
class Holding:
    client_id: str
    symbol: str
    total: int = 0
    pledged: int = 0
    sold_today: int = 0

    def __post_init__(self):
        if any(type(x) is not int or x < 0 for x in (self.total, self.pledged, self.sold_today)):
            raise ValueError('Invalid holding quantities')

    @property
    def free(self) -> int:
        return self.total - self.pledged - self.sold_today

    def shortfall(self, quantity: int) -> int:
        """Quantity unavailable for a proposed delivery sale."""
        return max(0, quantity - max(0, self.free))
