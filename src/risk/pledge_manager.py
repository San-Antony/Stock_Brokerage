from dataclasses import replace
from src.common.money import D

def pledge(state, day, client, symbol, quantity, unpledge=False):
    if day.weekday()>=5 or day in state.holidays:
        raise ValueError('Pledge event on non-business day')
    if quantity<=0:
        raise ValueError('Quantity must be positive')
    h=state.holding(client,symbol)
    if unpledge:
        if quantity>h.pledged:
            raise ValueError('BR-09 insufficient pledged shares')
        state.update_holding(replace(h,pledged=h.pledged-quantity))
        if state.raw_collateral(client)<state.reserved(client)[1] or state.mtm_short(client, full=True):
            state.update_holding(h)
            raise ValueError('BR-09 margin shortfall')
    else:
        if state.groups[symbol]=='GROUP_C' or quantity>h.free:
            raise ValueError('BR-08 ineligible pledge')
        state.update_holding(replace(h,pledged=h.pledged+quantity))
        state.ledger.post(day,client,-D(20),'BR-08 pledge fee')
