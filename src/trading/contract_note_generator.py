from src.models.order import Order
from src.models.contract_note import ContractNote
from src.trading.charges_engine import ChargesEngine

class ContractNoteGenerator:
    def generate(self, order: Order) -> ContractNote:
        """Generate a note for an order that has passed validation."""
        return ChargesEngine().calculate(order)
