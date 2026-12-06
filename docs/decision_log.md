# Decisions to confirm with coordinator
- BR-01: delivery sell has zero margin because the prompt specifies margin for delivery buys and intraday only. Intraday sells require 20% even when holdings exist.
- BR-11 is used for price band failure as requested; inclusive boundaries.
- BR-02/03: use supplied academic rates, not live brokerage rules. ROUND_HALF_UP to paise; GST uses rounded brokerage and exchange charge. Confirm whether coordinator expects GST on unrounded components instead.
- Margin is exact Decimal (no paise rounding rule supplied); collateral-first allocation capped at 50%. Charges do not form part of margin; no fee debit or sale proceeds credit in demo.
- Demo reserves cash/collateral and sold quantities for accepted orders to prevent reuse. Delivery buys do not increase free holdings; settlement owns that. No settlement ledger implemented.
- One trading date per CLI batch, CSV row order controls processing. Holiday file is loaded but does not block trading because no holiday validation rule was supplied.
- Unknown client/symbol, duplicate order IDs and malformed inputs are input errors, not invented BR codes. Batch aborts for these errors. Empty header-only CSV accepted; missing holdings treated as zero.
- CSV schemas provisional until actual files arrive. Standard library csv used; pandas unnecessary here. JSON outputs use strings for Decimal values.
- No durable storage, concurrency, real exchange execution or production compliance claimed. Member 2 adapter not tested against actual teammate code.
