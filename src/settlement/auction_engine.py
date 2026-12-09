from src.common.money import D, money

def auction_cost(shortfall, close):
    return money(shortfall * close * D('1.20'))
