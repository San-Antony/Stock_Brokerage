from src.common.money import D, money

def interest(balance):
    return money(max(D(0), -balance) * D('0.0005'))
