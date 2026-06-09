"""
orders.py
Order-placement logic.  Sits between the CLI and the raw client:
  - builds the Binance parameter dict from validated inputs
  - calls BinanceClient.place_order()
  - formats the response into something human-readable
"""

from typing import Optional

from bot.client import BinanceClient
from bot.logging_config import setup_logger

logger = setup_logger("trading_bot.orders")


def _build_params(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: Optional[str] = None,
    stop_price: Optional[str] = None,
) -> dict:
    params: dict = {
        "symbol": symbol,
        "side": side,
        "type": order_type,
        "quantity": quantity,
    }

    if order_type == "LIMIT":
        params["price"] = price
        params["timeInForce"] = "GTC"  # Good Till Cancelled — standard for limit orders

    if order_type == "STOP_MARKET":
        params["stopPrice"] = stop_price

    return params


def place_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: Optional[str] = None,
    stop_price: Optional[str] = None,
) -> dict:
    """
    Build, log, and submit an order.
    Returns a dict with keys:  orderId, status, executedQty, avgPrice, raw
    """
    params = _build_params(symbol, side, order_type, quantity, price, stop_price)

    logger.info(
        "Placing %s %s order | symbol=%s qty=%s price=%s stopPrice=%s",
        side,
        order_type,
        symbol,
        quantity,
        price or "N/A",
        stop_price or "N/A",
    )

    raw = client.place_order(params)

    result = {
        "orderId": raw.get("orderId"),
        "symbol": raw.get("symbol"),
        "status": raw.get("status"),
        "side": raw.get("side"),
        "type": raw.get("type"),
        "origQty": raw.get("origQty"),
        "executedQty": raw.get("executedQty"),
        "avgPrice": raw.get("avgPrice"),
        "price": raw.get("price"),
        "raw": raw,
    }

    logger.info(
        "Order placed successfully | orderId=%s status=%s executedQty=%s avgPrice=%s",
        result["orderId"],
        result["status"],
        result["executedQty"],
        result["avgPrice"],
    )

    return result


def format_order_summary(result: dict) -> str:
    """Returns a clean, multi-line summary string for printing to console."""
    lines = [
        "",
        "┌─────────────────────────────────────────┐",
        "│          ORDER PLACED SUCCESSFULLY       │",
        "└─────────────────────────────────────────┘",
        f"  Order ID     : {result['orderId']}",
        f"  Symbol       : {result['symbol']}",
        f"  Side         : {result['side']}",
        f"  Type         : {result['type']}",
        f"  Orig Qty     : {result['origQty']}",
        f"  Executed Qty : {result['executedQty']}",
        f"  Avg Price    : {result['avgPrice'] or 'N/A (pending)'}",
        f"  Limit Price  : {result['price'] or 'N/A'}",
        f"  Status       : {result['status']}",
        "",
    ]
    return "\n".join(lines)
