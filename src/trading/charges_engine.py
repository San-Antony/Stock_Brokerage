from src.common.money import D, money
from src.common.enums import Side, Product
from src.models.order import Order
from src.models.contract_note import ContractNote

class ChargesEngine:
    def calculate(self, order: Order) -> ContractNote:
        """Calculate each charge using the project rates, not live market rates."""
        v = order.trade_value
        delivery = order.product == Product.DELIVERY
        buy = order.side == Side.BUY
        brokerage = money(D('0') if delivery else max(D('1'), min(D('20'), v * D('0.0003'))))
        stt = money(v * (D('0.001') if delivery else D('0') if buy else D('0.00025')))
        exchange = money(v * D('0.0000345'))
        sebi = money(v * D('0.000001'))
        stamp = money(v * (D('0.00015') if delivery else D('0.00003')) if buy else D('0'))
        gst = money((brokerage + exchange) * D('0.18'))
        return ContractNote(order, v, brokerage, stt, exchange, sebi, stamp, gst,
                            sum((brokerage, stt, exchange, sebi, stamp, gst), D('0')))
