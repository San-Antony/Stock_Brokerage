from decimal import Decimal, ROUND_HALF_UP

D = Decimal

def money(value: Decimal) -> Decimal:
    """Round a monetary amount to paise."""
    return value.quantize(D('0.01'), rounding=ROUND_HALF_UP)

def nonnegative(value: Decimal) -> Decimal:
    """Validate a finite nonnegative Decimal."""
    if not isinstance(value, Decimal) or not value.is_finite() or value < 0:
        raise ValueError('Expected finite nonnegative Decimal')
    return value
