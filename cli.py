#!/usr/bin/env python3
"""
cli.py
Command-line interface for the Binance Futures Testnet trading bot.

Usage examples:
  # Market buy
  python cli.py --symbol BTCUSDT --side BUY --type MARKET --qty 0.001

  # Limit sell
  python cli.py --symbol BTCUSDT --side SELL --type LIMIT --qty 0.001 --price 70000

  # Stop-market buy (bonus)
  python cli.py --symbol ETHUSDT --side BUY --type STOP_MARKET --qty 0.01 --stop-price 3200

  # Credentials via flags (not recommended for prod)
  python cli.py --api-key YOUR_KEY --api-secret YOUR_SECRET --symbol BTCUSDT --side BUY --type MARKET --qty 0.001
"""

import argparse
import os
import sys

from bot.client import BinanceAPIError, BinanceClient
from bot.logging_config import setup_logger
from bot.orders import format_order_summary, place_order
from bot.validators import (
    ValidationError,
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_stop_price,
    validate_symbol,
)

logger = setup_logger("trading_bot.cli")


# ────────────────────────────────────────────────────────────────────────────────
# Argument parsing
# ────────────────────────────────────────────────────────────────────────────────

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Simplified Binance Futures Testnet trading bot",
        formatter_class=argparse.RawTextHelpFormatter,
    )

    # credentials (fall back to env vars)
    creds = parser.add_argument_group("API credentials (or set env vars)")
    creds.add_argument(
        "--api-key",
        default=os.environ.get("BINANCE_API_KEY", ""),
        metavar="KEY",
        help="Binance Futures Testnet API key  [env: BINANCE_API_KEY]",
    )
    creds.add_argument(
        "--api-secret",
        default=os.environ.get("BINANCE_API_SECRET", ""),
        metavar="SECRET",
        help="Binance Futures Testnet API secret  [env: BINANCE_API_SECRET]",
    )

    # order parameters
    order = parser.add_argument_group("Order parameters")
    order.add_argument("--symbol", required=True, help="Trading pair, e.g. BTCUSDT")
    order.add_argument("--side", required=True, help="BUY or SELL")
    order.add_argument(
        "--type",
        dest="order_type",
        required=True,
        help="Order type: MARKET | LIMIT | STOP_MARKET",
    )
    order.add_argument("--qty", required=True, help="Order quantity")
    order.add_argument(
        "--price",
        default=None,
        help="Limit price (required for LIMIT orders)",
    )
    order.add_argument(
        "--stop-price",
        default=None,
        help="Stop trigger price (required for STOP_MARKET orders)",
    )

    return parser


# ────────────────────────────────────────────────────────────────────────────────
# Main flow
# ────────────────────────────────────────────────────────────────────────────────

def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    # ── Credential check ────────────────────────────────────────────────────────
    if not args.api_key or not args.api_secret:
        parser.error(
            "API credentials are required.\n"
            "Pass --api-key / --api-secret, or set BINANCE_API_KEY / BINANCE_API_SECRET."
        )

    # ── Input validation ────────────────────────────────────────────────────────
    try:
        symbol     = validate_symbol(args.symbol)
        side       = validate_side(args.side)
        order_type = validate_order_type(args.order_type)
        quantity   = validate_quantity(args.qty)
        price      = validate_price(args.price, order_type)
        stop_price = validate_stop_price(args.stop_price, order_type)
    except ValidationError as exc:
        logger.error("Validation failed: %s", exc)
        print(f"\n[ERROR] {exc}\n", file=sys.stderr)
        sys.exit(1)

    # ── Print request summary ────────────────────────────────────────────────────
    print("\n── Order Request ───────────────────────────────")
    print(f"  Symbol      : {symbol}")
    print(f"  Side        : {side}")
    print(f"  Type        : {order_type}")
    print(f"  Quantity    : {quantity}")
    if price:
        print(f"  Price       : {price}")
    if stop_price:
        print(f"  Stop Price  : {stop_price}")
    print("────────────────────────────────────────────────\n")

    logger.info(
        "Order request | symbol=%s side=%s type=%s qty=%s price=%s stop=%s",
        symbol, side, order_type, quantity, price, stop_price,
    )

    # ── Build client & place order ───────────────────────────────────────────────
    client = BinanceClient(api_key=args.api_key, api_secret=args.api_secret)

    try:
        result = place_order(
            client=client,
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            stop_price=stop_price,
        )
    except BinanceAPIError as exc:
        logger.error("API error: %s", exc)
        print(f"\n[FAILED] Binance API returned an error:\n  Code   : {exc.code}\n  Message: {exc.message}\n", file=sys.stderr)
        sys.exit(1)
    except (ConnectionError, TimeoutError) as exc:
        logger.error("Network error: %s", exc)
        print(f"\n[FAILED] Network error: {exc}\n", file=sys.stderr)
        sys.exit(1)
    except Exception as exc:
        logger.exception("Unexpected error: %s", exc)
        print(f"\n[FAILED] Unexpected error: {exc}\n", file=sys.stderr)
        sys.exit(1)

    # ── Print result ─────────────────────────────────────────────────────────────
    print(format_order_summary(result))
    print("[SUCCESS] Order submitted to Binance Futures Testnet.\n")


if __name__ == "__main__":
    main()
