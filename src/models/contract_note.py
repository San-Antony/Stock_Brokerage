from dataclasses import dataclass
from decimal import Decimal
from src.models.order import Order

@dataclass(frozen=True)
class ContractNote:
    order: Order
    trade_value: Decimal
    brokerage: Decimal
    stt: Decimal
    exchange_charge: Decimal
    sebi_fee: Decimal
    stamp_duty: Decimal
    gst: Decimal
    total_charges: Decimal
