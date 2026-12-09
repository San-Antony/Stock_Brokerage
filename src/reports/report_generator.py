from dataclasses import asdict

def report(state, day):
    return dict(date=day, ledger=list(state.ledger.entries), holdings=[asdict(h) for h in state.holdings.values()], margin=[dict(asdict(state.client(c)),ledger_balance=b) for c,b in state.ledger.balances.items()])
