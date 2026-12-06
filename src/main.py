import argparse
import json
from dataclasses import asdict
from pathlib import Path
from src.data_loader.file_loader import FileLoader
from src.trading.client_manager import ClientManager
from src.trading.order_manager import OrderManager


def main() -> int:
    parser = argparse.ArgumentParser(description='Member 1 trading engine')
    parser.add_argument('--data', type=Path, default=Path('data'))
    parser.add_argument('--output', type=Path, default=Path('outputs'))
    args = parser.parse_args()
    try:
        loader = FileLoader(args.data)
        state = ClientManager(loader.clients(), loader.holdings())
        manager = OrderManager(state, loader.prices())
        loader.holidays()  # Loaded for integration; no holiday rejection rule specified.
        orders = loader.orders()
        if len({o.trading_date for o in orders}) > 1:
            raise ValueError('Use one trading date per batch')
        if len({o.order_id for o in orders}) != len(orders):
            raise ValueError('Duplicate order IDs')
        for o in orders:
            state.client(o.client_id)
            if o.symbol not in manager.prices:
                raise ValueError(f'Unknown symbol: {o.symbol}')
        decisions, notes = [], []
        for order in orders:
            decision, note = manager.process(order)
            decisions.append(asdict(decision))
            if note:
                notes.append(asdict(note))
            print(order.order_id, decision.status, ', '.join(decision.failed_rule_ids))
        args.output.mkdir(parents=True, exist_ok=True)
        for name, records in [('order_decisions', decisions), ('contract_notes', notes)]:
            (args.output / f'{name}.json').write_text(json.dumps(records, default=str, indent=2), encoding='utf-8')
        return 0
    except (OSError, ValueError, KeyError, ArithmeticError) as exc:
        print(f'Input/processing error: {exc}')
        return 1

if __name__ == '__main__':
    raise SystemExit(main())
