# Binance Futures Testnet Trading Bot

A lightweight Python CLI tool to place orders on the **Binance Futures Testnet (USDT-M)**. Built as part of a hiring task for Primetrade.ai.

---

## Features

- Place **Market** and **Limit** orders on Binance Futures Testnet
- Bonus: **Stop-Market** orders supported
- Supports **BUY** and **SELL** on any USDT-M pair
- Clean **CLI** via `argparse` with full input validation
- **Structured code** — separate client, orders, validators, and CLI layers
- **Rotating log file** capturing all requests, responses, and errors
- Graceful error handling for API errors, network issues, and bad inputs

---

## Project Structure

```
trading_bot/
  bot/
    __init__.py
    client.py          # Binance API wrapper (signing, HTTP, errors)
    orders.py          # Order building + placement logic
    validators.py      # Input validation helpers
    logging_config.py  # File + console logging setup
  cli.py               # CLI entry point (argparse)
  logs/
    trading_bot.log    # Auto-created on first run
  requirements.txt
  README.md
```

---

## Setup

### 1. Get Testnet API Credentials

1. Go to [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Log in with your GitHub account
3. Click **API Key** → generate a new key pair
4. Copy the API Key and Secret somewhere safe

### 2. Install Dependencies

```bash
# Python 3.8+ required
pip install -r requirements.txt
```

Only one external dependency: `requests`.

### 3. Set Credentials

The bot reads credentials from environment variables (recommended) or CLI flags.

**Using environment variables (recommended):**

```bash
# Linux / macOS
export BINANCE_API_KEY="your_api_key_here"
export BINANCE_API_SECRET="your_api_secret_here"

# Windows (PowerShell)
$env:BINANCE_API_KEY="your_api_key_here"
$env:BINANCE_API_SECRET="your_api_secret_here"
```

---

## How to Run

```
python cli.py [--api-key KEY] [--api-secret SECRET]
              --symbol SYMBOL
              --side {BUY,SELL}
              --type {MARKET,LIMIT,STOP_MARKET}
              --qty QTY
              [--price PRICE]
              [--stop-price STOP_PRICE]
```

### Examples

**Market BUY:**
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --qty 0.001
```

**Limit SELL:**
```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --qty 0.001 --price 70000
```

**Market SELL on ETH:**
```bash
python cli.py --symbol ETHUSDT --side SELL --type MARKET --qty 0.01
```

**Stop-Market (bonus order type):**
```bash
python cli.py --symbol ETHUSDT --side SELL --type STOP_MARKET --qty 0.01 --stop-price 3200
```

**Passing credentials directly via flags (not recommended for production):**
```bash
python cli.py --api-key abc123 --api-secret xyz789 --symbol BTCUSDT --side BUY --type MARKET --qty 0.001
```

---

## Sample Output

```
── Order Request ───────────────────────────────
  Symbol      : BTCUSDT
  Side        : BUY
  Type        : MARKET
  Quantity    : 0.001
────────────────────────────────────────────────

┌─────────────────────────────────────────┐
│          ORDER PLACED SUCCESSFULLY       │
└─────────────────────────────────────────┘
  Order ID     : 4523781
  Symbol       : BTCUSDT
  Side         : BUY
  Type         : MARKET
  Orig Qty     : 0.001
  Executed Qty : 0.001
  Avg Price    : 67843.20
  Limit Price  : N/A
  Status       : FILLED

[SUCCESS] Order submitted to Binance Futures Testnet.
```

---

## Logging

All activity is logged to `logs/trading_bot.log` (auto-created). The log captures:

- Every API request (DEBUG level) with parameters
- Every API response (DEBUG level) with body snippet
- Order success/failure (INFO/ERROR level)
- Validation errors

Console output shows INFO and above; the file captures DEBUG and above.

Log format:
```
2025-06-04 11:23:14 | INFO     | trading_bot.orders | Placing BUY MARKET order | symbol=BTCUSDT qty=0.001 price=N/A
```

---

## Error Handling

| Scenario | Behaviour |
|---|---|
| Missing price for LIMIT | Validation error before any API call |
| Invalid symbol format | Validation error before any API call |
| Binance API rejects order | Clear error message with API code + reason |
| Network unreachable | Friendly connection error message |
| Request timeout | Timeout message with configured timeout value |

---

## Assumptions

1. **Testnet only** — base URL is hardcoded to `https://testnet.binancefuture.com`. Do not use real API keys with this bot.
2. Limit orders use `timeInForce=GTC` (Good Till Cancelled) by default.
3. Quantities are passed as-is; no automatic precision rounding. Make sure your quantity matches the symbol's step size on the testnet.
4. The bot does not manage open positions or cancel orders — it is a single-order placement tool.
5. Dependencies are intentionally minimal (`requests` only) to keep setup simple.

---

## Requirements

- Python 3.8+
- `requests` 2.31.0
