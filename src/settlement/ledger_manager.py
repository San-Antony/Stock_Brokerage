from src.common.money import D, money

class Ledger:
    def __init__(self, clients):
        self.balances = {c.client_id: c.available_cash for c in clients}
        self.entries = []

    def post(self, day, client, amount, reason):
        amount = money(amount)
        self.balances[client] += amount
        self.entries.append(dict(date=day, client_id=client, amount=amount,
                                 reason=reason, balance=self.balances[client]))
