from src.common.money import D

def pnl(order, close):
    return (close-order.price)*order.quantity*(1 if order.side.value=='BUY' else -1)

def losses(positions, closes):
    return max(D(0), -sum((pnl(o, closes[o.symbol]) for o, _, _ in positions), D(0)))
