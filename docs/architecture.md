# Architecture and integration
CLI -> FileLoader -> OrderManager -> OrderValidator -> HoldingsValidator, MarginEngine, PriceValidator. If no failures, ContractNoteGenerator -> ChargesEngine -> TradingState.commit. Otherwise return decision without mutation or note.

## Public API
- FileLoader(directory: Path): clients(), holdings(), prices(), holidays(), orders() return typed snapshots or orders; invalid data raises InputError/ValueError.
- ClientManager(clients, holdings): client(id) returns Client; holding(id,symbol) returns Holding (zero if absent); update_client(Client), update_holding(Holding) replace snapshots.
- Holding.free returns total minus pledged minus sold_today; shortfall(quantity) returns nonnegative unavailable quantity.
- MarginEngine.required(Order) returns Decimal; allocate(Order,cash,collateral) returns MarginAllocation with required, cash needed, collateral used and sufficient flag.
- HoldingsValidator.shortfall(Order,Holding) returns int; PriceValidator.valid(price,previous_close) returns bool.
- OrderValidator.validate(Order,Client,Holding,Decimal) returns (OrderDecision, MarginAllocation).
- ChargesEngine.calculate(Order) and ContractNoteGenerator.generate(Order) return ContractNote. Call generator only after validation.
- OrderManager(state,prices).process(Order) returns (OrderDecision, ContractNote or None). Successful orders commit before return. Duplicate IDs raise ValueError; unknown client/symbol raises KeyError.

## Member 2 adapter
Implement TradingState protocol from client_manager.py: client(client_id), holding(client_id,symbol), commit(order,allocation,note). Supply cash and already-valued eligible collateral, plus holdings and pledged/sold quantities. Commit must atomically reserve resources or raise without mutation; external adapter must ensure snapshots remain valid at commit. This demo is single-threaded and does not implement concurrency or persistence. Use one manager per trading session; external system owns durable order IDs and daily reset. Prices are supplied separately as symbol -> Decimal.

Settlement receives executed ContractNote (including original order) and can compare current Holding.shortfall(quantity) against settlement availability using its own accounting of reservations (do not subtract the same sale twice). OrderDecision.holdings_shortfall is the pre-trade shortfall, not a settlement prediction. No auction, pledge valuation, MTM, ledger, square-off, interest or daily reporting is implemented.
