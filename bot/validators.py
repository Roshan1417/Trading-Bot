"""
validators.py
Input validation helpers — kept separate so they're easy to unit-test
and reuse across CLI and any future UI layer.
"""

from decimal import Decimal, InvalidOperation
from typing import Optional


VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP_MARKET"}  # STOP_MARKET = bonus type


class ValidationError(ValueError):
    """Raised when user-supplied input fails a validation check."""


def validate_symbol(symbol: str) -> str:
    symbol = symbol.strip().upper()
    if not symbol or not symbol.isalnum():
        raise ValidationError(
            f"Invalid symbol '{symbol}'. Must be alphanumeric, e.g. BTCUSDT."
        )
    return symbol


def validate_side(side: str) -> str:
    side = side.strip().upper()
    if side not in VALID_SIDES:
        raise ValidationError(
            f"Invalid side '{side}'. Must be one of: {', '.join(sorted(VALID_SIDES))}."
        )
    return side


def validate_order_type(order_type: str) -> str:
    order_type = order_type.strip().upper()
    if order_type not in VALID_ORDER_TYPES:
        raise ValidationError(
            f"Invalid order type '{order_type}'. "
            f"Must be one of: {', '.join(sorted(VALID_ORDER_TYPES))}."
        )
    return order_type


def validate_quantity(quantity: str) -> str:
    try:
        qty = Decimal(quantity)
    except InvalidOperation:
        raise ValidationError(f"Invalid quantity '{quantity}'. Must be a positive number.")
    if qty <= 0:
        raise ValidationError(f"Quantity must be greater than 0, got {quantity}.")
    return str(qty)


def validate_price(price: Optional[str], order_type: str) -> Optional[str]:
    """Price is required for LIMIT and STOP_MARKET orders."""
    if order_type == "MARKET":
        # price is irrelevant for market orders
        return None

    if not price:
        raise ValidationError(
            f"Price is required for {order_type} orders."
        )
    try:
        p = Decimal(price)
    except InvalidOperation:
        raise ValidationError(f"Invalid price '{price}'. Must be a positive number.")
    if p <= 0:
        raise ValidationError(f"Price must be greater than 0, got {price}.")
    return str(p)


def validate_stop_price(stop_price: Optional[str], order_type: str) -> Optional[str]:
    """Stop price is required for STOP_MARKET orders."""
    if order_type != "STOP_MARKET":
        return None

    if not stop_price:
        raise ValidationError("Stop price is required for STOP_MARKET orders.")
    try:
        sp = Decimal(stop_price)
    except InvalidOperation:
        raise ValidationError(f"Invalid stop price '{stop_price}'. Must be a positive number.")
    if sp <= 0:
        raise ValidationError(f"Stop price must be greater than 0, got {stop_price}.")
    return str(sp)
