from datetime import timedelta
from dataclasses import replace
from src.common.enums import Side
from src.settlement.auction_engine import auction_cost

def next_business_day(day, holidays):
    day += timedelta(days=1)
    while day.weekday() >= 5 or day in holidays:
        day += timedelta(days=1)
    return day

def settle(state, day):
    for order, note, allocation in state.pending[:]:
        if next_business_day(order.trading_date, state.holidays) > day:
            continue
        c, s = order.client_id, order.symbol
        h = state.holding(c, s)
        if order.side == Side.BUY:
            state.ledger.post(day, c, -note.trade_value, 'delivery buy')
            state.update_holding(replace(h, total=h.total+order.quantity))
        else:
            delivered = min(order.quantity, max(0, h.total-h.pledged))
            state.update_holding(replace(h, total=h.total-delivered))
            state.ledger.post(day, c, note.trade_value, 'delivery sell')
            if delivered < order.quantity:
                state.ledger.post(day, c, -auction_cost(order.quantity-delivered, state.closes[s]), 'BR-12 auction')
        state.pending.remove((order, note, allocation))
