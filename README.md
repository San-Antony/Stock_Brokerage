# AI-105-PS-009 — Member 1
Trading and Order Management, Python 3.10+. All CSVs are dummy development data. No live trading or settlement.

## Windows setup (PowerShell)
Open this extracted folder in VS Code or Antigravity, then open its terminal.
```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m src.main
```
On macOS/Linux use `python3 -m venv .venv` and `.venv/bin/python` instead of the Windows executable. Run from the project root. Python must already be installed.

Outputs: `outputs/order_decisions.json` and `outputs/contract_notes.json`. A rerun starts from the input snapshots and overwrites these outputs. Use `--data path --output path` for other folders. Expected demo: O1/O2/O3 executed; O4 rejected BR-05 and BR-11.

## CSV schemas
Exact required headers (extra columns allowed); UTF-8, comma-separated. Dates ISO YYYY-MM-DD; timestamps ISO YYYY-MM-DDTHH:MM:SS; quantities integers; monetary fields plain decimal strings in INR. IDs are case-sensitive. Side/product values are case-insensitive. Use one trading date per batch and rows in intended execution order.

| File | Required headers |
|---|---|
| clients.csv | client_id,available_cash,eligible_collateral |
| holdings.csv | client_id,symbol,total,pledged,sold_today |
| prices.csv | symbol,previous_close |
| holidays.csv | date |
| orders.csv | order_id,client_id,symbol,side,product,quantity,price,trading_date,timestamp |

Header-only files are allowed; missing headers or malformed values fail with an error. Missing holdings mean zero holdings. Unknown clients/symbols and duplicate orders abort the batch before execution. No new rule IDs invented for malformed input.

## Module guide
- `src/main.py`: CLI and JSON serialization.
- `src/config.py`: margin and price-band constants.
- `src/models/`: immutable Client, Holding, Order, OrderDecision, ContractNote data models.
- `src/common/`: enums, input exception, Decimal helpers.
- `src/data_loader/file_loader.py`: CSV parsing and schema validation.
- `src/trading/client_manager.py`: account/holding snapshots, TradingState protocol and demo reservations.
- `src/trading/holdings_validator.py`: BR-05 and shortfall.
- `src/trading/margin_engine.py`: BR-01 and collateral allocation.
- `src/trading/price_validator.py`: inclusive price band.
- `src/trading/order_validator.py`: collects failures in BR-11 order.
- `src/trading/order_manager.py`: coordinates execution and prevents duplicate IDs in session.
- `src/trading/charges_engine.py`: BR-02/03 charge computation.
- `src/trading/contract_note_generator.py`: creates executed-order note.
- `tests/`: pytest tests and shared fixture.
- `docs/`: architecture and assumptions.

See decision log before integrating real project data. The actual CSVs and Member 2 code were not supplied. Standard library CSV is used instead of pandas to preserve Decimal strings and minimize dependencies.

## Member 2 prototype
See [Member 2 guide](docs/member2.md). Run `python -m src.member2_main`.
