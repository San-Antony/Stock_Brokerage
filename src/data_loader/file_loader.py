import csv
from pathlib import Path
from datetime import date, datetime
from src.common.enums import Side, Product
from src.common.money import D, nonnegative
from src.common.exceptions import InputError
from src.models.client import Client
from src.models.holding import Holding
from src.models.order import Order

class FileLoader:
    """Read CSV files with required headers; extra columns are permitted."""
    def __init__(self, directory: Path):
        self.directory = directory

    def read(self, name, columns, parse):
        path = self.directory / name
        result = []
        with path.open(encoding='utf-8-sig', newline='') as stream:
            reader = csv.DictReader(stream)
            missing = set(columns.split()) - set(reader.fieldnames or [])
            if missing:
                raise InputError(f'{name}: missing columns {sorted(missing)}')
            for row in reader:
                try:
                    clean = {k: v.strip() for k, v in row.items() if k is not None and v is not None}
                    if any(not clean.get(k) for k in columns.split()):
                        raise ValueError('Missing required value')
                    result.append(parse(clean))
                except (ValueError, ArithmeticError, KeyError) as exc:
                    raise InputError(f'{name}:{reader.line_num}: {exc}') from exc
        return result

    def clients(self) -> list[Client]:
        return self.read('clients.csv', 'client_id available_cash eligible_collateral',
                         lambda r: Client(r['client_id'], D(r['available_cash']), D(r['eligible_collateral'])))

    def holdings(self) -> list[Holding]:
        return self.read('holdings.csv', 'client_id symbol total pledged sold_today',
                         lambda r: Holding(r['client_id'], r['symbol'], int(r['total']), int(r['pledged']), int(r['sold_today'])))

    def prices(self) -> dict:
        rows = self.read('prices.csv', 'symbol previous_close', lambda r: (r['symbol'], nonnegative(D(r['previous_close']))))
        if len(dict(rows)) != len(rows) or any(v == 0 for _, v in rows):
            raise InputError('Duplicate symbol or zero previous close')
        return dict(rows)

    def holidays(self) -> list[date]:
        return self.read('holidays.csv', 'date', lambda r: date.fromisoformat(r['date']))

    def orders(self) -> list[Order]:
        return self.read('orders.csv', 'order_id client_id symbol side product quantity price trading_date timestamp',
                         lambda r: Order(r['order_id'], r['client_id'], r['symbol'], Side(r['side'].upper()), Product(r['product'].upper()), int(r['quantity']), D(r['price']), date.fromisoformat(r['trading_date']), datetime.fromisoformat(r['timestamp'])))
