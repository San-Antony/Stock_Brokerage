from dataclasses import replace
from datetime import datetime, time
from src.common.enums import Side
from src.common.money import D
from src.risk.mtm_engine import pnl
from src.trading.contract_note_generator import ContractNoteGenerator

def close_position(state, position, day, timed=False):
    order, note, allocation = position
    close = state.closes[order.symbol]
    exit_order = replace(order, order_id=order.order_id+'-AUTO', price=close,
                         side=Side.SELL if order.side==Side.BUY else Side.BUY,
                         trading_date=day, timestamp=datetime.combine(day,time(15,20)))
    exit_note = ContractNoteGenerator().generate(exit_order)
    state.auto_notes.append(exit_note)
    state.ledger.post(day, order.client_id, pnl(order,close)-exit_note.total_charges-(D(50) if timed else D(0)), 'BR-06 square off' if timed else 'BR-07 square off')
    state.positions.remove(position)

def enforce_mtm(state, day):
    for client in state.ledger.balances:
        while True:
            positions = [p for p in state.positions if p[0].client_id==client]
            if not positions or not state.mtm_short(client):
                break
            largest = sorted(positions,key=lambda p:(-p[0].quantity*state.closes[p[0].symbol],p[0].order_id))[0]
            close_position(state,largest,day)
